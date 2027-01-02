"""Setzt Bildschirmfotos der App auf Mint mit Titel: python rahmen.py <Ordner mit PNG> <Zielordner>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TITEL = {
    "1-heute": "Jeden Morgen\num 06:00 informiert",
    "2-meldungen": "Kurz eingeordnet\nfürs Kundengespräch",
    "3-podcast": "Das Briefing\nals Podcast",
    "4-archiv": "Alle Briefings\nzum Nachlesen",
}
MINT, TINTE = "#7FC9C2", "#10201F"


def rahmen(quelle: Path, titel: str) -> Image.Image:
    foto = Image.open(quelle).convert("RGB")
    b, h = foto.size
    bild = Image.new("RGB", (b, h), MINT)
    schrift = ImageFont.truetype(str(Path(__file__).with_name("outfit-600.ttf")), round(b * 0.092))
    ImageDraw.Draw(bild).multiline_text((b / 2, h * 0.055), titel, font=schrift, fill=TINTE,
                                        anchor="ma", align="center", spacing=round(b * 0.02))
    # Foto mit dunklem Rand, unten angeschnitten
    breite = round(b * 0.84)
    foto = foto.resize((breite, round(h * 0.84)), Image.LANCZOS)
    rand, radius = round(b * 0.016), round(b * 0.115)
    x, y = (b - breite) // 2, round(h * 0.19)
    ImageDraw.Draw(bild).rounded_rectangle((x - rand, y - rand, x + breite + rand, h + radius * 2),
                                          radius + rand, fill=TINTE)
    maske = Image.new("L", foto.size, 0)
    ImageDraw.Draw(maske).rounded_rectangle((0, 0, breite, foto.height + radius), radius, fill=255)
    bild.paste(foto, (x, y), maske)
    return bild


if __name__ == "__main__":
    von, nach = Path(sys.argv[1]), Path(sys.argv[2])
    nach.mkdir(parents=True, exist_ok=True)
    for name, titel in TITEL.items():
        rahmen(von / f"{name}.png", titel).save(nach / f"{name}.png")
        print(nach / f"{name}.png")
