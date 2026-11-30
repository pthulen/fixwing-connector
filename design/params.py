"""Every dimension a customer might want changed, with sensible defaults.

variants.yaml overrides these per size variant; anything a variant doesn't
mention keeps the default below. All lengths are millimetres.

"Span" is along the dowel (out toward the wing tip), "chord" is front to
back, "thickness" is skin to skin.
"""

from dataclasses import dataclass, fields, replace
from pathlib import Path

import yaml

from design import printer

VARIANTS_FILE = Path(__file__).parent.parent / "variants.yaml"


# frozen=True makes instances read-only, so a build can't accidentally
# mutate the parameters it was given.
@dataclass(frozen=True)
class Params:
    # --- Measured on the airframe ---
    dowel: float = 9.54  # mm, square dowel side (calipers, several spots)
    wing_thickness: float = 19.5  # mm, skin to skin at the dowel (2 x 5 mm foam + dowel)
    flange: float = 10.0  # mm, how far the connector reaches fore and aft of the dowel

    # --- Connector body ---
    center_length: float = 15.0  # mm, span length of the half glued in the centre section
    outer_length: float = 22.0  # mm, span length of the half glued in the outer wing

    # --- Snap arms (on the centre half) and their channels (in the outer half) ---
    arm_length: float = 18.0  # mm, how far each arm reaches past the joint
    arm_width: float = 6.0  # mm, arm size in the chord direction
    arm_thickness: float = 1.6  # mm, arm size in the thickness direction (sets stiffness)
    hook_length: float = 3.0  # mm, span length of the hook at the arm tip
    hook_ramp: float = 2.0  # mm, span length of the hook's lead-in ramp
    roof: float = 1.4  # mm, outer half's top wall over the arm (the hook pokes through it)

    chamfer: float = 0.4  # mm, chamfer on edges touching the bed

    def wall_checks(self) -> dict[str, float]:
        """Thicknesses that must be at least printer.MIN_WALL (checked by tests)."""
        channel_w = self.arm_width + 2 * printer.CLEARANCE_SLIP
        dowel_hole = self.dowel + 2 * printer.CLEARANCE_SLIP
        return {
            "roof": self.roof,
            "arm_thickness": self.arm_thickness,
            "flange wall beside channel": (self.flange - channel_w) / 2,
            "wall above/below dowel": (self.wing_thickness - dowel_hole) / 2,
            "hook top flat": self.hook_length - self.hook_ramp,
        }


def load_variants(path: Path = VARIANTS_FILE) -> dict[str, Params]:
    """Read variants.yaml into {variant name: Params}."""
    data = yaml.safe_load(path.read_text()) or {}
    allowed = {f.name for f in fields(Params)}
    variants = {}
    for name, overrides in data.items():
        overrides = overrides or {}
        unknown = set(overrides) - allowed
        if unknown:
            raise ValueError(f"variants.yaml: {name!r} has unknown params {sorted(unknown)}")
        variants[name] = replace(Params(), **overrides)
    return variants
