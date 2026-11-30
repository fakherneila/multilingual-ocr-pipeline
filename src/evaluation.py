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

from rapidfuzz import fuzz


def normalize(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", re.sub(
        r"[^\w]",
        "",
        value,
        flags=re.UNICODE,
    )).strip().lower()


def evaluate_field(actual: str | None, expected: str) -> dict:
    if not isinstance(actual, str) or not actual.strip():
        return {
            "status": "failed_extraction",
            "similarity": 0.0,
        }

    if actual == expected:
        return {"status": "exact_match", "similarity": 1.0}

    normalized_actual = normalize(actual)
    normalized_expected = normalize(expected)
    if normalized_actual and normalized_actual == normalized_expected:
        return {"status": "normalized_match", "similarity": 1.0}

    score = fuzz.ratio(normalized_actual, normalized_expected) / 100.0
    if normalized_actual in normalized_expected:
        return {
            "status": "ocr_limitation",
            "similarity": round(score, 4),
        }
    if score >= 0.70:
        return {"status": "fuzzy_match", "similarity": round(score, 4)}

    return {"status": "failed_match", "similarity": round(score, 4)}


def evaluate_document(document_name: str) -> dict:
    output_path = PROJECT_ROOT / "output" / f"{document_name}.json"
    expected_path = PROJECT_ROOT / "data" / "expected" / f"{document_name}.json"

    if not output_path.exists():
        raise FileNotFoundError(f"Missing OCR output: {output_path}")
    if not expected_path.exists():
        raise FileNotFoundError(f"Missing expected data: {expected_path}")

    actual = json.loads(output_path.read_text(encoding="utf-8"))
    expected = json.loads(expected_path.read_text(encoding="utf-8"))

    fields = {}
    for key, label in (
        ("nom_entreprise", "Company name"),
        ("matricule_fiscal", "Tax ID"),
        ("adresse", "Address"),
    ):
        fields[label] = evaluate_field(actual.get(key), expected.get(key))

    correct_fields = sum(
        field["status"] in ("exact_match", "normalized_match")
        for field in fields.values()
    )
    total_fields = len(fields)
    return {
        "document": document_name,
        "fields": fields,
        "correct_fields": correct_fields,
        "total_fields": total_fields,
        "overall_exact_field_accuracy": correct_fields / total_fields,
    }


def print_evaluation(result: dict) -> None:
    print()
    print(result["document"].capitalize())
    print("-" * len(result["document"]))
    for field, data in result["fields"].items():
        if data["status"] in ("exact_match", "normalized_match"):
            label = "Exact match" if data["status"] == "exact_match" else "Normalized match"
            print(f"{field}: ✓ {label}")
        elif data["status"] == "ocr_limitation":
            print(
                f"{field}: ~ Partial / OCR limitation "
                f"(similarity {data['similarity'] * 100:.1f}%; not counted as correct)"
            )
        elif data["status"] == "fuzzy_match":
            print(
                f"{field}: ~ Fuzzy / incomplete "
                f"(similarity {data['similarity'] * 100:.1f}%; not counted as correct)"
            )
        elif data["status"] == "failed_extraction":
            print(f"{field}: ✗ Failed extraction")
        else:
            print(f"{field}: ✗ Mismatch ({data['similarity'] * 100:.1f}%)")
    print(
        "Exact-field accuracy: "
        f"{result['correct_fields']}/{result['total_fields']} "
        f"({result['overall_exact_field_accuracy'] * 100:.1f}%)"
    )


def main() -> None:
    print("=" * 50)
    print("AmbuLink OCR Evaluation")
    print("=" * 50)

    results = [
        evaluate_document("french"),
        evaluate_document("arabic"),
    ]
    for result in results:
        print_evaluation(result)

    correct_fields = sum(result["correct_fields"] for result in results)
    total_fields = sum(result["total_fields"] for result in results)
    print(
        "\nCombined exact-field accuracy: "
        f"{correct_fields}/{total_fields} "
        f"({correct_fields / total_fields * 100:.1f}%)"
    )
    print(
        "Method: exact/normalized matches count as correct; partial, fuzzy, "
        "and failed fields count as incorrect. Similarity is diagnostic only."
    )


if __name__ == "__main__":
    main()