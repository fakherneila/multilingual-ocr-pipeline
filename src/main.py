from pathlib import Path
import json
import re
import sys


PROJECT_ROOT = Path(__file__).resolve().parent.parent
VENV_SITE_PACKAGES = (
    Path(sys.prefix)
    / "lib"
    / f"python{sys.version_info.major}.{sys.version_info.minor}"
    / "site-packages"
)
if VENV_SITE_PACKAGES.exists():
    sys.path.insert(0, str(VENV_SITE_PACKAGES))

from extraction import (
    extract_fields,
    extract_tax_id_candidates,
)
from ocr import OCRService, LatinTaxIDOCR
from preprocessing import (
    crop_box,
    crop_region,
    crop_tax_id_from_box,
    grayscale_variant,
)


def absolute_path(relative_path: str) -> str:
    return str(PROJECT_ROOT / relative_path)


def find_tax_id_label(ocr_results: list[dict]) -> list[float] | None:
    for item in ocr_results:
        text = item.get("text", "")
        box = item.get("box")
        if "المعرف" in text or "جبائ" in text or "جباي" in text:
            if box and len(box) >= 4:
                return [float(value) for value in box[:4]]
    return None


def extract_arabic_tax_id(
    image_path: str,
    arabic_ocr_results: list[dict],
) -> str | None:
    tax_crop = absolute_path("data/input/arabic_tax_id_crop.png")
    label_box = find_tax_id_label(arabic_ocr_results)

    if label_box:
        try:
            crop_tax_id_from_box(
                input_path=image_path,
                output_path=tax_crop,
                label_box=label_box,
                scale=3,
            )
        except ValueError:
            crop_region(
                input_path=image_path,
                output_path=tax_crop,
                x1=950,
                y1=450,
                x2=1450,
                y2=580,
                scale=3,
            )
    else:
        crop_region(
            input_path=image_path,
            output_path=tax_crop,
            x1=950,
            y1=450,
            x2=1450,
            y2=580,
            scale=3,
        )

    gray_crop = absolute_path("output/arabic_tax_id_crop_gray.png")
    grayscale_variant(tax_crop, gray_crop)

    candidates = []
    latin_ocr = LatinTaxIDOCR()
    try:
        for variant in (tax_crop, gray_crop):
            results = latin_ocr.extract_text(variant)
            candidate = extract_tax_id_candidates(results)
            if candidate:
                candidates.append(candidate)
    finally:
        latin_ocr.close()

    if not candidates:
        return None

    exact_candidates = [
        candidate for candidate in candidates
        if len(candidate) == 13
    ]
    if exact_candidates:
        return exact_candidates[0]

    # Grayscale is preferred, but no character is invented or appended.
    return candidates[-1] if candidates else None


def extract_address_number(
    image_path: str,
    arabic_ocr_results: list[dict],
    ocr_service: OCRService,
) -> str | None:
    street_line = next(
        (
            item for item in arabic_ocr_results
            if "شارع" in item.get("text", "") and item.get("box")
        ),
        None,
    )
    if street_line is None:
        return None

    crop_path = absolute_path("output/arabic_address_line_crop.png")
    crop_box(
        image_path,
        crop_path,
        street_line["box"],
        padding=15,
        scale=3,
    )
    number_candidates = []
    for item in ocr_service.extract_text(crop_path):
        text = item["text"].strip()
        if re.fullmatch(r"\d{1,4}", text):
            number_candidates.append(
                (text, item["confidence"])
            )

    if not number_candidates:
        return None
    number, confidence = max(number_candidates, key=lambda item: item[1])
    return number if confidence >= 0.5 else None


def process_document(
    language: str,
    image_relative_path: str,
    output_relative_path: str,
) -> dict:
    image_path = absolute_path(image_relative_path)
    ocr_service = OCRService(language)
    try:
        ocr_results = ocr_service.extract_text(image_path)
        fields = extract_fields(ocr_results, language)
        if language == "ar" and fields["adresse"]:
            address_number = extract_address_number(
                image_path,
                ocr_results,
                ocr_service,
            )
            if address_number:
                fields["adresse"] = (
                    f"{address_number} {fields['adresse']}"
                )
    finally:
        ocr_service.close()

    if language == "ar":
        fields["matricule_fiscal"] = extract_arabic_tax_id(
            image_path,
            ocr_results,
        )

    output_path = PROJECT_ROOT / output_relative_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(fields, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return fields


def print_fields(title: str, fields: dict) -> None:
    print(title)
    print("-" * len(title))
    print(f"Company: {fields['nom_entreprise'] or 'Not extracted'}")
    print(f"Tax ID: {fields['matricule_fiscal'] or 'Not extracted'}")
    print(f"Address: {fields['adresse'] or 'Not extracted'}")
    print()


def main() -> None:
    print("=" * 50)
    print("AmbuLink OCR Test")
    print("=" * 50)
    print()

    french = process_document(
        "fr",
        "data/input/fiche_francaise.png",
        "output/french.json",
    )
    arabic = process_document(
        "ar",
        "data/input/fiche_arabe.png",
        "output/arabic.json",
    )

    print_fields("French", french)
    print_fields("Arabic", arabic)


if __name__ == "__main__":
    main()