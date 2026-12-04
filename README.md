# The World Today — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/DigitalDreams-Px/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/DigitalDreams-Px/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Bounty: [Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)

A program entry for the make.fun bounty "Sum up 4 December's world news in
one image": it draws a newspaper front page — **The World Today** — summing
up Friday 4 December 2026 and writes it to `/output/entry.png`.

The front page leads with India passing the delimitation and women's
reservation Bills (a third of seats reserved for women, and the Lok Sabha
set to grow from 550 to 850 members), then a Russian missile hitting a Kyiv
shopping centre on the third straight day of strikes, Nvidia chief Jensen
Huang grilled by a US Senate committee over chips smuggled to China, the UN
weather agency calling this the strongest El Nino on record, a magnitude
5.5 quake in Turkey, and Gukesh drawing Game 8 of the World Chess
Championship — plus an "Also today" band covering the UAE quitting the
Sudan Quad, the UN's $2.8bn Horn of Africa appeal, Gaza camps flooded,
Norway axing its Nobel Peace Prize chief, Haaland's scoring milestone, and
the Senate sending the Epstein files bill to Trump.

Everything is drawn from code with the Python standard library only — a
hand-built 5x7 bitmap font, rectangles, circles and lines painted onto a
1024x1024 canvas and encoded as a PNG. No image files are copied in, no
network is used, and the output is deterministic: run it twice and the
bytes are identical.

## Run it

```sh
python3 main.py
```

It writes the front page to `/output/entry.png` (or
`$MAKEFUN_OUTPUT_DIR/entry.png` when that is set).
