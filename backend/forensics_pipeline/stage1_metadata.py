import fitz  # PyMuPDF
import pdfplumber
import subprocess
import json
import os

class MetadataAnalyzer:
    def __init__(self):
        self.suspicious_software = [
            "photoshop", "gimp", "stable diffusion", "midjourney", 
            "dall-e", "paint.net", "indesign"
        ]

    def analyze(self, file_path):
        results = {
            "score": 0,
            "flags": [],
            "details": {}
        }

        # 1. Basic Metadata Extraction (PyMuPDF)
        try:
            doc = fitz.open(file_path)
            meta = doc.metadata
            results["details"]["pdf_metadata"] = meta
            
            producer = meta.get("producer", "").lower()
            creator = meta.get("creator", "").lower()
            
            for software in self.suspicious_software:
                if software in producer or software in creator:
                    results["flags"].append(f"Suspicious Producer/Creator detected: {software}")
                    results["score"] += 0.4
        except Exception as e:
            results["details"]["pdf_metadata_error"] = str(e)

        # 2. ExifTool Deep Analysis
        try:
            exif_cmd = ["exiftool", "-json", file_path]
            # Assumes exiftool is in PATH. If not, catching error.
            if os.name == 'nt':
                 # Windows usually needs exiftool.exe and path setup, skipping if not easy
                 pass
            
            # For this environment, we might skip actual subprocess if exiftool isn't guaranteed
            # But the requirement asked for it. I'll add a check.
            process = subprocess.run(exif_cmd, capture_output=True, text=True)
            if process.returncode == 0:
                exif_data = json.loads(process.stdout)[0]
                results["details"]["exif_data"] = exif_data
                
                if "Software" in exif_data:
                    sw = exif_data["Software"].lower()
                    for software in self.suspicious_software:
                        if software in sw:
                            results["flags"].append(f"Exif Software detected: {software}")
                            results["score"] += 0.4
        except FileNotFoundError:
            results["details"]["exif_tool"] = "Not found (skippable)"
        except Exception as e:
            results["details"]["exif_tool_error"] = str(e)

        # 3. Font Consistency (pdfplumber)
        if file_path.lower().endswith(".pdf"):
            try:
                with pdfplumber.open(file_path) as pdf:
                    fonts = {}
                    for page in pdf.pages:
                        chars = page.chars
                        for char in chars:
                            font_name = char.get("fontname", "unknown")
                            size = char.get("size", 0)
                            key = f"{font_name}_{size}"
                            fonts[key] = fonts.get(key, 0) + 1
                    
                    # Heuristic: If there's a dominant font, and very few characters in a different font (that isn't common like symbols)
                    # This is a weak heuristic but serves the "Fast Check" purpose.
                    
                    results["details"]["font_stats"] = fonts
                    
                    if len(fonts) > 3:
                         # normalize counts
                        total_chars = sum(fonts.values())
                        for f, count in fonts.items():
                             if count < total_chars * 0.05: # Less than 5% of text is this font
                                 results["flags"].append(f"Inconsistent font detected: {f} (possible insertion)")
                                 results["score"] += 0.2

            except Exception as e:
                results["details"]["font_analysis_error"] = str(e)

        results["score"] = min(results["score"], 1.0)
        return results
