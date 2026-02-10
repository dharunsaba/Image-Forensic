import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import timm

class AIDetector:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        try:
            # Load EfficientNet-B0 (Faster) for Grid Analysis
            # In production, we would load weights fine-tuned on GenImage
            self.model = timm.create_model('efficientnet_b0', pretrained=True, num_classes=2).to(self.device)
            self.model.eval()
            self.model_loaded = True
        except Exception as e:
            print(f"Warning: EfficientNet-B4 failed to load: {e}")
            self.model_loaded = False

        self.transform = transforms.Compose([
            transforms.Resize((380, 380)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])

    def analyze(self, image_path):
        results = {
            "score": 0,
            "flags": [],
            "details": {}
        }

        if not self.model_loaded:
            results["details"]["error"] = "Model not loaded"
            return results

        try:
            img = Image.open(image_path).convert("RGB")
            
            # --- Grid Analysis Strategy (Global + 2x2 Crops) ---
            # This helps detect partial AI generation (e.g. only a stamp or signature)
            
            w, h = img.size
            # List of (crop, (x, y, w, h))
            # Global image: x=0, y=0, w=w, h=h
            crops_data = [(img, (0, 0, w, h))]
            
            if w > 100 and h > 100: # Only crop if image is large enough
                # Top-Left
                crops_data.append((img.crop((0, 0, w//2, h//2)), (0, 0, w//2, h//2)))
                # Top-Right
                crops_data.append((img.crop((w//2, 0, w, h//2)), (w//2, 0, w - w//2, h//2)))
                # Bottom-Left
                crops_data.append((img.crop((0, h//2, w//2, h)), (0, h//2, w//2, h - h//2)))
                # Bottom-Right
                crops_data.append((img.crop((w//2, h//2, w, h)), (w//2, h//2, w - w//2, h - h//2)))
            
            max_ai_prob = 0.0
            detections = []

            with torch.no_grad():
                for crop_img, box in crops_data:
                    input_tensor = self.transform(crop_img).unsqueeze(0).to(self.device)
                    output = self.model(input_tensor)
                    probs = torch.softmax(output, dim=1)
                    p = probs[0][1].item() # Class 1 = AI
                    
                    if p > 0.5:
                        detections.append({
                            "box": box, # (x, y, w, h)
                            "confidence": p
                        })
                        
                    if p > max_ai_prob:
                        max_ai_prob = p

            results["details"]["detections"] = detections # Store detections with boxes
            results["details"]["max_ai_probability"] = max_ai_prob
            
            # Threshold Check
            if max_ai_prob > 0.5:
                results["flags"].append(f"AI Generation detected in {len(detections)} region(s) (Max Conf: {max_ai_prob:.2f})")
                results["score"] = max_ai_prob

        except Exception as e:
            results["details"]["ai_detection_error"] = str(e)

        return results
