from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw


def combine_screenshots(
    *,
    input_dir: Path,
    output: Path,
    padding: int = 24,
    label_height: int = 28,
    images_per_row: int = 5,
    max_image_width: int = 360,
) -> Path:
    if images_per_row < 1:
        raise ValueError("images_per_row must be >= 1")

    files = sorted(input_dir.glob("*.png"))
    if not files:
        raise RuntimeError("No screenshots found to combine.")

    images = []
    for path in files:
        img = Image.open(path).convert("RGB")
        if img.width > max_image_width:
            scaled_height = int(round(img.height * (max_image_width / img.width)))
            img = img.resize((max_image_width, scaled_height), Image.Resampling.LANCZOS)
        images.append(img)

    rows: list[list[tuple[Image.Image, Path]]] = []
    current_row: list[tuple[Image.Image, Path]] = []
    for img, path in zip(images, files):
        if len(current_row) >= images_per_row:
            rows.append(current_row)
            current_row = []
        current_row.append((img, path))
    if current_row:
        rows.append(current_row)

    row_widths = []
    row_heights = []
    for row in rows:
        row_width = sum(img.width for img, _ in row) + padding * (len(row) - 1)
        row_height = max(img.height + label_height for img, _ in row)
        row_widths.append(row_width)
        row_heights.append(row_height)

    canvas_width = max(row_widths) + (padding * 2)
    canvas_height = sum(row_heights) + (padding * (len(rows) + 1))
    canvas = Image.new("RGB", (canvas_width, canvas_height), (245, 245, 245))
    draw = ImageDraw.Draw(canvas)

    y = padding
    for row, row_height in zip(rows, row_heights):
        x = padding
        for img, path in row:
            draw.text((x, y), path.name, fill=(30, 30, 30))
            canvas.paste(img, (x, y + label_height))
            x += img.width + padding
        y += row_height + padding

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output)
    return output
