"""Real Code 128 (subset B) barcode generation, stdlib only.

Produces the bar/space module pattern, an SVG label, a printable PDF label
(black rectangles drawn into a minimal PDF), and a tkinter-canvas drawing
helper. Code 128-B covers printable ASCII (32-126). Checksum per spec:
(start + sum(position * value)) mod 103.
"""
import os

# Code 128 symbol width patterns, values 0..106 (bar/space widths, 6 digits;
# stop = 7 digits). Standard published table.
PATTERNS = (
 "212222","222122","222221","121223","121322","131222","122213","122312","132212","221213",
 "221312","231212","112232","122132","122231","113222","123122","123221","223211","221132",
 "221231","213212","223112","312131","311222","321122","321221","312212","322112","322211",
 "212123","212321","232121","111323","131123","131321","112313","132113","132311","211313",
 "231113","231311","112133","112331","132131","113123","113321","133121","313121","211331",
 "231131","213113","213311","213131","311123","311321","331121","312113","312311","332111",
 "314111","221411","431111","111224","111422","121124","121421","141122","141221","112214",
 "112412","122114","122411","142112","142211","241211","221114","413111","241112","134111",
 "111242","121142","121241","114212","124112","124211","411212","421112","421211","212141",
 "214121","412121","111143","111341","131141","114113","114311","411113","411311","113141",
 "114131","311141","411131","211412","211214","211232","2331112")
START_B, STOP = 104, 106

def encode_values(text):
    """Text -> Code128-B symbol values incl. start, checksum, stop."""
    text = str(text)
    if not text:
        raise ValueError("barcode text cannot be empty")
    values = []
    for ch in text:
        o = ord(ch)
        if not (32 <= o <= 126):
            raise ValueError(f"Code128-B supports printable ASCII only; bad char {ch!r}")
        values.append(o - 32)
    checksum = (START_B + sum((i + 1) * v for i, v in enumerate(values))) % 103
    return [START_B] + values + [checksum, STOP]

def modules(text):
    """'1'=bar '0'=space module string incl. 10-module quiet zones."""
    out = ["0" * 10]
    for v in encode_values(text):
        bar = True
        for w in PATTERNS[v]:
            out.append(("1" if bar else "0") * int(w))
            bar = not bar
    out.append("0" * 10)
    return "".join(out)

def bars(text):
    """[(x_modules, width_modules)] for black bars only (no quiet zone offset removed)."""
    mods, out, i = modules(text), [], 0
    while i < len(mods):
        if mods[i] == "1":
            j = i
            while j < len(mods) and mods[j] == "1":
                j += 1
            out.append((i, j - i)); i = j
        else:
            i += 1
    return out

def svg_label(text, name="", price=None, module_px=2, height=60):
    mods = modules(text)
    w = len(mods) * module_px
    rects = "".join(f'<rect x="{x*module_px}" y="18" width="{bw*module_px}" height="{height}"/>'
                    for x, bw in bars(text))
    label = f"{name}  PKR {price}" if price is not None else name
    esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{height+52}">'
            f'<rect width="100%" height="100%" fill="white"/>'
            f'<text x="{w//2}" y="13" font-family="monospace" font-size="12" text-anchor="middle">{esc(label)}</text>'
            f'<g fill="black">{rects}</g>'
            f'<text x="{w//2}" y="{height+34}" font-family="monospace" font-size="13" text-anchor="middle">{esc(text)}</text></svg>')

def save_svg(text, path, name="", price=None):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg_label(text, name, price))
    return path

def pdf_label(text, path, name="", price=None, copies=1):
    """Printable A4 sheet of barcode labels (vector rectangles, no fonts needed for bars)."""
    mods = modules(text); mw = 1.6  # points per module
    label_w, label_h = len(mods) * mw + 16, 92
    per_row = max(1, int(555 // label_w)); rows = []
    ops = []
    def esc(s): return str(s).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    for n in range(copies):
        col, row = n % per_row, n // per_row
        x0, y0 = 20 + col * label_w, 800 - row * label_h
        if y0 < 60: break
        title = f"{name}  PKR {price}" if price is not None else name
        ops.append(f"BT /F1 9 Tf {x0+8:.1f} {y0-2:.1f} Td ({esc(title)}) Tj ET")
        for x, bw in bars(text):
            ops.append(f"{x0+8+x*mw:.2f} {y0-52:.1f} {bw*mw:.2f} 42 re f")
        ops.append(f"BT /F1 10 Tf {x0+8:.1f} {y0-66:.1f} Td ({esc(text)}) Tj ET")
    stream = "\n".join(ops).encode("latin-1", "replace")
    objs = [b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>",
            b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream"]
    objs.append(b"<< /Type /Page /Parent 4 0 R /MediaBox [0 0 595 842] "
                b"/Resources << /Font << /F1 1 0 R >> >> /Contents 2 0 R >>")
    objs.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objs.append(b"<< /Type /Catalog /Pages 4 0 R >>")
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out)); out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
    for off in offsets: out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs)+1} /Root 5 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f: f.write(bytes(out))
    return path

def draw_on_canvas(canvas, text, x=10, y=10, module_px=2, height=60, fill="black"):
    """Draw bars on a tkinter Canvas; returns total width in px."""
    for bx, bw in bars(text):
        canvas.create_rectangle(x + bx * module_px, y, x + (bx + bw) * module_px,
                                y + height, fill=fill, outline=fill)
    return len(modules(text)) * module_px
