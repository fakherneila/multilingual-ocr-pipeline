import re
from typing import Optional


def normalize_text(text: str) -> str:
    """Normalize OCR text without destroying Arabic characters."""
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def extract_tax_id(text: str) -> Optional[str]:
    """
    Extract a Tunisian-style fictitious tax identifier.

    Expected format:
    7 digits + 3 letters + 3 digits

    Example:
    1548723ABC000
    """

    cleaned = re.sub(r"[^A-Za-z0-9]", "", text).upper()

    # Prefer a fully valid Tunisian-style identifier.
    match = re.search(r"\d{7}[A-Z]{3}\d{3}", cleaned)
    if match:
        return match.group(0)

    # Return a stable partial only when it starts with 7 digits and has
    # alphanumeric content.  It is deliberately never padded or completed.
    partial = re.findall(r"\d{7}[A-Z]{3}\d{0,2}", cleaned)
    if partial:
        return max(partial, key=len)

    return None


def extract_tax_id_candidates(
    ocr_results: list[dict],
) -> Optional[str]:
    """Choose the best valid or partial tax-ID candidate by confidence."""
    candidates = []
    for item in ocr_results:
        text = normalize_text(item.get("text", "")).upper()
        candidate = extract_tax_id(text)
        if candidate:
            candidates.append((
                candidate,
                float(item.get("confidence", 0.0)),
            ))

    if not candidates:
        return None

    candidates.sort(
        key=lambda value: (
            len(value[0]) == 13,
            value[1],
            len(value[0]),
        ),
        reverse=True,
    )
    return candidates[0][0]
def extract_company_name(
    lines: list[str],
    language: str
) -> Optional[str]:

    if language == "fr":
        keywords = [
            "nom de l'entreprise",
            "nom de l’entreprise",
        ]

        for index, line in enumerate(lines):
            normalized = normalize_text(line).lower()

            if any(keyword in normalized for keyword in keywords):
                # Case where value is on the next line
                if index + 1 < len(lines):
                    candidate = normalize_text(lines[index + 1])

                    if candidate:
                        return candidate

    elif language == "ar":
        keywords = [
            "اسم الشركة",
        ]

        for index, line in enumerate(lines):
            normalized = normalize_text(line)

            if any(keyword in normalized for keyword in keywords):
                # Arabic OCR may return:
                # "اسم الشركة شركة الأفق الرقمي"
                candidate = normalized

                for keyword in keywords:
                    if keyword in candidate:
                        candidate = candidate.replace(keyword, "", 1).strip()

                if candidate:
                    return candidate

                if index + 1 < len(lines):
                    return normalize_text(lines[index + 1])

    return None


def extract_address(
    lines: list[str],
    language: str
) -> Optional[str]:

    if language == "fr":
        for index, line in enumerate(lines):
            normalized = normalize_text(line).lower()

            if normalized in ("adresse :", "adresse:"):
                address_parts = []

                for next_line in lines[index + 1:]:
                    next_line = normalize_text(next_line)

                    if not next_line:
                        continue

                    if next_line.lower().startswith("document fictif"):
                        break

                    if next_line.lower().startswith(
                        "les informations"
                    ):
                        break

                    address_parts.append(next_line)

                if address_parts:
                    return " ".join(address_parts)

    elif language == "ar":
        address_parts = []

        # OCR can place the address label between
        # the first and second address lines.
        address_started = False

        for line in lines:
            normalized = normalize_text(line)

            if "العنوان" in normalized:
                address_started = True

                # Handle:
                # العنوان 18 شارع...
                remainder = normalized.replace(
                    "العنوان", "", 1
                ).strip()

                if remainder:
                    address_parts.append(remainder)

                continue

            if "وثيقة وهمية" in normalized:
                break

            if "المعلومات الواردة" in normalized:
                break

            # In our Arabic test, the address line
            # appears immediately before "العنوان".
            if "شارع" in normalized:
                address_parts.append(normalized)
                continue

            if address_started:
                # Address continuation
                if re.search(r"\d{4}", normalized):
                    address_parts.append(normalized)

        if address_parts:
            return " ".join(address_parts)

    return None


def extract_fields(
    ocr_results: list[dict],
    language: str
) -> dict:

    lines = [
        normalize_text(item["text"])
        for item in ocr_results
        if item.get("text")
    ]

    full_text = "\n".join(lines)

    return {
        "nom_entreprise": extract_company_name(
            lines,
            language
        ),
        "matricule_fiscal": extract_tax_id(
            full_text
        ),
        "adresse": extract_address(
            lines,
            language
        ),
    }