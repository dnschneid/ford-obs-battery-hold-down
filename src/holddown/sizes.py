"""Battery sizes that fit the OBS carrier: no wider front-to-back than group 65.

Only the width (front to back, including the hold-down foot) matters to the
hold-down, so groups sharing a width share a part. Widths are BCI nominal, except
group 65, which is the reference the OEM hold-down was made for.
"""

from dataclasses import dataclass

from .params import Params


@dataclass(frozen=True)
class Size:
    name: str                 # file stem suffix
    width: float              # inches
    groups: tuple[str, ...]   # battery groups this part fits
    fit_adjust: float = 0.0   # offset correction found by test-fitting (inches)

    def params(self, margin: float = 0.0) -> Params:
        return Params(width=self.width, offset_margin=self.fit_adjust + margin)


SIZES = (
    # The OEM part's reference width (BCI nominal is 7 1/2").
    Size("65", 7.375, ("65",)),
    Size("58", 7 + 3 / 16, ("58", "58R")),
    Size("75-78", 7 + 1 / 16, ("75", "78")),
    # Fit-tested with an H7 (+0.35"; nominal +0.5" is too thick). H5 and H6 share its foot.
    Size("H5-H7", 6 + 7 / 8, ("H7 / 94R / L4", "H6 / 48 / L3", "H5 / 47 / L2"), -0.15),
    Size("35-96R", 6 + 7 / 8, ("35", "96R")),
    Size("24-34", 6 + 13 / 16, ("24", "24F", "27", "27F", "34", "34R", "86")),
)


def by_name(name: str) -> Size:
    for s in SIZES:
        if s.name == name or name in (g.split(" ")[0] for g in s.groups):
            return s
    raise KeyError(name)
