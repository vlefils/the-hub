"""Rebuild the three player-facing plans. A grid square represents 1.5 m."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
CELL = 64
LEFT, TOP = 48, 108
INK, PAPER, WALL, FIXTURE = "#202d33", "#f7f5ec", "#31434b", "#96a6a7"


def font(size, bold=False):
    for name in (("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise RuntimeError("Installer Segoe UI ou DejaVu Sans.")


class Plan:
    def __init__(self, title, tint):
        self.image = Image.new("RGB", (1488, 820), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.tint = tint
        self.draw.text((LEFT, 24), title, font=font(43, True), fill=INK)
        self.draw.text((1440, 51), "1 case = 1,5 m", anchor="rm", font=font(25), fill=INK)
        self.rect((0, 0, 16, 10), "#e8e8dd")
        self.points = []

    def xy(self, x, y):
        return round(LEFT + x * CELL), round(TOP + y * CELL)

    def rect(self, box, fill, outline=None, width=2):
        self.draw.rectangle((self.xy(*box[:2]), self.xy(*box[2:])), fill, outline, width)

    def line(self, points, color=WALL, width=7):
        self.draw.line([self.xy(x, y) for x, y in points], fill=color, width=width, joint="curve")

    def mark(self, letter, x, y, label):
        self.points.append((letter, x, y, label))

    def finish(self, filename):
        # A continuous fine lattice also covers furniture, so counting movement is easy.
        layer = Image.new("RGBA", self.image.size)
        grid = ImageDraw.Draw(layer)
        for i in range(17):
            grid.line([self.xy(i, 0), self.xy(i, 10)], fill=(37, 57, 58, 55), width=1)
        for i in range(11):
            grid.line([self.xy(0, i), self.xy(16, i)], fill=(37, 57, 58, 55), width=1)
        self.image.paste(layer, (0, 0), layer)
        self.draw.rectangle((self.xy(0, 0), self.xy(16, 10)), outline=WALL, width=2)
        self.draw.text((1120, TOP), "Repères", font=font(30, True), fill=INK)
        for i, (letter, x, y, label) in enumerate(self.points):
            for px, py in (self.xy(x, y), (1140, TOP + 84 + 81 * i)):
                self.draw.ellipse((px-18, py-18, px+18, py+18), fill=self.tint, outline=PAPER, width=2)
                self.draw.text((px, py-1), letter, font=font(22, True), fill="white", anchor="mm")
            self.draw.text((1172, TOP+82+81*i), label, font=font(22), fill=INK, anchor="lm")
        self.draw.line([(1120, 646), (1162, 646)], fill=WALL, width=7)
        self.draw.text((1172, 646), "Cloison", font=font(21), fill=INK, anchor="lm")
        self.draw.rectangle((1120, 691, 1162, 709), fill=FIXTURE, outline=WALL, width=2)
        self.draw.text((1172, 700), "Mobilier", font=font(21), fill=INK, anchor="lm")
        self.image.save(ROOT / "images" / filename, optimize=True)


def station():
    p = Plan("Station Cendre", "#79402c")
    p.rect((0, 0, 16, 4.2), "#bec5b9")
    for x in range(32):
        p.rect((x/2+.1, .2, x/2+.23, 3.9), "#9c9e8e")
    for y in (.75, 3.4):
        p.line([(0, y), (16, y)], "#69736c", 6)
    p.rect((1, .4, 15, 3.9), "#d0dcce")
    p.line([(3, 3.9), (1, 3.9), (1, .4), (15, .4), (15, 3.9), (13, 3.9)])
    p.line([(4.3, 3.9), (11.7, 3.9)])
    for x in (2, 5, 6.7, 8.4, 10.1, 13.4):
        p.rect((x, .7, x+.85, 1.5), FIXTURE, WALL)
        p.rect((x, 2.8, x+.85, 3.5), FIXTURE, WALL)
    p.line([(0, 4.35), (16, 4.35)], "#98733c", 4)
    for x in (1, 4.5, 9.5):
        p.rect((x, 6.7, x+2.25, 7.7), FIXTURE, WALL)
        p.line([(x+.15, 6.85), (x+2.1, 6.85)], "#eef0db", 4)
    p.line([(12.7, 9.95), (12.7, 7.1), (14, 7.1)])
    p.mark("A", 2.25, 9, "Marché")
    p.mark("B", 3.65, 3.9, "Porte avant")
    p.mark("C", 7.6, 2.15, "Banquettes")
    p.mark("D", 12.35, 3.9, "Seconde porte")
    p.mark("E", 15.1, 8.5, "Passage du Souffle")
    p.finish("plan-quai.png")


def bank():
    p = Plan("Agence des Verrières", "#27536b")
    p.rect((10.5, .15, 15.85, 9.85), "#d1dfe0")
    p.line([(2, 9.9), (.1, 9.9), (.1, .1), (15.9, .1), (15.9, 2)])
    p.line([(15.9, 3.4), (15.9, 9.9), (3.4, 9.9)])
    p.line([(10.5, .1), (10.5, 3.5)])
    p.line([(10.5, 5), (10.5, 9.9)])
    p.line([(10.5, 5.9), (11.3, 5.9)])
    p.line([(12.8, 5.9), (13.7, 5.9), (13.7, 9.9)])
    p.line([(13.7, 5.9), (13.7, 4.9)], "#667f83", 4)
    for x, y in ((2, 3.0), (6.6, 5.8)):
        p.rect((x, y, x+2.75, y+1.25), FIXTURE, WALL)
        p.line([(x+.25,y+.24),(x+2.5,y+.24)], "#ecf1e7", 5)
    p.rect((.65, 6.1, 1.3, 6.8), FIXTURE, WALL)
    p.rect((11.1, 8.3, 13.1, 9), FIXTURE, WALL)
    p.mark("A", 2.7, 9.6, "Entrée de rue")
    p.mark("B", 1.65, 6.3, "Distributeur")
    p.mark("C", 5.7, 4.85, "Îlots des guichets")
    p.mark("D", 12, 7.15, "Cabine et interphone")
    p.mark("E", 15.35, 2.7, "Porte de service")
    p.finish("plan-banque.png")


def pavilion():
    p = Plan("Pavillon des essayages", "#743b52")
    p.rect((12.1, 0, 16, 10), "#d1dfcf")
    p.rect((.15, .15, 5.2, 3.85), "#e2d3d5")
    p.rect((7.7, .15, 12, 3.85), "#dfd3de")
    p.line([(2, 9.9), (.1, 9.9), (.1, .1), (12.1, .1), (12.1, 4.5)])
    p.line([(12.1, 7), (12.1, 9.9), (3.5, 9.9)])
    p.line([(.1, 3.85), (2.4, 3.85)])
    p.line([(3.7, 3.85), (5.2, 3.85), (5.2, .1)])
    p.line([(7.7, .1), (7.7, 3.85), (9, 3.85)])
    p.line([(10.5, 3.85), (12.1, 3.85)])
    p.rect((3.3, 5.3, 7.6, 6.2), FIXTURE, WALL)
    p.rect((7.2, 4.8, 7.6, 5.3), FIXTURE, WALL)
    for x in (.65, 1.35, 2.05):
        p.rect((x, .55, x+.42, 2.1), FIXTURE, WALL)
    p.rect((8.5, .6, 10.8, 1.15), FIXTURE, WALL)
    for y in (1.1, 8.1):
        p.rect((14.4, y, 15.5, y+1.15), "#95ada0", WALL)
    for i in range(5):
        p.line([(12.1, 4.55+i*.5), (12.1, 4.8+i*.5)], "#9f6379", 5)
    p.mark("A", 2.75, 9.55, "Entrée des invités")
    p.mark("B", 5.5, 5.7, "Comptoir de Rami")
    p.mark("C", 3.65, 2.05, "Vestiaire")
    p.mark("D", 10.3, 2.45, "Salon privé")
    p.mark("E", 14.2, 5.75, "Cour publique")
    p.finish("plan-pavillon.png")


if __name__ == "__main__":
    station()
    bank()
    pavilion()
