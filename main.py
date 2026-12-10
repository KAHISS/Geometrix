import argparse
import csv
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw


IMAGE_SIZE = 480
PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_ROOT / "imagens_formas"
SHAPE_RADIUS = 150
SHAPES = (
    "triangulo",
    "quadrado",
    "circulo",
    "retangulo",
    "losango",
    "hexagono",
    "icosaedro",
    "decagono",
    "undecagono",
    "pentagono",
)


def positive_integer(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("o valor deve ser maior que zero")
    return number


def hex_color(value: str) -> tuple[int, int, int]:
    color = value.removeprefix("#")
    valid_characters = "0123456789abcdefABCDEF"
    if len(color) != 6 or any(
        character not in valid_characters for character in color
    ):
        raise argparse.ArgumentTypeError(
            "use uma cor hexadecimal no formato #RRGGBB"
        )
    return (
        int(color[0:2], 16),
        int(color[2:4], 16),
        int(color[4:6], 16),
    )


def regular_polygon(sides: int) -> list[tuple[float, float]]:
    vertices = []
    for index in range(sides):
        angle = -math.pi / 2 + 2 * math.pi * index / sides
        vertices.append(
            (SHAPE_RADIUS * math.cos(angle), SHAPE_RADIUS * math.sin(angle))
        )
    return vertices


def icosahedron_geometry() -> tuple[
    list[tuple[float, float]], list[tuple[int, int]]
]:
    golden_ratio = (1 + math.sqrt(5)) / 2
    vertices_3d = (
        [(0, y, z) for y in (-1, 1) for z in (-golden_ratio, golden_ratio)]
        + [(x, y, 0) for x in (-1, 1) for y in (-golden_ratio, golden_ratio)]
        + [(x, 0, z) for x in (-golden_ratio, golden_ratio) for z in (-1, 1)]
    )
    edges = [
        (first, second)
        for first in range(len(vertices_3d))
        for second in range(first + 1, len(vertices_3d))
        if math.isclose(
            sum(
                (vertices_3d[first][axis] - vertices_3d[second][axis]) ** 2
                for axis in range(3)
            ),
            4,
            abs_tol=1e-8,
        )
    ]

    angles = [math.radians(random.uniform(0, 360)) for _ in range(3)]
    projected_vertices = []
    for x, y, z in vertices_3d:
        y, z = (
            y * math.cos(angles[0]) - z * math.sin(angles[0]),
            y * math.sin(angles[0]) + z * math.cos(angles[0]),
        )
        x, z = (
            x * math.cos(angles[1]) + z * math.sin(angles[1]),
            -x * math.sin(angles[1]) + z * math.cos(angles[1]),
        )
        x, y = (
            x * math.cos(angles[2]) - y * math.sin(angles[2]),
            x * math.sin(angles[2]) + y * math.cos(angles[2]),
        )
        projected_vertices.append((x, y))

    max_radius = max(math.hypot(x, y) for x, y in projected_vertices)
    scale = SHAPE_RADIUS / max_radius
    return [(x * scale, y * scale) for x, y in projected_vertices], edges


def shape_geometry(
    shape: str,
) -> tuple[list[tuple[float, float]], list[tuple[int, int]]]:
    if shape == "circulo":
        return [], []
    if shape == "triangulo":
        vertices = regular_polygon(3)
    elif shape == "quadrado":
        vertices = regular_polygon(4)
    elif shape == "retangulo":
        vertices = [(-SHAPE_RADIUS, -90), (SHAPE_RADIUS, -90),
                    (SHAPE_RADIUS, 90), (-SHAPE_RADIUS, 90)]
    elif shape == "losango":
        vertices = [(0, -SHAPE_RADIUS), (110, 0), (0, SHAPE_RADIUS), (-110, 0)]
    elif shape == "hexagono":
        vertices = regular_polygon(6)
    elif shape == "icosaedro":
        return icosahedron_geometry()
    elif shape == "decagono":
        vertices = regular_polygon(10)
    elif shape == "undecagono":
        vertices = regular_polygon(11)
    else:
        vertices = regular_polygon(5)
    edges = [
        (index, (index + 1) % len(vertices))
        for index in range(len(vertices))
    ]
    return vertices, edges


def position_vertices(
    vertices: list[tuple[float, float]], size: int, thickness: int
) -> list[tuple[float, float]]:
    angle = math.radians(random.uniform(0, 360))
    cos_angle = math.cos(angle)
    sin_angle = math.sin(angle)
    rotated = [
        (x * cos_angle - y * sin_angle, x * sin_angle + y * cos_angle)
        for x, y in vertices
    ]
    min_x = min(x for x, _ in rotated)
    max_x = max(x for x, _ in rotated)
    min_y = min(y for _, y in rotated)
    max_y = max(y for _, y in rotated)
    max_dimension = max(max_x - min_x, max_y - min_y)
    scale = size / max_dimension
    rotated = [(x * scale, y * scale) for x, y in rotated]
    min_x = min(x for x, _ in rotated)
    max_x = max(x for x, _ in rotated)
    min_y = min(y for _, y in rotated)
    max_y = max(y for _, y in rotated)
    margin = thickness / 2 + 1
    offset_x = random.uniform(margin - min_x, IMAGE_SIZE - margin - max_x)
    offset_y = random.uniform(margin - min_y, IMAGE_SIZE - margin - max_y)
    return [(x + offset_x, y + offset_y) for x, y in rotated]


def convex_hull(
    points: list[tuple[float, float]],
) -> list[tuple[float, float]]:
    sorted_points = sorted(set(points))

    def cross(
        origin: tuple[float, float],
        first: tuple[float, float],
        second: tuple[float, float],
    ) -> float:
        return (first[0] - origin[0]) * (second[1] - origin[1]) - (
            first[1] - origin[1]
        ) * (second[0] - origin[0])

    lower: list[tuple[float, float]] = []
    for point in sorted_points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)

    upper: list[tuple[float, float]] = []
    for point in reversed(sorted_points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)

    return lower[:-1] + upper[:-1]


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Gera imagens de varias formas com contorno configuravel."
        )
    )
    parser.add_argument("quantidade", type=positive_integer)
    parser.add_argument("--tamanho-min", type=positive_integer, required=True)
    parser.add_argument("--tamanho-max", type=positive_integer, required=True)
    parser.add_argument("--borda-min", type=positive_integer, required=True)
    parser.add_argument("--borda-max", type=positive_integer, required=True)
    parser.add_argument("--cor", type=hex_color, required=True)
    args = parser.parse_args()

    if args.tamanho_min > args.tamanho_max:
        parser.error("--tamanho-min deve ser menor ou igual a --tamanho-max")
    if args.borda_min > args.borda_max:
        parser.error("--borda-min deve ser menor ou igual a --borda-max")
    if args.tamanho_max + args.borda_max + 2 > IMAGE_SIZE:
        parser.error(
            "tamanho-max + borda-max + 2 deve ser menor ou igual a "
            f"{IMAGE_SIZE} pixels"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for shape in SHAPES:
        for index in range(1, args.quantidade + 1):
            size = random.randint(args.tamanho_min, args.tamanho_max)
            thickness = random.randint(args.borda_min, args.borda_max)
            image = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), "white")
            draw = ImageDraw.Draw(image)

            if shape == "circulo":
                margin = thickness / 2 + 1
                radius = size / 2
                center_x = random.uniform(
                    margin + radius, IMAGE_SIZE - margin - radius
                )
                center_y = random.uniform(
                    margin + radius, IMAGE_SIZE - margin - radius
                )
                draw.ellipse(
                    (
                        center_x - radius,
                        center_y - radius,
                        center_x + radius,
                        center_y + radius,
                    ),
                    fill=args.cor,
                    outline="black",
                    width=thickness,
                )
            else:
                base_vertices, edges = shape_geometry(shape)
                vertices = position_vertices(base_vertices, size, thickness)
                if shape == "icosaedro":
                    draw.polygon(convex_hull(vertices), fill=args.cor)
                    for start, end in edges:
                        draw.line(
                            (vertices[start], vertices[end]),
                            fill="black",
                            width=thickness,
                        )
                else:
                    draw.polygon(
                        vertices,
                        fill=args.cor,
                        outline="black",
                        width=thickness,
                    )

            filename = f"{shape}_{index:04d}.jpg"
            image.save(OUTPUT_DIR / filename, quality=95)

    with (PROJECT_ROOT / "imagens.csv").open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(("arquivo", "forma"))
        for shape in SHAPES:
            for image_path in sorted(OUTPUT_DIR.glob(f"{shape}_*.jpg")):
                writer.writerow((image_path.name, shape))

    print(
        f"{args.quantidade} imagens por forma salvas em "
        f"{OUTPUT_DIR} ({len(SHAPES) * args.quantidade} imagens geradas)."
    )


if __name__ == "__main__":
    main()
