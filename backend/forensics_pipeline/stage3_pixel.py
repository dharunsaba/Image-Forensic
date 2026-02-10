import cv2
import numpy as np
import torch
from PIL import Image
# import timm # For MantraNet/CAT-Net backbones if needed

class PixelForensics:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        # Load MantraNet/CAT-Net here if weights exist
        self.mantranet = None 

    def analyze(self, image_path):
        results = {
            "score": 0,
            "flags": [],
            "details": {}
        }

        try:
            # 1. OpenCV: Error/Noise Level Analysis (ELA) approximation & Noise Variance
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError("Could not read image")
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Simple Noise Variance Analysis
            # Tampered regions often have different noise patterns (smoother or noisier)
            clean = cv2.fastNlMeansDenoising(gray)
            noise = gray - clean
            variance = np.var(noise)
            
            results["details"]["noise_variance"] = float(variance)
            
            # Heuristic: Extremely low noise variance might indicate blurring/smoothing
            if variance < 10: 
                results["flags"].append("Abnormally low noise variance (potential smoothing/AI generation)")
                results["score"] += 0.3

            # 2. SRM Filter (Steganalysis Rich Models) - Edge detection for manipulation
            srm_score = self._apply_srm_filter(gray)
            results["details"]["srm_score"] = float(srm_score)
            if srm_score > 50: # Arbitrary threshold for demo
                 results["flags"].append("High frequency anomalies detected via SRM (potential splicing)")
                 results["score"] += 0.3

            # 3. Error Level Analysis (ELA)
            # Detects differences in compression levels (spliced JPEGs often have different error levels)
            ela_score = self._perform_ela(image_path)
            results["details"]["ela_score"] = float(ela_score)
            if ela_score > 40: # Threshold
                results["flags"].append("Inconsistent compression artifacts detected (ELA)")
                results["score"] += 0.2

            # 3. MantraNet / CAT-Net (Placeholder)
            # if self.mantranet:
            #    mask = self.mantranet(image)
            #    results["details"]["deep_tamper_score"] = mask.max()
            
        except Exception as e:
            results["details"]["pixel_forensics_error"] = str(e)

        results["score"] = min(results["score"], 1.0)
        return results

    def _apply_srm_filter(self, gray_image):
        # Basic High-Pass filter to simulate SRM residual architecture layer
        # [ 0,  0, 0]
        # [ -1, 1, 0]
        # [ 0,  0, 0]
        # This is a very simplified version of what SRM does (detecting local pixel dependencies)
        kernel = np.array([[0, 0, 0], [-1, 1, 0], [0, 0, 0]])
        filtered = cv2.filter2D(gray_image, -1, kernel)
        return np.mean(filtered)

    def _perform_ela(self, image_path):
        import os
        try:
            # 1. Save at 90% quality
            temp_path = "temp_ela.jpg"
            img = Image.open(image_path).convert("RGB")
            img.save(temp_path, "JPEG", quality=90)
            
            # 2. Read back
            resaved = Image.open(temp_path).convert("RGB")
            
            # 3. Calculate absolute difference
            img_np = np.array(img).astype(float)
            resaved_np = np.array(resaved).astype(float)
            
            diff = np.abs(img_np - resaved_np)
            
            # 4. Calculate mean difference of the difference (scale it up to be visible/measurable)
            # Higher value = more artifacts that shouldn't be there at 90% quality
            ela_score = np.mean(diff) * 10 
            
            # Cleanup
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
            return ela_score
            
        except Exception as e:
            print(f"ELA Error: {e}")
            return 0.0
