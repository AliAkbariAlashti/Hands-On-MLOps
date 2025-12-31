import pytesseract
from PIL import Image, ImageDraw


def extract_text_from_image(image, lang: str = "eng"):
    """Accepts either a file path (str) or a PIL.Image and returns the OCR text.

    lang: Tesseract language code (e.g. 'eng' for English, 'fas' or 'per' for Persian).
    """
    if isinstance(image, str):
        img = Image.open(image)
    else:
        img = image
    text = pytesseract.image_to_string(img, lang=lang)
    return text


def ocr_boxes_from_path(input_image_path, output_image_path, lang: str = "eng"):
    """Keep compatibility with path-based workflow: open path, draw boxes, save to output path."""
    img = Image.open(input_image_path)
    img = _draw_boxes_on_image(img, lang=lang)
    img.save(output_image_path)


def ocr_boxes_pil(img, lang: str = "eng"):
    """Accepts a PIL.Image, draws OCR bounding boxes, and returns the modified PIL.Image."""
    return _draw_boxes_on_image(img, lang=lang)


def _draw_boxes_on_image(img, lang: str = "eng"):
    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT, lang=lang)
    draw = ImageDraw.Draw(img)

    for i, conf in enumerate(data.get("conf", [])):
        try:
            if int(conf) > 0:
                x = data["left"][i]
                y = data["top"][i]
                w = data["width"][i]
                h = data["height"][i]
                draw.rectangle([x, y, x + w, y + h], outline="red", width=2)
        except Exception:
            # ignore entries that cannot be parsed
            continue

    return img