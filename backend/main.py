from fastapi import FastAPI, UploadFile, File, Depends
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
import os, shutil, json
import ollama
from dotenv import load_dotenv
import numpy as np
import fitz  # PyMuPDF
import easyocr
# Initialize EasyOCR Reader (loading model into memory)
reader = easyocr.Reader(['en'])
from PIL import Image, ImageDraw, ImageOps
from forensics_pipeline.stage1_metadata import MetadataAnalyzer
from forensics_pipeline.stage2_visual import VisualAnalyzer
from forensics_pipeline.stage3_pixel import PixelForensics
from forensics_pipeline.stage4_ai_detect import AIDetector
from database import engine, Base, get_db
from models import AnalysisResult

# Create Tables
Base.metadata.create_all(bind=engine)

# -----------------------------------
# Init
# -----------------------------------

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) # REMOVED for Ollama

# Initialize Pipeline Stages
print("Initializing Forensics Pipeline...")
pipeline_stage1 = MetadataAnalyzer()
pipeline_stage2 = VisualAnalyzer()
pipeline_stage3 = PixelForensics()
pipeline_stage4 = AIDetector()
print("Pipeline Initialized.")

# -----------------------------------
# Helpers
# -----------------------------------

def extract_pdf_structure(pdf_path):
    doc = fitz.open(pdf_path)
    fonts, texts = set(), []

    meta = doc.metadata
    for page in doc:
        blocks = page.get_text("dict")["blocks"]
        for b in blocks:
            if "lines" in b:
                for l in b["lines"]:
                    for s in l["spans"]:
                        fonts.add(s["font"])
                        texts.append(s["text"])

    return {
        "metadata": meta,
        "fonts_used": list(fonts),
        "text_sample": " ".join(texts[:200])
    }


def extract_image_text(image_path):
    try:
        # Resize huge images for speed optimization
        img = Image.open(image_path)
        # 1920px width is sufficient for document OCR usually
        if img.width > 1920:
             ratio = 1920 / img.width
             new_height = int(img.height * ratio)
             img = img.resize((1920, new_height))
        
        # Convert to numpy for EasyOCR
        img_np = np.array(img)
        
        # detail=0 returns just the text list
        result = reader.readtext(img_np, detail=0)
        return " ".join(result)
    except Exception as e:
        print(f"OCR Error: {e}")
        return ""


def llm_document_forensics(payload):
    prompt = (
        "You are a digital document forensics expert.\n\n"
        "Analyze the following extracted document data and decide "
        "if the document is tampered.\n\n"
        "Rules:\n"
        "- Focus on structural inconsistencies\n"
        "- Look for metadata conflicts\n"
        "- Font inconsistencies are critical\n"
        "- Be decisive\n\n"
        "Return JSON ONLY:\n"
        "{\n"
        '  "verdict": "Low | Medium | High",\n'
        '  "reason": "concise forensic explanation"\n'
        "}\n\n"
        f"DATA:\n{json.dumps(payload, indent=2)}"
    )

    response = ollama.chat(model='llama3.2', messages=[
        {
            'role': 'user',
            'content': prompt,
        },
    ])
    
    content = response['message']['content'].strip()
    # Clean up markdown code blocks if present
    if "```json" in content:
        content = content.replace("```json", "").replace("```", "")
    elif "```" in content:
        content = content.replace("```", "")
    
    # Try to find valid JSON structure
    start_idx = content.find("{")
    end_idx = content.rfind("}")
    
    if start_idx != -1 and end_idx != -1:
        content = content[start_idx:end_idx+1]
        
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        print(f"FAILED TO PARSE JSON: {content}")
        return {"verdict": "Unknown", "reason": "AI response parsing failed."}


# -----------------------------------
# Endpoint
# -----------------------------------

@app.post("/upload")
async def analyze_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    payload = {"filename": file.filename}

    if file.filename.lower().endswith(".pdf"):
        payload["type"] = "pdf"
        payload.update(extract_pdf_structure(file_path))
    else:
        payload["type"] = "image"
        payload["ocr_text"] = extract_image_text(file_path)[:2000]


    # --- Execute Forensics Pipeline ---
    pipeline_results = {
        "stage1": {}, "stage2": {}, "stage3": {}, "stage4": {},
        "pipeline_score": 0.0,
        "flags": []
    }

    # Stage 1: Metadata (Fast Check)
    s1_res = pipeline_stage1.analyze(file_path)
    pipeline_results["stage1"] = s1_res
    pipeline_results["flags"].extend(s1_res["flags"])
    
    # Early Exit or Continue? The prompt says "If Stage 1 detected high-risk... mark it immediately."
    # We will still run others for a full report unless strictly needed to stop. 
    # But let's follow the "Proceed to deeper stages" implication. 
    # If authentic, we go deeper. If tampered, we might still want to know WHY. 
    # I'll run all for the demo to show off the features.
    
    is_image_compatible = file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff'))
    
    if is_image_compatible:
        # Stage 2: Visual
        s2_res = pipeline_stage2.analyze(file_path)
        pipeline_results["stage2"] = s2_res
        pipeline_results["flags"].extend(s2_res["flags"])

        # Stage 3: Pixel
        s3_res = pipeline_stage3.analyze(file_path)
        pipeline_results["stage3"] = s3_res
        pipeline_results["flags"].extend(s3_res["flags"])

        # Stage 4: AI Detect
        s4_res = pipeline_stage4.analyze(file_path)
        pipeline_results["stage4"] = s4_res
        pipeline_results["flags"].extend(s4_res["flags"])
        
        pipeline_results["pipeline_score"] = max(
            s1_res["score"], s2_res["score"], s3_res["score"], s4_res["score"]
        )
    else:
        # PDF specific handling limits pixel analysis unless converted to image
        # For this prototype, we rely heavily on Stage 1 for PDFs
        pipeline_results["pipeline_score"] = s1_res["score"]

    # Combine with LLM Analysis
    payload["forensics_report"] = pipeline_results
    analysis = llm_document_forensics(payload)

    final_verdict = "Tampered" if pipeline_results["pipeline_score"] > 0.5 else analysis["verdict"]

    # --- Visualization: Draw Bounding Boxes ---
    analyzed_image_filename = None
    if payload["type"] == "image":
        try:
            # 1. Load Original Image
            vis_img = Image.open(file_path).convert("RGB")
            draw = ImageDraw.Draw(vis_img)
            
            # 2. Get Detections from Stage 4
            detections = pipeline_results.get("stage4", {}).get("details", {}).get("detections", [])
            
            has_visuals = False
            for det in detections:
                box = det["box"] # (x, y, w, h)
                x, y, w, h = box
                # Draw Red Rectangle
                draw.rectangle([x, y, x+w, y+h], outline="red", width=5)
                has_visuals = True
                
            # 3. Save Analyzed Image if flags exist
            if has_visuals or pipeline_results["pipeline_score"] > 0:
                base_name = os.path.splitext(file.filename)[0]
                analyzed_filename = f"{base_name}_analyzed.png"
                analyzed_path = os.path.join(UPLOAD_DIR, analyzed_filename)
                vis_img.save(analyzed_path)
                analyzed_image_filename = analyzed_filename
                
        except Exception as e:
            print(f"Visualization Error: {e}")

    # Save to Database
    db_result = AnalysisResult(
        filename=file.filename,
        verdict=final_verdict,
        confidence_score=pipeline_results["pipeline_score"],
        ai_reason=analysis["reason"],
        flags=pipeline_results["flags"],  # SQLAlchemy JSON type handles list/dict automatically
        analysis_type=payload["type"]
    )
    db.add(db_result)
    db.commit()
    db.refresh(db_result)

    return {
        "id": db_result.id,
        "filename": file.filename,
        "analyzed_filename": analyzed_image_filename, # URL handled by frontend pointing to /uploads/
        "verdict": final_verdict,
        "confidence_score": pipeline_results["pipeline_score"],
        "pipeline_flags": pipeline_results["flags"],
        "ai_reason": analysis["reason"],
        "analysis_type": payload["type"],
        "detailed_report": pipeline_results
    }


@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
