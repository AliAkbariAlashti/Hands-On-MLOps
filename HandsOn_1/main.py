from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import StreamingResponse
from utils import get_bytes_from_image, get_image_from_bytes
from Ocr_engine import extract_text_from_image, ocr_boxes_pil
from pydantic import BaseModel
import requests
import model_config
import subprocess
from pytesseract import TesseractError


def _get_installed_tesseract_langs():
    """Return list of installed tesseract languages (best-effort)."""
    try:
        proc = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True, check=True)
        langs = [l.strip() for l in proc.stdout.splitlines() if l.strip()]
        return langs
    except Exception:
        return []



# create a FastAPI "instance"
app = FastAPI(title="OCR FastAPI")


# Define path operation decorator
@app.get("/")
def root():  # define the path operation function
    return {"message": "Hello to the first Hands on ocr FastAPI"}


# Define path operation decorator (upload file -> boxed image)
@app.post("/ocr_boxes_image")
def ocr(file: UploadFile = File(...), lang: str = Form("eng")):
    """Upload an image and return a boxed image. Optionally pass a `lang` form field
    (e.g. 'eng' or 'fas') to control Tesseract language."""
    # store chosen language in model config
    model_config.set_lang(lang)

    # quick validation: is the language installed?
    installed = _get_installed_tesseract_langs()
    if installed and lang not in installed:
        raise HTTPException(status_code=400, detail=(
            f"Language '{lang}' is not installed in Tesseract. Installed: {installed}. "
            "Install the corresponding package (e.g., 'tesseract-ocr-fas') or add the traineddata to your tessdata."))

    # get image from bytes
    input_image = get_image_from_bytes(file.file.read())

    # add bbox on image (pass language to OCR)
    try:
        final_image = ocr_boxes_pil(input_image, lang=lang)
    except TesseractError as e:
        # common case: requested language not installed
        raise HTTPException(status_code=400, detail=(
            f"Tesseract error: {e}. This often means the language '{lang}' is not installed. "
            "Install the appropriate language pack (e.g., 'tesseract-ocr-fas' on Debian/Ubuntu) "
            "or set the TESSDATA_PREFIX to the tessdata directory."))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Convert image to byte format
    content = get_bytes_from_image(final_image)

    # return bytes format image as streaming response
    return StreamingResponse(content=content, media_type="image/jpeg")


class ImageUrl(BaseModel):
    image_url: str
    lang: str = "eng"


# Fetch image from a URL, draw boxes, and return boxed image
@app.post("/ocr_from_url")
def ocr_from_url(payload: ImageUrl):
    # store chosen language in model config
    model_config.set_lang(payload.lang)

    installed = _get_installed_tesseract_langs()
    if installed and payload.lang not in installed:
        raise HTTPException(status_code=400, detail=(
            f"Language '{payload.lang}' is not installed in Tesseract. Installed: {installed}. "
            "Install the corresponding package (e.g., 'tesseract-ocr-fas') or add the traineddata to your tessdata."))

    resp = requests.get(payload.image_url, timeout=10)
    resp.raise_for_status()

    input_image = get_image_from_bytes(resp.content)
    try:
        final_image = ocr_boxes_pil(input_image, lang=payload.lang)
    except TesseractError as e:
        raise HTTPException(status_code=400, detail=(
            f"Tesseract error: {e}. This often means the language '{payload.lang}' is not installed. "
            "Install the appropriate language pack (e.g., 'tesseract-ocr-fas' on Debian/Ubuntu) "
            "or set the TESSDATA_PREFIX to the tessdata directory."))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    content = get_bytes_from_image(final_image)
    return StreamingResponse(content=content, media_type="image/jpeg")


# Return extracted text from an uploaded file
@app.post("/ocr_text")
def ocr_text(file: UploadFile = File(...), lang: str = Form("eng")):
    # store chosen language in model config
    model_config.set_lang(lang)

    installed = _get_installed_tesseract_langs()
    if installed and lang not in installed:
        raise HTTPException(status_code=400, detail=(
            f"Language '{lang}' is not installed in Tesseract. Installed: {installed}. "
            "Install the corresponding package (e.g., 'tesseract-ocr-fas') or add the traineddata to your tessdata."))

    input_image = get_image_from_bytes(file.file.read())
    try:
        text = extract_text_from_image(input_image, lang=lang)
    except TesseractError as e:
        raise HTTPException(status_code=400, detail=(
            f"Tesseract error: {e}. This often means the language '{lang}' is not installed. "
            "Install the appropriate language pack (e.g., 'tesseract-ocr-fas' on Debian/Ubuntu) "
            "or set the TESSDATA_PREFIX to the tessdata directory."))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"text": text}


# Return extracted text from an image URL
@app.post("/ocr_text_from_url")
def ocr_text_from_url(payload: ImageUrl):
    # store chosen language in model config
    model_config.set_lang(payload.lang)

    installed = _get_installed_tesseract_langs()
    if installed and payload.lang not in installed:
        raise HTTPException(status_code=400, detail=(
            f"Language '{payload.lang}' is not installed in Tesseract. Installed: {installed}. "
            "Install the corresponding package (e.g., 'tesseract-ocr-fas') or add the traineddata to your tessdata."))

    resp = requests.get(payload.image_url, timeout=10)
    resp.raise_for_status()

    input_image = get_image_from_bytes(resp.content)
    try:
        text = extract_text_from_image(input_image, lang=payload.lang)
    except TesseractError as e:
        raise HTTPException(status_code=400, detail=(
            f"Tesseract error: {e}. This often means the language '{payload.lang}' is not installed. "
            "Install the appropriate language pack (e.g., 'tesseract-ocr-fas' on Debian/Ubuntu) "
            "or set the TESSDATA_PREFIX to the tessdata directory."))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"text": text}


@app.get("/tesseract_languages")
def tesseract_languages():
    """Return list of installed tesseract languages (best-effort)."""
    try:
        proc = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True, check=True)
        langs = [l.strip() for l in proc.stdout.splitlines() if l.strip()]
        return {"languages": langs}
    except Exception as e:
        # if tesseract is missing or command fails, return useful message
        raise HTTPException(status_code=500, detail=(
            "Could not retrieve installed Tesseract languages. Make sure Tesseract is installed and on PATH. "
            f"Error: {e}"))