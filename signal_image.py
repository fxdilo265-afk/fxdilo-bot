"""Расми сигнал: сатҳҳои Entry, SL ва TP. Ин скриншоти чарти TradingView нест."""
import io
import math
import os

from PIL import Image, ImageDraw, ImageFont

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

BG, CARD, LINE = "#0b0f14", "#131a22", "#1f2a36"
TEXT, MUTED = "#e6edf3", "#8b98a5"
GREEN, RED, GOLD = "#22c55e", "#ef4444", "#eab308"
GREEN_ZONE, RED_ZONE = "#12301f", "#371a1e"

SIZE = 1200
PAD = 64
TOP, BOTTOM = 290, 1040      # майдони сатҳҳо
ZONE_RIGHT = 620
LABEL_LEFT = 700
LABEL_HEIGHT = 96
LABEL_GAP = 112

LEVELS = [("entry", "ENTRY", TEXT), ("sl", "STOP LOSS", RED),
          ("tp1", "TP1", GREEN), ("tp2", "TP2", GREEN), ("tp3", "TP3", GREEN)]


def font(size, bold=False):
    return ImageFont.truetype(os.path.join(FONTS, f"Inter-{'Bold' if bold else 'Regular'}.otf"), size)


def fit(draw, text, size, width, bold=True):
    """Матни дарозро хурд мекунад, то ба паҳно ғунҷад"""
    while size > 16 and draw.textlength(text, font=font(size, bold)) > width:
        size -= 2
    return font(size, bold)


def number(value):
    try:
        n = float(str(value).replace(",", "").strip())
    except ValueError:
        return None
    return n if math.isfinite(n) else None


def label_positions(ys):
    """Ҷойи навиштаҷот (ys аз боло ба поён), то якдигарро напӯшанд"""
    out = []
    for y in ys:
        out.append(max(y, out[-1] + LABEL_GAP) if out else y)
    limit = BOTTOM
    for i in reversed(range(len(out))):
        out[i] = min(out[i], limit)
        limit = out[i] - LABEL_GAP
    return out


def draw_signal(data, time_text):
    """PNG (bytes) бармегардонад, ё None агар Entry ва ақаллан як сатҳи дигар рақам набошанд"""
    levels = []
    for key, name, color in LEVELS:
        price = number(data.get(key))
        if price is not None:
            levels.append((price, key, name, color, str(data[key]).strip()))
    prices = {key: price for price, key, *_ in levels}
    if "entry" not in prices or len(set(prices.values())) < 2:
        return None

    high, low = max(prices.values()), min(prices.values())

    def y_of(price):
        return round(TOP + (high - price) / (high - low) * (BOTTOM - TOP))

    img = Image.new("RGB", (SIZE, SIZE), BG)
    d = ImageDraw.Draw(img)

    direction = str(data.get("direction") or "").upper()
    action, accent = {"LONG": ("BUY", GREEN), "SHORT": ("SELL", RED)}.get(direction, (direction, MUTED))
    symbol = str(data.get("symbol") or "UNKNOWN").upper()

    # Сарлавҳа
    d.rectangle((0, 0, SIZE, 12), fill=accent)
    d.text((PAD, 125), symbol, font=fit(d, symbol, 92, 730), fill=TEXT, anchor="lm")
    if action:
        d.rounded_rectangle((SIZE - PAD - 270, 70, SIZE - PAD, 180), 22, fill=accent)
        d.text((SIZE - PAD - 135, 125), action, font=fit(d, action, 60, 230), fill=BG, anchor="mm")

    # Минтақаҳои зарар ва фоида
    entry_y = y_of(prices["entry"])
    targets = [prices[k] for k in ("tp1", "tp2", "tp3") if k in prices]
    if targets:
        far_y = y_of(max(targets, key=lambda p: abs(p - prices["entry"])))
        d.rectangle((PAD, min(entry_y, far_y), ZONE_RIGHT, max(entry_y, far_y)), fill=GREEN_ZONE)
    if "sl" in prices:
        sl_y = y_of(prices["sl"])
        d.rectangle((PAD, min(entry_y, sl_y), ZONE_RIGHT, max(entry_y, sl_y)), fill=RED_ZONE)

    # Сатҳҳо
    levels.sort(key=lambda item: -item[0])
    ys = [y_of(item[0]) for item in levels]
    for (_, key, name, color, raw), y, ly in zip(levels, ys, label_positions(ys)):
        d.line((PAD, y, ZONE_RIGHT, y), fill=color, width=6 if key == "entry" else 4)
        d.line((ZONE_RIGHT, y, LABEL_LEFT, ly), fill=color, width=3)
        half = LABEL_HEIGHT // 2
        d.rounded_rectangle((LABEL_LEFT, ly - half, SIZE - PAD, ly + half), 16, fill=CARD, outline=color, width=3)
        d.text((LABEL_LEFT + 24, ly), name, font=font(28), fill=color, anchor="lm")
        d.text((SIZE - PAD - 24, ly), raw, font=fit(d, raw, 46, 220), fill=TEXT, anchor="rm")

    # Поён
    d.line((PAD, 1112, SIZE - PAD, 1112), fill=LINE, width=2)
    d.text((PAD, 1154), "FXDILO", font=font(36, True), fill=TEXT, anchor="lm")
    d.text((PAD + d.textlength("FXDILO ", font=font(36, True)), 1154), "FAST SCALP",
           font=font(36, True), fill=GOLD, anchor="lm")
    d.text((SIZE - PAD, 1154), time_text, font=font(30), fill=MUTED, anchor="rm")

    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()
