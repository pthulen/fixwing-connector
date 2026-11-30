"""The product geometry: a snap-fit wing joint around a square dowel spar.

Two halves meet at the joint between the centre wing section and an outer
wing section. Both are as thick as the wing, replacing the foam skins so
they sit flush with the wing surface.

  centre half  glued onto the dowel in the centre section. Two springy arms
               stick out of its joint face, each with a hook at the tip.
  outer half   glued into the outer wing; the dowel slides through it. The
               arms slide into its channels and the hooks pop up into
               windows in its top surface: that's the click. Press both
               hooks down through the windows to release the wing.

Geometry is first built in the ASSEMBLED position, because that is easier
to reason about:
    X = chord (front to back), Y = span (+Y toward the wing tip),
    Z = thickness (+Z is the wing's top skin), z = 0 is mid-thickness,
    y = 0 is the joint face where the two halves meet.
build() then turns each half upside down so the top skin (the outside of
the wing) prints against the bed: a smooth outer face, no supports, and the
arms flex along the layers rather than across them.

Run this file directly to see both halves latched together in OCP CAD Viewer.
"""

from build123d import *

from design import printer
from design.params import Params


def snap_strain(p: Params) -> float:
    """Peak stretch in a snap arm while it bends to let the hook pass.

    Standard cantilever snap-fit formula: strain = 1.5 * t * deflection / L^2,
    t = arm thickness, deflection = how far the hook must move (its height),
    L = free arm length up to the hook. Must stay under printer.SNAP_MAX_STRAIN.
    """
    deflection = p.roof + printer.CLEARANCE_SLIP
    free_length = p.arm_length - p.hook_length
    return 1.5 * p.arm_thickness * deflection / free_length**2


def _arm_xs(p: Params) -> tuple[float, float]:
    """Chord positions of the two arms: the middle of each 10 mm flange."""
    x = p.dowel / 2 + p.flange / 2
    return (-x, x)


def _top_chamfer(part: Part, size: float) -> Part:
    # Same idea as features.base_chamfer, but on the TOP face, because these
    # parts print upside down with the top skin on the bed.
    return chamfer(part.edges().group_by(Axis.Z)[-1], size)


def _dowel_hole(p: Params) -> Part:
    # Square hole along Y, long enough to pass through either half. The
    # slip gap gives a sliding fit (outer half) and a glue gap (centre half).
    hole = p.dowel + 2 * printer.CLEARANCE_SLIP
    return Box(hole, 200, hole)


def _arm(p: Params) -> Part:
    """One snap arm with its hook, centred on x = 0, reaching from y = 0 to +Y."""
    z_top = p.wing_thickness / 2
    # The arm sits just under the outer half's roof (with slip clearance).
    arm_top = z_top - p.roof - printer.CLEARANCE_SLIP

    # The beam. It starts 1 mm back inside the centre half so the two fuse.
    beam = Pos(0, (p.arm_length - 1) / 2, arm_top - p.arm_thickness / 2) * Box(
        p.arm_width, p.arm_length + 1, p.arm_thickness
    )

    # The hook, drawn as a side-view outline (Y across, Z up) and extruded
    # sideways. Plane.YZ maps a sketch's (x, y) to world (Y, Z).
    #   - flat vertical face toward the joint: this is what holds the wing on
    #   - short flat top, flush with the wing skin: the button you press
    #   - ramp at the tip: pushes the arm down as the wing slides on
    lock_y = p.arm_length - p.hook_length
    outline = Polygon(
        (lock_y, arm_top),
        (lock_y, z_top),
        (p.arm_length - p.hook_ramp, z_top),
        (p.arm_length, arm_top),
        align=None,  # use the points exactly as given, don't re-centre them
    )
    hook = extrude(Plane.YZ * outline, amount=p.arm_width / 2, both=True)
    return beam + hook


def center_half_assembled(p: Params) -> Part:
    width = p.dowel + 2 * p.flange
    body = Pos(0, -p.center_length / 2, 0) * Box(width, p.center_length, p.wing_thickness)
    body = _top_chamfer(body, p.chamfer)
    body -= _dowel_hole(p)
    for x in _arm_xs(p):
        body += Pos(x, 0, 0) * _arm(p)
    return body


def outer_half_assembled(p: Params) -> Part:
    s = printer.CLEARANCE_SLIP
    width = p.dowel + 2 * p.flange
    z_top = p.wing_thickness / 2
    body = Pos(0, p.outer_length / 2, 0) * Box(width, p.outer_length, p.wing_thickness)
    body = _top_chamfer(body, p.chamfer)  # before the windows, so their edges stay sharp
    body -= _dowel_hole(p)

    # Channel for each arm: open at the joint face, under the roof. Below the
    # arm it leaves room for the arm to bend down by the hook's full height.
    hook_height = p.roof + s
    channel_top = z_top - p.roof
    channel_bottom = channel_top - s - p.arm_thickness - (hook_height + s)
    channel_len = p.arm_length + s
    channel = Pos(0, (channel_len - 1) / 2, (channel_top + channel_bottom) / 2) * Box(
        p.arm_width + 2 * s, channel_len + 1, channel_top - channel_bottom
    )

    # Window through the roof where the hook pops up. Its joint-side edge sits
    # just CLEARANCE_PRESS short of the hook's locking face: almost no play.
    win_start = p.arm_length - p.hook_length - printer.CLEARANCE_PRESS
    win_end = p.arm_length + s
    window = Pos(0, (win_start + win_end) / 2, z_top) * Box(
        p.arm_width + 2 * s, win_end - win_start, 2 * p.roof + 2
    )

    for x in _arm_xs(p):
        body -= Pos(x, 0, 0) * (channel + window)
    return body


def to_print(part: Part) -> Part:
    """Flip upside down (top skin on the bed) and centre on the bed origin."""
    flipped = Rot(180, 0, 0) * part  # half-turn about X: top becomes bottom
    box = flipped.bounding_box()
    return Pos(-box.center().X, -box.center().Y, -box.min.Z) * flipped


def build(p: Params) -> dict[str, Part]:
    """All printed parts for one variant, keyed by file name."""
    strain = snap_strain(p)
    if strain > printer.SNAP_MAX_STRAIN:
        raise ValueError(
            f"snap arms would stretch {strain:.1%} (limit {printer.SNAP_MAX_STRAIN:.0%}); "
            "make arm_length longer or arm_thickness thinner"
        )
    return {
        "center": to_print(center_half_assembled(p)),
        "outer": to_print(outer_half_assembled(p)),
    }


if __name__ == "__main__":
    # Imported here, not at the top, so tests and export don't need the viewer.
    from ocp_vscode import show

    p = Params()
    # A short piece of dowel through both halves, for reference.
    dowel = Box(p.dowel, p.center_length + p.outer_length + 20, p.dowel)
    show(
        center_half_assembled(p),
        outer_half_assembled(p),
        Pos(0, (p.outer_length - p.center_length) / 2, 0) * dowel,
        names=["center half", "outer half", "dowel"],
        alphas=[1.0, 0.5, 0.3],
    )
