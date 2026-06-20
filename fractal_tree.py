"""
Fractal Tree Generator
========================
Özyinelemeli (recursive) algoritmalar ve L-sistemleri kullanarak fraktal
ağaçlar, eğreltiotu (fern) ve diğer doğal-görünümlü desenler üretir.
Çıktı, tarayıcıda veya herhangi bir SVG görüntüleyicide açılabilen bir
.svg dosyasıdır.

Kullanım:
    python fractal_tree.py                              # Varsayılan ağaç
    python fractal_tree.py --depth 12 --angle 25 --randomness 0.3
    python fractal_tree.py --style fern --output eğreltiotu.svg
    python fractal_tree.py --style fractal_plant --depth 5

Stiller: tree, fern, fractal_plant (Barnsley benzeri L-sistem)

Hiçbir harici kütüphane gerekmez, sadece standart kütüphane kullanılır.
"""

import argparse
import math
import random


class SVGCanvas:
    def __init__(self, width: int, height: int, background: str = "#0d1117"):
        self.width = width
        self.height = height
        self.background = background
        self.elements = []

    def add_line(self, x1, y1, x2, y2, color: str, stroke_width: float):
        self.elements.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{stroke_width:.2f}" stroke-linecap="round" />'
        )

    def add_circle(self, cx, cy, r, color):
        self.elements.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{color}" />')

    def save(self, path: str):
        svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}">',
            f'<rect width="{self.width}" height="{self.height}" fill="{self.background}" />',
        ]
        svg.extend(self.elements)
        svg.append("</svg>")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(svg))


def lerp_color(c1: tuple, c2: tuple, t: float) -> str:
    """İki RGB renk arasında doğrusal interpolasyon yapar."""
    r = int(c1[0] + (c2[0] - c1[0]) * t)
    g = int(c1[1] + (c2[1] - c1[1]) * t)
    b = int(c1[2] + (c2[2] - c1[2]) * t)
    return f"rgb({r},{g},{b})"


def draw_tree(canvas: SVGCanvas, x, y, angle, length, depth, max_depth,
              angle_delta, randomness, branch_color, leaf_color):
    if depth == 0 or length < 1:
        # Yaprak noktası ekle
        canvas.add_circle(x, y, 2.5, leaf_color)
        return

    x2 = x + length * math.cos(math.radians(angle))
    y2 = y - length * math.sin(math.radians(angle))

    t = depth / max_depth
    color = lerp_color(
        tuple(int(branch_color[i:i+2], 16) for i in (1, 3, 5)),
        tuple(int(leaf_color[i:i+2], 16) for i in (1, 3, 5)),
        1 - t,
    )
    stroke_width = max(depth * 0.6, 0.5)
    canvas.add_line(x, y, x2, y2, color, stroke_width)

    new_length = length * random.uniform(0.68, 0.78)
    jitter = lambda: random.uniform(-randomness * 15, randomness * 15)

    # Sağ dal
    draw_tree(canvas, x2, y2, angle - angle_delta + jitter(), new_length,
               depth - 1, max_depth, angle_delta, randomness, branch_color, leaf_color)
    # Sol dal
    draw_tree(canvas, x2, y2, angle + angle_delta + jitter(), new_length,
               depth - 1, max_depth, angle_delta, randomness, branch_color, leaf_color)

    # Bazen üçüncü bir orta dal ekle (daha gerçekçi görünüm için)
    if random.random() < 0.3 and depth > 2:
        draw_tree(canvas, x2, y2, angle + jitter() * 0.5, new_length * 0.8,
                   depth - 2, max_depth, angle_delta, randomness, branch_color, leaf_color)


# --- L-System tabanlı desenler (eğreltiotu, fractal plant) ---

L_SYSTEMS = {
    "fern": {
        "axiom": "X",
        "rules": {
            "X": "F+[[X]-X]-F[-FX]+X",
            "F": "FF",
        },
        "angle": 25,
        "start_angle": 75,
        "length": 5,
        "iterations": 5,
    },
    "fractal_plant": {
        "axiom": "X",
        "rules": {
            "X": "F-[[X]+X]+F[+FX]-X",
            "F": "FF",
        },
        "angle": 22.5,
        "start_angle": 80,
        "length": 4,
        "iterations": 6,
    },
}


def generate_l_system_string(axiom: str, rules: dict, iterations: int) -> str:
    current = axiom
    for _ in range(iterations):
        current = "".join(rules.get(ch, ch) for ch in current)
    return current


def _trace_l_system_points(l_string: str, start_angle, segment_length, angle_delta):
    """Önce tüm segmentleri (x1,y1,x2,y2,depth) olarak hesaplar, çizmeden."""
    x, y = 0.0, 0.0
    angle = start_angle
    stack = []
    depth = 0
    segments = []

    for ch in l_string:
        if ch == "F":
            new_x = x + segment_length * math.cos(math.radians(angle))
            new_y = y - segment_length * math.sin(math.radians(angle))
            segments.append((x, y, new_x, new_y, depth))
            x, y = new_x, new_y
        elif ch == "+":
            angle += angle_delta
        elif ch == "-":
            angle -= angle_delta
        elif ch == "[":
            stack.append((x, y, angle, depth))
            depth += 1
        elif ch == "]":
            x, y, angle, depth = stack.pop()

    return segments


def draw_l_system(canvas: SVGCanvas, l_string: str, start_angle, segment_length,
                   angle_delta, color_start, color_end, margin: float = 0.08):
    """L-sistemi izler, sınırlayıcı kutusunu hesaplar ve canvas'a sığacak
    şekilde ölçekleyip ortalayarak çizer."""
    segments = _trace_l_system_points(l_string, start_angle, segment_length, angle_delta)
    if not segments:
        return

    xs = [s[0] for s in segments] + [s[2] for s in segments]
    ys = [s[1] for s in segments] + [s[3] for s in segments]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    raw_w = max(max_x - min_x, 1e-6)
    raw_h = max(max_y - min_y, 1e-6)

    usable_w = canvas.width * (1 - 2 * margin)
    usable_h = canvas.height * (1 - 2 * margin)
    scale = min(usable_w / raw_w, usable_h / raw_h)

    offset_x = canvas.width / 2 - (min_x + max_x) / 2 * scale
    offset_y = canvas.height * (1 - margin) - max_y * scale

    max_depth = max(s[4] for s in segments) or 1

    for (x1, y1, x2, y2, depth) in segments:
        t = min(depth / max_depth, 1.0)
        color = lerp_color(
            tuple(int(color_start[i:i+2], 16) for i in (1, 3, 5)),
            tuple(int(color_end[i:i+2], 16) for i in (1, 3, 5)),
            t,
        )
        sx1, sy1 = x1 * scale + offset_x, y1 * scale + offset_y
        sx2, sy2 = x2 * scale + offset_x, y2 * scale + offset_y
        canvas.add_line(sx1, sy1, sx2, sy2, color, max(2.2 - t * 1.6, 0.5))


def main():
    parser = argparse.ArgumentParser(description="Fraktal ağaç / L-sistem görselleştirici (SVG çıktısı)")
    parser.add_argument("--style", choices=["tree", "fern", "fractal_plant"], default="tree")
    parser.add_argument("--depth", type=int, default=10, help="Ağaç için özyineleme derinliği")
    parser.add_argument("--angle", type=float, default=22.0, help="Dallanma açısı (derece)")
    parser.add_argument("--randomness", type=float, default=0.25, help="0.0-1.0 arası rastgelelik miktarı")
    parser.add_argument("--width", type=int, default=900)
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--output", type=str, default=None, help="Çıktı SVG dosya adı")
    parser.add_argument("--branch-color", type=str, default="#5c4033", help="Dal rengi (hex)")
    parser.add_argument("--leaf-color", type=str, default="#7fff6b", help="Yaprak rengi (hex)")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    canvas = SVGCanvas(args.width, args.height)
    output_name = args.output or f"{args.style}.svg"

    if args.style == "tree":
        draw_tree(
            canvas,
            x=args.width / 2, y=args.height * 0.95,
            angle=90, length=args.height * 0.18,
            depth=args.depth, max_depth=args.depth,
            angle_delta=args.angle, randomness=args.randomness,
            branch_color=args.branch_color, leaf_color=args.leaf_color,
        )
    else:
        config = L_SYSTEMS[args.style]
        l_string = generate_l_system_string(config["axiom"], config["rules"], config["iterations"])
        draw_l_system(
            canvas, l_string,
            start_angle=config["start_angle"],
            segment_length=config["length"],
            angle_delta=config["angle"],
            color_start=args.branch_color, color_end=args.leaf_color,
        )

    canvas.save(output_name)
    print(f"Fraktal '{args.style}' stilinde üretildi: {output_name}")
    print(f"Tarayıcınızda açarak görüntüleyebilirsiniz.")


if __name__ == "__main__":
    main()
