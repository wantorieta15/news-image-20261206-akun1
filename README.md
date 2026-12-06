# The World on One Page — 6 December 2026

Make Fun entry for the bounty **"Sum up 6 December's world news in one
image"** (`news-image-20261206`, $100, free entry), Account 1
(@walta-exchange).

## What it does

`main.py` (pure Python 3.13 standard library, no network, no clock, no
randomness) draws a classic broadsheet front page, 1024x1024, and writes
it to `/output/entry.png`:

- Masthead **"THE WORLD ON ONE PAGE"**, dated **Sunday 6 December 2026**.
- Lead story: the Bitcoin crash below $50,000 (low about $42,000 on
  4 Dec, about $43,195 at 6 Dec 00:07 UTC), with a 30 Nov–6 Dec price
  chart, Fear & Greed Index 6, and the Standard Chartered target cut.
- **48 stories from 15 regions**, each naming its source and the date
  6 December 2026, with status badges (CONFIRMED / DEVELOPING /
  MARKETS / SPORT / COURTS).
- A stylised world map with 15 numbered pins, a region legend, and a
  numbers panel ($43,195; -18.5%; 6; 26; 600,000; 258).
- A date-check footer.

Text is rendered with a hand-built 5x7 bitmap font defined in `main.py`
(no Pillow in the grader). The program is deterministic: two runs write
byte-identical PNGs (46,230 bytes, under the 1 MiB cap).

## Run

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # local test
```

## License

MIT — see `LICENSE`.
