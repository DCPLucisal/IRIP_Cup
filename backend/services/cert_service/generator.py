import os
import re
import uuid
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

FONT_CANDIDATES = [
    os.path.join("assets", "fonts", "DejaVuSans.ttf"),
    os.path.join("assets", "fonts", "DejaVuSans-Bold.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:\\Windows\\Fonts\\arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]

BOLD_CANDIDATES = [
    os.path.join("assets", "fonts", "DejaVuSans-Bold.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:\\Windows\\Fonts\\arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]

REGULAR_FONT = "Helvetica"
BOLD_FONT = "Helvetica-Bold"

for path in FONT_CANDIDATES:
    if os.path.exists(path):
        pdfmetrics.registerFont(TTFont("CustomSans", path))
        REGULAR_FONT = "CustomSans"
        BOLD_FONT = "CustomSans"
        break

for path in BOLD_CANDIDATES:
    if os.path.exists(path):
        pdfmetrics.registerFont(TTFont("CustomSans-Bold", path))
        BOLD_FONT = "CustomSans-Bold"
        break


def render_variables(text: str, context: dict) -> str:
    """Подставляет переменные {{full_name}}, {{group}}, {{team_name}}, {{event_title}}, {{result_detail}}"""
    result = text or ""
    for key, val in context.items():
        result = result.replace(f"{{{{{key}}}}}", str(val or ""))
    return result


def generate_certificate_pdf(
    output_dir: str,
    blocks: list[dict],
    context: dict,
    bg_image_path: str | None = None,
) -> tuple[str, str]:
    """
    Генерирует PDF-сертификат на основе блоков из CertificatesIssuer.vue.
    Возвращает (имя_файла, уникальный_номер_сертификата).
    """
    os.makedirs(output_dir, exist_ok=True)
    cert_number = f"MIREA-{datetime.now().year}-{uuid.uuid4().hex[:6].upper()}"
    filename = f"cert_{context.get('user_id', 0)}_{cert_number}.pdf"
    filepath = os.path.join(output_dir, filename)

    page_w, page_h = landscape(A4)  # 841.89 x 595.28 pt
    c = canvas.Canvas(filepath, pagesize=(page_w, page_h))

    if bg_image_path and os.path.exists(bg_image_path):
        c.drawImage(ImageReader(bg_image_path), 0, 0, width=page_w, height=page_h, preserveAspectRatio=False)
    else:
        c.setFillColor(HexColor("#FFFFFF"))
        c.rect(0, 0, page_w, page_h, fill=1, stroke=0)

        c.setStrokeColor(HexColor("#19468D"))
        c.setLineWidth(4)
        c.rect(24, 24, page_w - 48, page_h - 48, fill=0, stroke=1)

        c.setStrokeColor(HexColor("#93C5FD"))
        c.setLineWidth(1)
        c.rect(32, 32, page_w - 64, page_h - 64, fill=0, stroke=1)

        c.setFont(BOLD_FONT, 11)
        c.setFillColor(HexColor("#64748B"))
        c.drawCentredString(page_w / 2, page_h - 58, "МИНОБРНАУКИ РОССИИ • РТУ МИРЭА • СДО")

    current_y = page_h - 135

    for block in blocks:
        raw_text = block.get("text", "")
        rendered_text = render_variables(raw_text, context)
        if not rendered_text.strip():
            continue

        font_size = int(block.get("fontSize", 18)) * 1.15
        is_bold = str(block.get("fontWeight", "400")) in ("700", "bold")
        color_hex = block.get("color", "#1E293B")
        offset_top = float(block.get("offsetTop", 14)) * 1.2

        current_y -= offset_top

        try:
            c.setFillColor(HexColor(color_hex))
        except Exception:
            c.setFillColor(HexColor("#1E293B"))

        font_to_use = BOLD_FONT if is_bold else REGULAR_FONT
        c.setFont(font_to_use, font_size)

        max_chars = max(35, int(680 / (font_size * 0.52)))
        words = rendered_text.split(" ")
        lines = []
        current_line = ""
        for word in words:
            if len(current_line) + len(word) + 1 <= max_chars:
                current_line = f"{current_line} {word}".strip()
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)

        for line in lines:
            c.drawCentredString(page_w / 2, current_y, line)
            current_y -= (font_size + 8)

    c.setFont(REGULAR_FONT, 10)
    c.setFillColor(HexColor("#475569"))
    c.drawString(52, 48, f"Регистрационный № {cert_number}")
    c.drawRightString(page_w - 52, 48, f"Дата выдачи: {datetime.now().strftime('%d.%m.%Y')} г.")

    c.save()
    return filename, cert_number
