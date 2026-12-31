"""Generate simplified 3D models of the Molex CLIK-Mate 502386 receptacles.

    pip install cadquery
    python generate.py

Overall size, pitch, terminals and nails follow Molex drawing SD-502386-001.
Dimensions marked "approx." are not given there and are estimated.

Axes match the KiCad footprint: X along the pins, +Y towards the solder tails,
Z up, Z = 0 on the board, origin at the footprint origin.
"""

from pathlib import Path

import cadquery as cq

PITCH = 1.25
REAR, FRONT = 1.8, -2.6  # housing depth 4.4
Z0, Z1 = 0.1, 5.55  # housing height 5.45, tails and nails reach 0.1 lower
Z_PICK = Z1 - 2.95  # top of the tongue, seen through the window

# circuits: (A, B, D) from the drawing
SIZES = {3: (7.1, 6.0, 2.6), 4: (8.35, 7.25, 3.4)}

HOUSING = cq.Color(0.89, 0.85, 0.72)
METAL = cq.Color(0.82, 0.82, 0.80)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(
        x1 - x0, y1 - y0, z1 - z0, centered=False
    ).translate((x0, y0, z0))


def sym(width, y0, y1, z0, z1):
    return box(-width / 2, width / 2, y0, y1, z0, z1)


def connector(n):
    a, b, d = SIZES[n]
    xs = [(i - (n - 1) / 2) * PITCH for i in range(n)]
    opening = a - 2.15  # approx.
    tongue = a - 3.3  # approx.

    # Solder nails: 0.2 thick, 2.2 long, on both sides
    nails = None
    for side in (-1, 1):
        x0, x1 = sorted((side * b / 2, side * (b / 2 + 0.2)))
        nail = box(x0, x1, FRONT + 0.1, FRONT + 2.3, 0, 4.6)
        nails = nail if nails is None else nails.union(nail)

    # Terminals: 0.2 wide, tail 0.6 behind the housing
    pins = None
    for x in xs:
        pin = (
            box(x - 0.1, x + 0.1, REAR - 0.5, REAR + 0.6, 0, 0.6)
            .union(box(x - 0.1, x + 0.1, REAR - 1.0, REAR - 0.4, 0.35, 1.6))
            .union(box(x - 0.1, x + 0.1, FRONT + 0.9, REAR - 0.9, 0.55, 0.8))
            .union(box(x - 0.1, x + 0.1, FRONT + 0.9, REAR - 0.9, 1.35, 1.6))
        )
        pins = pin if pins is None else pins.union(pin)

    # Housing: narrower at the front, where the nails are; lower at the rear
    body = sym(a, FRONT + 1.25, REAR, Z0, Z1).union(
        sym(b, FRONT, FRONT + 1.25, Z0, Z1)
    )
    body = body.cut(sym(a + 1, REAR - 1.9, REAR, Z1 - 0.7, Z1))
    # Frame around the window stays higher at the rear
    body = body.union(sym(d + 0.9, REAR - 1.9, REAR, Z1 - 1.0, Z1 - 0.25))
    # Mating cavity and the latch slot above it
    body = body.cut(sym(opening, FRONT, REAR - 1.0, Z0 + 0.35, 3.2))
    body = body.cut(sym(d + 0.3, FRONT, REAR - 1.0, 3.2, Z1 - 0.6))
    # Tongue
    body = body.union(sym(tongue, FRONT + 0.5, REAR - 0.9, 1.75, Z_PICK))
    # Window, 2.4 deep
    body = body.cut(sym(d, REAR - 3.4, REAR - 1.0, Z_PICK, Z1))
    body = body.cut(pins).cut(nails)

    return (
        cq.Assembly(name=f"CLIK-Mate_502386-{n:02d}70")
        .add(body, name="housing", color=HOUSING)
        .add(pins, name="terminals", color=METAL)
        .add(nails, name="nails", color=METAL)
    )


if __name__ == "__main__":
    out = Path(__file__).parent
    for n in SIZES:
        model = connector(n)
        name = f"CLIK-Mate_502386-{n:02d}70_1x{n:02d}_P1.25mm_Horizontal.step"
        model.export(str(out / name))
        bb = model.toCompound().BoundingBox()
        print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm")
