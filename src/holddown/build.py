"""Export hold-downs to out/: STEP + STL for printing, SVG views for review.

With no arguments, builds every size in sizes.SIZES. `--width` builds one part for a
battery of that width (inches, front to back including the hold-down foot).
"""

import argparse
from pathlib import Path

import cadquery as cq

from .params import MM_PER_IN, Params
from .part import make_part, print_oriented
from .sizes import SIZES

_SVG = {"width": 700, "height": 520, "marginLeft": 20, "marginTop": 20, "strokeWidth": -1.0,
        "showHidden": False}

# name: (projection direction, roll about it so +z reads as up)
VIEWS = {
    "iso": ((1, -1, 0.6), 180),        # from the battery side
    "iso_back": ((-1, 1, 0.6), 180),  # from the carrier side
    "iso_bottom": ((1, -1, -0.6), 180),
    "end": ((0, -1, 0), 270),  # the profile, battery to the right
}


def _svg(shape: cq.Shape, path: Path, direction, roll: float) -> None:
    shape = shape.rotate(cq.Vector(), cq.Vector(*direction), roll)
    cq.exporters.export(shape, str(path), opt={**_SVG, "projectionDir": direction})


def build(p: Params, stem: str, out: Path) -> None:
    part = make_part(p)
    cq.exporters.export(part, str(out / f"{stem}.step"))
    # STEP stays in the design frame; the STL is ready to print (top face on the bed).
    cq.exporters.export(print_oriented(part, p), str(out / f"{stem}.stl"),
                        tolerance=0.01, angularTolerance=0.1)
    for view, (direction, roll) in VIEWS.items():
        _svg(part.val(), out / f"{stem}.{view}.svg", direction, roll)
    # Section through the hole (y = 0), seen from the same side as "end".
    half = part.val().cut(cq.Solid.makeBox(200, 100, 200, cq.Vector(-100, -100, -50)))
    _svg(half, out / f"{stem}.section.svg", *VIEWS["end"])
    s = part.val()
    bb = s.BoundingBox()
    print(f"{stem}: offset {p.offset:+.3f} in, volume {s.Volume() / MM_PER_IN**3:.2f} in^3, "
          f"bbox {bb.xlen / MM_PER_IN:.3f} x {bb.ylen / MM_PER_IN:.3f} x "
          f"{bb.zlen / MM_PER_IN:.3f} in")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-o", "--out", type=Path, default=Path("out"))
    ap.add_argument("--width", type=float, help="battery width, inches")
    ap.add_argument("--margin", type=float, default=0.0,
                    help="extra offset toward the battery, inches")
    ap.add_argument("--name", help="file stem for --width (default holddown-<width>in)")
    args = ap.parse_args()
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)

    if args.width is not None:
        jobs = [(Params(width=args.width, offset_margin=args.margin),
                 args.name or f"holddown-{args.width:g}in")]
    else:
        jobs = [(s.params(args.margin), f"holddown-{s.name}") for s in SIZES]
    for p, stem in jobs:
        build(p, stem, out)


if __name__ == "__main__":
    main()
