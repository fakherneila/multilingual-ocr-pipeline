from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


OUTPUT_DIR = Path("data/input")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT = 1600, 1100


def get_font(size, bold=False):
    paths = [
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    ]

    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def get_arabic_font(size, bold=False):
    if bold:
        paths = [
            "/usr/share/fonts/noto/NotoSansArabic-Bold.ttf",
            "/usr/share/fonts/noto/NotoNaskhArabic-Bold.ttf",
        ]
    else:
        paths = [
            "/usr/share/fonts/noto/NotoSansArabic-Regular.ttf",
            "/usr/share/fonts/noto/NotoNaskhArabic-Regular.ttf",
        ]

    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    raise RuntimeError(
        "Arabic font not found. Install Noto Arabic fonts first."
    )


def draw_french_document():
    img = Image.new("RGB", (WIDTH, HEIGHT), "#f5f5f3")
    draw = ImageDraw.Draw(img)

    title = get_font(42, bold=True)
    section = get_font(28, bold=True)
    label = get_font(25, bold=True)
    text = get_font(26)
    small = get_font(20)

    # Header
    draw.rectangle((70, 60, 1530, 210), outline="#333333", width=3)

    draw.text(
        (110, 90),
        "FICHE D'IDENTIFICATION DE L'ENTREPRISE",
        font=title,
        fill="#222222",
    )

    draw.text(
        (110, 150),
        "Document administratif - Informations de l'entreprise",
        font=small,
        fill="#555555",
    )

    # Main information box
    draw.rectangle((100, 270, 1500, 760), outline="#444444", width=2)

    draw.text(
        (140, 305),
        "IDENTIFICATION",
        font=section,
        fill="#222222",
    )

    # Company name
    draw.text(
        (150, 390),
        "Nom de l'entreprise :",
        font=label,
        fill="#333333",
    )

    draw.text(
        (600, 390),
        "NOVA SERVICES TUNISIE SARL",
        font=text,
        fill="#111111",
    )

    draw.line((600, 435, 1430, 435), fill="#777777", width=1)

    # Tax ID
    draw.text(
        (150, 490),
        "Matricule fiscal :",
        font=label,
        fill="#333333",
    )

    draw.text(
        (600, 490),
        "1548723ABC000",
        font=text,
        fill="#111111",
    )

    draw.line((600, 535, 1430, 535), fill="#777777", width=1)

    # Address
    draw.text(
        (150, 590),
        "Adresse :",
        font=label,
        fill="#333333",
    )

    draw.text(
        (600, 590),
        "18 Avenue de la République,",
        font=text,
        fill="#111111",
    )

    draw.text(
        (600, 635),
        "4000 Sousse, Tunisie",
        font=text,
        fill="#111111",
    )

    # Footer
    draw.rectangle((100, 830, 1500, 960), outline="#777777", width=1)

    draw.text(
        (130, 860),
        "Document fictif - Test OCR AmbuLink",
        font=small,
        fill="#555555",
    )

    draw.text(
        (130, 900),
        "Les informations présentées sont entièrement fictives.",
        font=small,
        fill="#555555",
    )

    # Slightly imperfect scan effect
    img = img.rotate(
        0.25,
        expand=False,
        fillcolor="#f5f5f3",
    )

    # Simulate slight compression / resizing
    img = img.resize((1200, 825))
    img = img.resize((WIDTH, HEIGHT))

    img.save(OUTPUT_DIR / "fiche_francaise.png")


def draw_arabic_document():
    """
    Generate the Arabic company identification document.

    Arabic text uses an Arabic-compatible font.
    The tax ID uses a Latin font because it contains
    Latin characters and numbers.
    """

    # Arabic fonts
    title = get_arabic_font(44, bold=True)
    section = get_arabic_font(30, bold=True)
    label = get_arabic_font(27, bold=True)
    text = get_arabic_font(29)
    small = get_arabic_font(22)

    # Latin font for tax ID
    latin_text = get_font(29)

    img = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        "#f5f5f3",
    )
    draw = ImageDraw.Draw(img)

    # Header
    draw.rectangle(
        (70, 60, 1530, 210),
        outline="#333333",
        width=3,
    )

    draw.text(
        (800, 95),
        "بطاقة تعريف الشركة",
        font=title,
        fill="#222222",
        anchor="ra",
    )

    draw.text(
        (800, 155),
        "وثيقة إدارية - معلومات الشركة",
        font=small,
        fill="#555555",
        anchor="ra",
    )

    # Main information box
    draw.rectangle(
        (100, 270, 1500, 760),
        outline="#444444",
        width=2,
    )

    draw.text(
        (1400, 305),
        "معلومات الشركة",
        font=section,
        fill="#222222",
        anchor="ra",
    )

    # Company name
    draw.text(
        (1400, 390),
        "اسم الشركة:",
        font=label,
        fill="#333333",
        anchor="ra",
    )

    draw.text(
        (1250, 390),
        "شركة الأفق الرقمي",
        font=text,
        fill="#111111",
        anchor="ra",
    )

    draw.line(
        (600, 435, 1430, 435),
        fill="#777777",
        width=1,
    )

    # Tax ID
    draw.text(
        (1400, 490),
        "المعرف الجبائي:",
        font=label,
        fill="#333333",
        anchor="ra",
    )

    draw.text(
        (1250, 490),
        "2684517XYZ000",
        font=latin_text,
        fill="#111111",
        anchor="ra",
    )

    draw.line(
        (600, 535, 1430, 535),
        fill="#777777",
        width=1,
    )

    # Address
    draw.text(
        (1400, 590),
        "العنوان:",
        font=label,
        fill="#333333",
        anchor="ra",
    )

    draw.text(
        (1250, 590),
        "12 شارع الحبيب بورقيبة،",
        font=text,
        fill="#111111",
        anchor="ra",
    )

    draw.text(
        (1250, 640),
        "5000 المنستير، تونس",
        font=text,
        fill="#111111",
        anchor="ra",
    )

    # Footer
    draw.rectangle(
        (100, 830, 1500, 960),
        outline="#777777",
        width=1,
    )

    draw.text(
        (1400, 870),
        "وثيقة وهمية لاختبار قراءة النصوص",
        font=small,
        fill="#555555",
        anchor="ra",
    )

    draw.text(
        (1400, 915),
        "المعلومات الواردة في هذه الوثيقة وهمية بالكامل",
        font=small,
        fill="#555555",
        anchor="ra",
    )

    # Slightly imperfect scan effect
    img = img.rotate(
        0.25,
        expand=False,
        fillcolor="#f5f5f3",
    )

    # Simulate slight compression / resizing
    img = img.resize((1200, 825))
    img = img.resize((WIDTH, HEIGHT))

    img.save(OUTPUT_DIR / "fiche_arabe.png")


if __name__ == "__main__":
    draw_french_document()
    draw_arabic_document()

    print("Created:")
    print(" - data/input/fiche_francaise.png")
    print(" - data/input/fiche_arabe.png")
