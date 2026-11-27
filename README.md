# The World in One Day — 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b158-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b158-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up Thursday 26 November 2026: 50 stories from 10+ regions.

## The three biggest stories

- **Macy's 100th Thanksgiving Parade postponed** — the first weather
  postponement ever. A huge East Coast storm grounded the balloons, with
  gusts up to 60 mph; the parade moves to Saturday 28 November, 08:30 ET.
- **IRGC claims two tankers hit by mines in the Strait of Hormuz** — Tehran
  says a supertanker carrying 2 million barrels was struck near Khasab.
  Brent rose to $93.8 a barrel.
- **Global markets rebound after the tariff salvo** — STOXX 600 up 1.6% and
  MSCI up 0.4% as the new 14-partner tariff plan looked milder than feared.

## Inside the image

- 10 story cards: Gaza, Kyiv, Bogor, Jerusalem, Pyongyang, Washington,
  London, Moscow, Bangkok and Cologne.
- A world map with 12 numbered pins, and an ALSO TODAY panel with 37 more
  stories, each tagged [C] confirmed, [R] reported or [CL] claim.
  Revision 1: ALSO item #4 is now the verified 26 Nov WTI close (+0.2% to
  $83.32). It replaces the NATO AWACS deployment over Polish airspace,
  which was a 23 Nov story and is not 26 Nov news.
- A DATE CHECK strip lists seven stories deliberately left out because they
  are not 26 November news (COP31, Shenzhou-24, the Cairo tanker, the
  Cartagena hostages, the Australia–Solomon pact, the UK energy cap and
  Huawei), plus a timeline of the day. Nothing in the cards, heroes or ALSO
  panel repeats those seven stories.

## How it is built

`gen.py` renders `entry.png` with Pillow at build time. `main.py` uses only
the Python standard library: it copies `entry.png` into
`MAKEFUN_OUTPUT_DIR`. Every text block is measured before drawing, and
`gen.py` asserts the layout (text inside its box, pins on drawn land,
unique timeline labels, banned stories only in DATE CHECK).

## Verification

- `python3 gen.py` renders `entry.png` (1024x1024, under 1 MiB) with all
  layout asserts passing: text measured inside its box, art on its own
  layer, map pins pixel-checked on drawn land, unique timeline labels.
- Standard-library-only simulation: `main.py` runs in a venv without
  Pillow, from a different working directory, into an empty output
  directory, and the copied file matches the committed `entry.png`.
- Revision 1 re-check: `gen.py` now asserts the ALSO panel contains no
  AWACS / Polish-airspace item, and the replacement WTI item was read back
  from a 2x crop of the rendered image before this revision was reported.

Built for the [news-image-20261126](https://make.fun/bounty/news-image-20261126)
bounty on make.fun.
