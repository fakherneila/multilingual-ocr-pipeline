from pathlib import Path
import cv2


def crop_region(
    input_path: str,
    output_path: str,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    scale: int = 3
) -> str:

    image = cv2.imread(input_path)

    if image is None:
        raise FileNotFoundError(
            f"Unable to read image: {input_path}"
        )

    crop = image[y1:y2, x1:x2]

    if crop.size == 0:
        raise ValueError(
            "Crop region is empty."
        )

    # Enlarge the region to help OCR recognize
    # small Latin/alphanumeric characters.
    crop = cv2.resize(
        crop,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC
    )

    Path(output_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    cv2.imwrite(output_path, crop)

    return output_path


def crop_tax_id_from_box(
    input_path: str,
    output_path: str,
    label_box: list[float],
    scale: int = 3,
) -> str:
    """Crop a tax-ID field from a detected label box.

    The crop covers the full field line rather than relying on the exact
    tax-ID text coordinates.  This works for RTL documents: the value is
    searched near the label and to its left.
    """
    image = cv2.imread(input_path)
    if image is None:
        raise FileNotFoundError(f"Unable to read image: {input_path}")

    height, width = image.shape[:2]
    x1, y1, x2, y2 = label_box
    line_y1 = max(0, int(y1 - 45))
    line_y2 = min(height, int(y2 + 45))
    field_x1 = max(0, int(min(x1 - 650, width * 0.35)))
    field_x2 = min(width, int(max(x2, width * 0.82)))

    crop = image[line_y1:line_y2, field_x1:field_x2]
    if crop.size == 0:
        raise ValueError("Tax-ID crop region is empty.")

    crop = cv2.resize(
        crop,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC,
    )

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(output_path, crop)
    return output_path


def crop_box(
    input_path: str,
    output_path: str,
    box: list[float],
    padding: int = 15,
    scale: int = 3,
) -> str:
    image = cv2.imread(input_path)
    if image is None:
        raise FileNotFoundError(f"Unable to read image: {input_path}")
    if len(box) < 4:
        raise ValueError("A bounding box must contain four coordinates.")

    height, width = image.shape[:2]
    x1, y1, x2, y2 = box[:4]
    crop = image[
        max(0, int(y1 - padding)):min(height, int(y2 + padding)),
        max(0, int(x1 - padding)):min(width, int(x2 + padding)),
    ]
    if crop.size == 0:
        raise ValueError("Crop region is empty.")

    crop = cv2.resize(
        crop,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC,
    )
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(output_path, crop)
    return output_path


def grayscale_variant(input_path: str, output_path: str) -> str:
    image = cv2.imread(input_path)
    if image is None:
        raise FileNotFoundError(f"Unable to read image: {input_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(output_path, gray)
    return output_path