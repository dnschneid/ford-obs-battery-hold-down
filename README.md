# ford-obs-battery-hold-down

[![build](https://github.com/dnschneid/ford-obs-battery-hold-down/actions/workflows/build.yml/badge.svg)](https://github.com/dnschneid/ford-obs-battery-hold-down/actions/workflows/build.yml)

A 3D-printable battery hold-down for 1987–96 ("OBS") Ford F-series trucks and Broncos, in the
OEM size and in sizes for narrower batteries such as H7 / 94R AGMs.

<img src="https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-H5-H7.iso.png" alt="H7 hold-down, battery side" width="32%"> <img src="https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-H5-H7.iso_back.png" alt="H7 hold-down, carrier side" width="32%"> <img src="https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-H5-H7.end.png" alt="H7 hold-down profile" width="32%">

The OBS battery carrier latches the back of the battery's base ledge (foot) under a lip, and a
plastic block bolted at the front wedges it back into that latch. The stock block only fits a
group 65. A narrower battery sits back against the latch, leaving its front foot out of the
block's reach. These parts keep the stock block's carrier side and bolt hole, and extend the
battery side to meet the foot.

## Pick a size

Only the battery's front-to-back width (including the foot) matters, so groups with the same
width share a part. Every group listed fits the carrier; heights and lengths differ, but the
hold-down only clamps the base.

| Part | Battery groups | Width | Status | Download |
|---|---|---|---|---|
| `holddown-65` | 65 (stock) | 7 3/8" | Tested | [STL](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-65.stl) · [STEP](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-65.step) |
| `holddown-H5-H7` | H7 / 94R / L4, H6 / 48 / L3, H5 / 47 / L2 | 6 7/8" | Tested (H7) | [STL](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-H5-H7.stl) · [STEP](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-H5-H7.step) |
| `holddown-58` | 58, 58R | 7 3/16" | Untested | [STL](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-58.stl) · [STEP](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-58.step) |
| `holddown-75-78` | 75, 78 | 7 1/16" | Untested | [STL](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-75-78.stl) · [STEP](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-75-78.step) |
| `holddown-35-96R` | 35, 96R | 6 7/8" | Untested | [STL](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-35-96R.stl) · [STEP](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-35-96R.step) |
| `holddown-24-34` | 24, 24F, 27, 27F, 34, 34R, 86 | 6 13/16" | Untested | [STL](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-24-34.stl) · [STEP](https://github.com/dnschneid/ford-obs-battery-hold-down/raw/previews/holddown-24-34.step) |

Every part, with more views, is on the
[`previews` branch](https://github.com/dnschneid/ford-obs-battery-hold-down/tree/previews), rebuilt
from `main` by CI. STLs are in mm and already oriented for printing. STEPs are in mm, as
installed.

The untested sizes use BCI nominal widths. The H7 needed 0.15" less than nominal, so if an
untested size is too thick to fit, rebuild it with `--margin -0.15` (see
[Customizing](#customizing)). If you fit one, please open an issue saying how it went.

## Printing

Tested in PETG. The part is about 84 × 30–45 × 36 mm and 55–95 g, depending on size.

- **Orientation:** as exported: upside down, top face on the bed. No supports. The bolt seat
  bridges ~20 mm, so turn on bridge detection.
- **Layers:** 0.4 mm nozzle, 0.2 mm layers.
- **Walls:** 6 perimeters, 6 top / 5 bottom layers.
- **Infill:** 50% gyroid, or 100% for the most stiffness and creep resistance (+25–30 g).
- **PETG:** 240–245 °C nozzle, 70–80 °C bed. 20–40% fan, 100% for bridges. ≤ 40 mm/s, outer
  walls ≤ 25 mm/s. 0.1–0.2 mm elephant-foot compensation. No z-hop; use combing / avoid
  crossing perimeters instead. Dry the filament first (65 °C, 4 h).

Don't print it base down: it stands on two small pads, and the channel and heel overhangs curl
up into the nozzle.

## Installing

Seat the battery's back foot under the carrier's rear lip, drop the hold-down in front with its
grooves on the carrier's locating columns, and bolt it down with a flat washer under the bolt
head (3/4" OD fits the seat). Tighten it snug, not hard: PETG creeps under sustained load,
especially in a hot engine bay. Re-check the bolt after the first week of driving. If the part
keeps relaxing, print it in ASA or PC.

## Customizing

The model is [CadQuery](https://cadquery.readthedocs.io/) Python, managed with
[uv](https://docs.astral.sh/uv/).

```sh
uv sync
uv run pytest
uv run holddown-build                  # every size -> out/holddown-<size>.{step,stl,*.svg}
uv run holddown-build --width 6.9      # one part for a 6.9" wide battery
uv run holddown-build --margin -0.15   # every size, 0.15" thinner on the battery side
```

- [`src/holddown/params.py`](src/holddown/params.py): every dimension, in inches.
- [`src/holddown/sizes.py`](src/holddown/sizes.py): battery groups and widths.
- [`src/holddown/part.py`](src/holddown/part.py): the geometry, built in mm.
- [`docs/measurements.md`](docs/measurements.md): the OEM part's measurements and how the
  sizes are derived.

For a live view in VS Code, install the OCP CAD Viewer extension and run
`from ocp_vscode import show; from holddown import *; show(make_part(Params(width=6.875)))`.

## License

[CC BY-SA 4.0](LICENSE).
