# --- Local OCR with Tesseract - the image is processed in memory and never stored ---

import os
from io import BytesIO

import pytesseract
from PIL import Image, ImageOps

# --- on Windows without docker: TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
if os.getenv("TESSERACT_CMD"):
    pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]


def preprocess(image: Image.Image) -> Image.Image:
    image = ImageOps.exif_transpose(image)  # phone photos are often rotated
    return ImageOps.autocontrast(ImageOps.grayscale(image))


def image_to_text(image_bytes: bytes) -> str:
    with Image.open(BytesIO(image_bytes)) as image:
        return pytesseract.image_to_string(preprocess(image), lang="swe")
