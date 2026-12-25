import os
import struct
import zlib

W = H = 1024

GLYPHS = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    "-": [0, 0, 0, 31, 0, 0, 0],
    "0": [14, 17, 19, 21, 25, 17, 14],
    "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 2, 4, 8, 31],
    "3": [30, 1, 1, 14, 1, 1, 30],
    "4": [2, 6, 10, 18, 31, 2, 2],
    "5": [31, 16, 30, 1, 1, 17, 14],
    "6": [6, 8, 16, 30, 17, 17, 14],
    "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14],
    "9": [14, 17, 17, 15, 1, 2, 12],
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14],
    "D": [30, 17, 17, 17, 17, 17, 30],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [14, 17, 16, 23, 17, 17, 14],
    "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [14, 4, 4, 4, 4, 4, 14],
    "L": [16, 16, 16, 16, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 21, 19, 17, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14],
    "V": [17, 17, 17, 17, 17, 10, 4],
    "W": [17, 17, 17, 21, 21, 21, 10],
    "X": [17, 17, 10, 4, 10, 17, 17],
    "Y": [17, 17, 10, 4, 4, 4, 4],
}


class Canvas:
    def __init__(self, color):
        self.buf = bytearray(bytes(color) * (W * H))

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, min(x0, x1)), min(W, max(x0, x1))
        y0, y1 = max(0, min(y0, y1)), min(H, max(y0, y1))
        row = bytes(color) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.buf[i:i + len(row)] = row

    def ellipse(self, x0, y0, x1, y1, color):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
        for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            span = rx * (1 - dy * dy) ** 0.5
            self.rect(int(cx - span), y, int(cx + span) + 1, y + 1, color)

    def text(self, x, y, message, scale, color):
        cursor = x
        for ch in message:
            rows = GLYPHS.get(ch, GLYPHS[" "])
            for row, bits in enumerate(rows):
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(
                            cursor + col * scale,
                            y + row * scale,
                            cursor + (col + 1) * scale,
                            y + (row + 1) * scale,
                            color,
                        )
            cursor += 6 * scale
        return cursor

    def save(self, path):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw.extend(self.buf[y * stride:(y + 1) * stride])

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as handle:
            handle.write(png)


def draw():
    c = Canvas((18, 72, 42))
    c.rect(0, 0, W, 180, (12, 48, 30))
    c.ellipse(70, 40, 250, 220, (28, 110, 58))
    c.ellipse(760, 20, 980, 200, (24, 96, 52))
    c.rect(70, 210, 954, 900, (244, 236, 214))
    c.rect(70, 210, 954, 300, (176, 42, 48))
    c.text(150, 232, "WISP OPEN", 8, (255, 244, 220))
    c.text(150, 340, "FELIX-5 6", 10, (28, 48, 36))
    c.rect(120, 450, 904, 458, (176, 42, 48))
    c.text(150, 490, "HOLE", 7, (90, 70, 40))
    c.text(430, 490, "SUM", 7, (90, 70, 40))
    c.text(700, 490, "BYTES", 7, (90, 70, 40))
    c.rect(120, 560, 904, 700, (255, 250, 236))
    c.text(170, 600, "1", 10, (28, 48, 36))
    c.text(430, 600, "SUM", 10, (28, 48, 36))
    c.text(700, 600, "164", 10, (176, 42, 48))
    c.text(150, 760, "1 HOLE SOLVED", 7, (28, 48, 36))
    c.ellipse(820, 760, 880, 820, (250, 250, 246))
    c.rect(848, 700, 856, 790, (40, 40, 40))
    c.rect(856, 700, 910, 728, (220, 48, 48))
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw().save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
