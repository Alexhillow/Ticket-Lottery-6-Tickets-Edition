from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
import random
import os
from typing import List, Tuple

# =========================
# Configuración general
# =========================
PAGE_W, PAGE_H = letter  # Tamaño carta (portrait)
MARGEN_X = 10 * mm
MARGEN_Y = 10 * mm

# 6 boletos por hoja: 2 columnas x 3 filas
COLS = 2
ROWS = 3

# Separación entre boletos
GAP_X = 6 * mm
GAP_Y = 6 * mm

# Imagen del boleto (frente) y reverso
TICKET_IMAGE = "Bono_Hermosillo.png"
BACK_IMAGE = "condiciones_boleto.png"

# =========================
# Números aleatorios
# =========================
DIGITS = 5                     # 00000–99999
POOL_SIZE = 10 ** DIGITS

NUM_FONT_NAME = "Helvetica-Bold"
NUM_FONT_SIZE = 24             # 🔽 más pequeño

# Posiciones relativas de los 4 números (más separados)
NUM_POS_REL: List[Tuple[float, float]] = [
    (0.23, 0.68),  # arriba izquierda
    (0.77, 0.68),  # arriba derecha
    (0.23, 0.36),  # abajo izquierda
    (0.77, 0.36),  # abajo derecha
]

# =========================
# ID del boleto
# =========================
ID_DIGITS = 10
ID_FONT_NAME = "Helvetica-Bold"
ID_FONT_SIZE = 10
ID_POS_REL = (0.04, 0.92)      # esquina superior izquierda

# =========================
# Utilidades
# =========================
def _fit_text_center(c, text, center_x, center_y, max_w):
    font_size = NUM_FONT_SIZE
    while font_size > 8:
        if stringWidth(text, NUM_FONT_NAME, font_size) <= max_w:
            break
        font_size -= 1
    c.setFont(NUM_FONT_NAME, font_size)
    w = stringWidth(text, NUM_FONT_NAME, font_size)
    c.drawString(center_x - w / 2, center_y - font_size / 2.8, text)

def draw_ticket_front(c, x, y, w, h, nums4, ticket_id):
    # Fondo
    if not os.path.exists(TICKET_IMAGE):
        raise FileNotFoundError(f"No se encontró la imagen: {TICKET_IMAGE}")
    c.drawImage(TICKET_IMAGE, x, y, width=w, height=h, preserveAspectRatio=False, mask='auto')

    # ---------- ID ----------
    c.setFont(ID_FONT_NAME, ID_FONT_SIZE)
    c.setFillColorRGB(0, 0, 0)
    id_text = f"ID: {ticket_id:0{ID_DIGITS}d}"
    c.drawString(
        x + w * ID_POS_REL[0],
        y + h * ID_POS_REL[1],
        id_text
    )

    # ---------- Números ----------
    max_box_w = w * 0.28
    for (rx, ry), n in zip(NUM_POS_REL, nums4):
        cx = x + w * rx
        cy = y + h * ry
        _fit_text_center(c, n, cx, cy, max_box_w)

def draw_ticket_back(c, x, y, w, h):
    if os.path.exists(BACK_IMAGE):
        c.drawImage(BACK_IMAGE, x, y, width=w, height=h, preserveAspectRatio=False, mask='auto')

# =========================
# Generación PDF
# =========================
def generar_pdf(
    nombre_pdf="Rifa_6_por_hoja_Carta.pdf",
    total_boletos=600,
    incluir_reverso=True,
    seed=None
):
    if seed is not None:
        random.seed(seed)

    all_numbers = [f"{i:0{DIGITS}d}" for i in range(POOL_SIZE)]
    random.shuffle(all_numbers)

    needed = total_boletos * 4
    if needed > len(all_numbers):
        raise ValueError("No hay suficientes números en el pool.")

    c = canvas.Canvas(nombre_pdf, pagesize=letter)

    usable_w = PAGE_W - 2 * MARGEN_X
    usable_h = PAGE_H - 2 * MARGEN_Y

    ticket_w = (usable_w - (COLS - 1) * GAP_X) / COLS
    ticket_h = (usable_h - (ROWS - 1) * GAP_Y) / ROWS

    idx = 0
    ticket_id = 1
    restantes = total_boletos

    while restantes > 0:
        # -------- Frente --------
        for r in range(ROWS):
            for ccol in range(COLS):
                if restantes <= 0:
                    break
                x = MARGEN_X + ccol * (ticket_w + GAP_X)
                y = PAGE_H - MARGEN_Y - (r + 1) * ticket_h - r * GAP_Y
                nums4 = all_numbers[idx:idx + 4]
                idx += 4

                draw_ticket_front(c, x, y, ticket_w, ticket_h, nums4, ticket_id)
                ticket_id += 1
                restantes -= 1

        c.showPage()

        # -------- Reverso --------
        if incluir_reverso:
            for r in range(ROWS):
                for ccol in range(COLS):
                    x = MARGEN_X + ccol * (ticket_w + GAP_X)
                    y = PAGE_H - MARGEN_Y - (r + 1) * ticket_h - r * GAP_Y
                    draw_ticket_back(c, x, y, ticket_w, ticket_h)
            c.showPage()

    c.save()
    print(f"PDF generado correctamente: {nombre_pdf}")

# =========================
# Main
# =========================
if __name__ == "__main__":
    generar_pdf()
