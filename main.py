from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import base64

app = FastAPI()

API_KEY = "mysecretkey"

class ImageRequest(BaseModel):
    url: str
    caption: str

@app.post("/process-image")
async def process_image(body: ImageRequest, x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(body.url, headers=headers, timeout=10)
    img = Image.open(BytesIO(r.content)).convert("RGB")

    w, h = img.size
    size = min(w, h)
    img = img.crop(((w - size) // 2, (h - size) // 2, (w + size) // 2, (h + size) // 2))
    img = img.resize((800, 800))

    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
    except:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), body.caption, font=font)
    x = (800 - (bbox[2] - bbox[0])) // 2
    y = 720

    draw.rectangle([0, 700, 800, 800], fill=(0, 0, 0, 180))
    draw.text((x + 2, y + 2), body.caption, font=font, fill="black")
    draw.text((x, y), body.caption, font=font, fill="white")

    buf = BytesIO()
    img.save(buf, format="JPEG")
    encoded = base64.b64encode(buf.getvalue()).decode()

    return {"image_base64": encoded, "caption": body.caption}
