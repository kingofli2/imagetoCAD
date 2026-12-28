"""Draw a guide from actual DXF fills and editable outlines. Requires dev dependencies."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import ezdxf
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from make_example import make_plate

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "work"))
from image_to_dxf_vtracer import convert
from review import render


def examples():
    plate = make_plate()
    yield "平涂色块", plate
    line = Image.new("RGB", plate.size, "#F8F7EF")
    pen = ImageDraw.Draw(line)
    pen.line([(40, 235), (126, 105), (201, 188), (280, 57)],
             fill="#132E40", width=28, joint="curve")
    yield "粗线条", line
    rgb = np.asarray(plate, dtype=float)
    y, x = np.indices(rgb.shape[:2])
    light = 0.42 + 0.60 * x / plate.width + 0.055 * np.sin(y / 9.0)
    yield "模拟光照", Image.fromarray(np.uint8(np.clip(rgb * light[:, :, None], 0, 255)))


def edges(path, size):
    w, h = size
    scale = 3 * w / 100
    image = Image.new("RGB", (3*w, 3*h), "white")
    draw = ImageDraw.Draw(image)
    for entity in ezdxf.readfile(path).modelspace().query("LWPOLYLINE"):
        pts = [(x*scale, 3*h - y*scale) for x, y in entity.get_points("xy")]
        draw.line(pts + [pts[0]], fill="#134F60", width=4, joint="curve")
    return image.resize(size, Image.Resampling.LANCZOS)


def main():
    page = Image.new("RGB", (1240, 1200), "#EFF4F5")
    pen = ImageDraw.Draw(page)
    heading = ImageFont.truetype("msyhbd.ttc", 31)
    label = ImageFont.truetype("msyhbd.ttc", 25)
    small = ImageFont.truetype("msyh.ttc", 20)
    for j, caption in enumerate(("输入图", "DXF 填充", "闭合边界")):
        pen.text((350+350*j, 55), caption, "#153047", heading, anchor="mm")
    with TemporaryDirectory() as folder:
        base = Path(folder)
        for i, (title, im) in enumerate(examples()):
            src, path = base / "image.png", base / "test.dxf"
            im.save(src)
            stats = convert(src, path)
            replay, audit = render(path, im.size, 100)
            if not audit["passed"]:
                raise RuntimeError(audit["failed_checks"])
            y = 107 + i*356
            for j, pic in enumerate((im, replay, edges(path, im.size))):
                page.paste(pic, (189+j*350, y))
            pen.text((30, y+111), title, "#13374B", label)
            pen.text((30, y+162), f"{stats['hatches']} 个填充", "#19645D", small)
            pen.text((30, y+197), f"{stats['polylines']} 条边界", "#19645D", small)
            print(title, stats["hatches"], stats["polylines"], stats["colors"], stats["holes"])
    page.save(ROOT / "examples" / "comparison.png", optimize=True)


if __name__ == "__main__":
    main()
