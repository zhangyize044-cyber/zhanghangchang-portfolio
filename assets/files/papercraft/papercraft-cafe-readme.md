# 苔与豆 · Moss & Bean — papercraft café homepage

A pop-up paper diorama of a corner coffee house, used as a homepage hero, built with the
`papercraft` skill (Agent Skills) and three.js r187.

## Run it

```bash
cd papercraft-cafe
python -m http.server 8137          # any static server works; modules need http://, not file://
# open http://127.0.0.1:8137/
```

Three.js r187 is vendored in `lib/three.module.js` + `lib/three.core.js`, so the page has **no external
network dependency** — it works offline and inside a preview panel. It still needs to be served over
`http://` (ES modules do not load from `file://`).
Drag on the canvas to look around; click to fold the whole world back into a flat sheet of paper.

## Files

| File | What it is |
|---|---|
| `index.html` | the page: paper-card UI (brand, nav, hero copy, hours) over a full-bleed canvas |
| `scene.js` | the world: palette, printed ground, every piece, the light mood, life |
| `harness.js` | the skill's fixed harness (renderer, lens, PCSS shadows, clock, capture hooks) — unchanged |
| `lib/` | the skill's plumbing (`paperkit-3d.js`, `paperkit-2d.js`, `paper-life.js`, …) plus the vendored three.js |
| `frames/` | review captures |

## The paper spec (also at the top of `scene.js`)

- **Subject** — a shopfront (terracotta roof, printed striped awning, lit windows) with a stone terrace,
  two parasols, ten bistro tables, a brew cart, planters, sacks of beans, a bicycle, three pigeons, one cat.
- **Ground** — a flagstone terrace with a torn paper edge on a sage verge, a pale grit lane curving in
  from the bottom right as the leading line, sage planting beds.
- **Light** — the world's own `cafe` mood: warm-white key `#ffeed8` at 3.5, low (≈32°) and 50° off the camera
  axis so shadows fall sideways into view, a cool fill `#d9e4ee` at 0.56, amber leak `#6d5033` as the
  shadow tint, near-neutral haze.
- **Lens** — 26° FOV, 41° pitch, tilt-shift band across the terrace, 165 standing cards in frame,
  `__papercraft.clips()` reports no card cutting into another.
- **Life** — steam off the cart, falling plane-tree leaves, a flock crossing, dust motes, three pecking
  pigeons, a cat that sits and wanders.

## What is verified

- The page renders with no page errors; `__papercraft.cards()` = 165, `__papercraft.clips()` = `[]`.
- Deterministic frames via `__papercraft.restart()` + `step()`, desktop (1264×805) and phone (390×760 iframe).
- Phone layout: brand and nav stay on one line, hero card fits with both buttons visible.
- Paving/light/geometry were iterated against ~14 review frames in `frames/`.

## Known gaps

- Not measured with `scripts/measure.py` (it needs a sandbox-elevated subprocess), so palette, sharp-band
  and bare-percentage gates are judged by eye against `assets/gallery/pine-forest.jpg`, not passed numerically.
- Close-up card craft is the weakest part: chairs read a little thin from behind, tree crowns are simpler
  than the gallery's (fewer, larger leaf layers), and cast shadows are softer than the reference frames.
- The rise takes ~3–4 s for 165 cards; fine on a real display, but a headless/throttled tab stretches it.