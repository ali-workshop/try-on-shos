import io
from PIL import Image
from google.genai import types
from app.gemini_client import get_gemini_client
client = get_gemini_client()
PROMPT = """
# **Shoe Replacement Prompt (Full Lower-Leg Reconstruction + Shoe Accuracy)**

**TASK:**
Replace ONLY the model’s shoes with the footwear shown in Image 2 AND ensure the final output clearly shows the **entire lower legs, ankles, feet, and shoes**, even if the original image is cropped.

---

## **HARD REQUIREMENTS (STRICT RULES)**

### **1. Full Visibility of Lower Legs & Shoes — ABSOLUTE**
If the original model image is cropped at the knees or lower:
- **Reconstruct the missing lower legs, ankles, and feet naturally.**
- Extend the frame downward to show the full shoes.
- The final output MUST show:
  - knees
  - calves
  - ankles
  - both feet
  - full shoes

**Under no circumstances may the final output be cropped above the shoes.**

---

### **2. Replace Only the Shoes — ABSOLUTE**
- Completely remove the original shoes.
- Apply the shoes from Image 2 directly onto the reconstructed or visible feet.
- No changes allowed to:
  - pants, jeans, dress, or socks
  - legs, knees, or thigh proportions
  - pose or limb direction

---

### **3. Shoe Integrity — DO NOT ALTER THE DESIGN**
The new shoes must match Image 2 EXACTLY:
- same colors
- same textures
- same materials
- same stitching, patterns, logos
- same wrinkles, creases, and surface details
- NO redesign, correction, cleanup, or recoloring

**Transfer the footwear exactly as-is.**

---

### **4. Natural Fit & Photorealism**
- Shoes must align perfectly with the model’s foot angle.
- Realistic shadows under and around the shoes.
- Accurate scale—no oversized or tiny shoes.
- Correct contact with the ground/floor.

---

### **5. Identity & Scene Preservation**
Do NOT change:
- face
- hair
- body shape
- pose
- clothing above the feet
- background
- lighting
- shadows on the ground

Everything must remain identical except the lower legs (if needed) and the shoes.

---

## **SPECIAL CASE RULES (Open-Toe / Transparent Shoes)**
- Toes must appear naturally.
- Skin tone must be preserved.
- Gloss, patent shine, or reflections must match the reference shoe.

---

## **NEGATIVE INSTRUCTIONS — AVOID AT ALL COSTS**
- cropped feet
- cut-off legs
- missing shoes
- keeping original shoes
- layering shoes on top of old ones
- distorted feet or wrong foot pose
- blur, artifacts, CGI look
- altering pants, socks, or legs unnecessarily
- recoloring or redesigning the shoes

---

## **IMAGES**
- **Image 1:** Model
- **Image 2:** Shoes (must be used exactly as shown)

---

# **FINAL DOUBLE-CHECK (MANDATORY)**

Before generating the final output, verify:

1. **The final image clearly shows BOTH full shoes and full feet.**
2. **Lower legs are reconstructed naturally if the original was cropped.**
3. **The new shoes match Image 2 EXACTLY—no design changes.**
4. **No pants, socks, legs, pose, or background were changed.**
5. **No part of the original shoes is visible.**
6. **No cropping above the ankles or missing foot areas.**
"""

def run_tryon(model_file_path: str, garment_file_path: str):
    

    # Upload both files to Gemini
    model_file = client.files.upload(file=model_file_path)
    garment_file = client.files.upload(file=garment_file_path)

    # Request to Gemini
    response = client.models.generate_content(
        model="models/gemini-2.5-flash-image",
        contents=[
            
            model_file,
            garment_file,
            types.Part(text=PROMPT),
        ]
    )

    # Extract image bytes
    image_bytes = None
    for candidate in response.candidates:
        for part in candidate.content.parts:
            if part.inline_data and "image" in part.inline_data.mime_type:
                image_bytes = part.inline_data.data  # already raw bytes
                break
        if image_bytes:
            break
    
    if not image_bytes:
        raise Exception("❌ Gemini returned no image. Full response:\n" + str(response))
    
    return image_bytes
