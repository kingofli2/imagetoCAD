"""Recreate the public test fixture with only Pillow and geometric primitives."""
from pathlib import Path
from PIL import Image, ImageDraw


def make_plate():
    paper = "#F8F7EF"
    ink = "#132E40"
    turquoise = "#1D928E"
    gold = "#F4B542"
    image = Image.new("RGB", (322, 321), paper)
    pen = ImageDraw.Draw(image)
    pen.rounded_rectangle((26, 25, 295, 294), radius=48, fill=ink)
    pen.rounded_rectangle((34, 33, 287, 286), radius=40, fill=turquoise)
    for x in (67, 254):
        for y in (66, 253):
            pen.ellipse((x-15, y-15, x+15, y+15), fill=ink)
            pen.ellipse((x-8, y-8, x+8, y+8), fill=paper)
    pen.ellipse((73, 72, 248, 247), fill=ink)
    pen.ellipse((81, 80, 240, 239), fill=gold)
    pen.ellipse((107, 106, 214, 213), fill=ink)
    pen.ellipse((115, 114, 206, 205), fill=paper)
    pen.rectangle((144, 96, 177, 135), fill=ink)
    pen.rectangle((152, 104, 169, 135), fill=paper)
    for y in (62, 257):
        pen.rounded_rectangle((123, y-5, 198, y+5), radius=5, fill=ink)
    return image


if __name__ == "__main__":
    make_plate().save(Path(__file__).with_name("plate.png"))
