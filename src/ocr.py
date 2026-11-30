from pathlib import Path
from paddleocr import PaddleOCR


class OCRService:
    def __init__(self, language: str):
        self.language = language

        if language == "ar":
            self.ocr = PaddleOCR(
                text_detection_model_name="PP-OCRv5_mobile_det",
                text_recognition_model_name="arabic_PP-OCRv5_mobile_rec",
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=False,
                device="cpu",
                enable_mkldnn=False,
            )
        else:
            self.ocr = PaddleOCR(
                lang=language,
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=False,
                device="cpu",
                enable_mkldnn=False,
            )

    def extract_text(self, image_path: str) -> list[dict]:
        if not Path(image_path).exists():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        results = self.ocr.predict(image_path)

        extracted = []

        for result in results:
            data = result.json

            if isinstance(data, dict):
                data = data.get("res", data)

            texts = data.get("rec_texts", [])
            scores = data.get("rec_scores", [])
            boxes = data.get("rec_boxes", [])

            for index, text in enumerate(texts):
                score = (
                    scores[index]
                    if index < len(scores)
                    else 0.0
                )

                box = (
                    boxes[index]
                    if index < len(boxes)
                    else None
                )

                extracted.append({
                    "text": text.strip(),
                    "confidence": float(score),
                    "box": box,
                })

        return extracted

    def close(self) -> None:
        self.ocr = None


class LatinTaxIDOCR:
    """Lazy-loading Latin OCR service for an alphanumeric tax-ID field."""

    def __init__(self):
        self.ocr = None

    def extract_text(self, image_path: str) -> list[dict]:
        if not Path(image_path).exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        if self.ocr is None:
            self.ocr = PaddleOCR(
                text_detection_model_name="PP-OCRv5_mobile_det",
                text_recognition_model_name="en_PP-OCRv5_mobile_rec",
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=False,
                device="cpu",
                enable_mkldnn=False,
            )

        extracted = []
        for result in self.ocr.predict(image_path):
            data = result.json
            if isinstance(data, dict):
                data = data.get("res", data)

            texts = data.get("rec_texts", [])
            scores = data.get("rec_scores", [])
            boxes = data.get("rec_boxes", [])

            for index, text in enumerate(texts):
                score = float(scores[index]) if index < len(scores) else 0.0
                box = boxes[index] if index < len(boxes) else None
                if text.strip():
                    extracted.append({
                        "text": text.strip(),
                        "confidence": score,
                        "box": box,
                    })

        return extracted

    def close(self) -> None:
        self.ocr = None