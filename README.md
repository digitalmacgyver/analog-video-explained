# Analog video explainers

Animations, articles and narration scripts that explain analog video to people
with no electronics background, building up to what a time-base corrector does
to a messy videotape signal. Animations are made with
[Manim Community Edition](https://www.manim.community/).

Work in progress: this index is completed as each piece lands.

## Setup

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/python -m pytest -q
```

System tools needed: ffmpeg, cairo and pango (for Manim), and poppler plus
tesseract if you rebuild the reference index.

## Licence

MIT. See [LICENSE](LICENSE).
