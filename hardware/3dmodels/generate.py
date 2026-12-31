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


def terminal(x):
    """L-shaped terminal, 0.2 wide, bent towards the solder tail."""
    t = 0.22  # approx.
    toe, heel = REAR + 0.6, REAR - 0.5
    front = FRONT + 0.9

    def near(y, z):
        return cq.selectors.BoxSelector(
            (x - 1, y - 0.01, z - 0.01), (x + 1, y + 0.01, z + 0.01)
        )

    bent = (
        cq.Workplane("YZ", origin=(x - 0.1, 0, 0))
        .polyline(
            [(heel, 2.1), (heel, 0), (toe, 0), (toe, t), (heel + t, t), (heel + t, 2.1)]
        )
        .close()
        .extrude(0.2)
    )
    bent = bent.edges(near(heel, 0)).fillet(0.36)
    bent = bent.edges(near(heel + t, t)).fillet(0.14)
    bent = bent.edges(near(toe, t)).fillet(0.12)
    bent = bent.edges(near(toe, 0)).fillet(0.05)
    for z in (0.55, 1.35):
        beam = box(x - 0.1, x + 0.1, front, heel + 0.1, z, z + 0.25)
        bent = bent.union(beam.faces("<Y").edges("|X").fillet(0.1))
    return bent


def connector(n):
    a, b, d = SIZES[n]
    xs = [(i - (n - 1) / 2) * PITCH for i in range(n)]
    opening = a - 2.15  # approx.
    tongue = a - 3.3  # approx.

    # Solder nails: 0.2 thick, 2.2 long, on both sides
    nails = None
    for side in (-1, 1):
        x0, x1 = sorted((side * b / 2, side * (b / 2 + 0.2)))
        nail = box(x0, x1, FRONT + 0.1, FRONT + 2.3, 0, 4.6).edges("|X").fillet(0.2)
        nails = nail if nails is None else nails.union(nail)

    pins = None
    for x in xs:
        pins = terminal(x) if pins is None else pins.union(terminal(x))

    # Housing: narrower at the front, where the nails are; lower at the rear.
    # Radii are approx.
    body = sym(a, FRONT + 1.25, REAR, Z0, Z1).union(
        sym(b, FRONT, FRONT + 1.25, Z0, Z1)
    )
    body = body.cut(sym(a + 1, REAR - 1.9, REAR + 1, Z1 - 0.7, Z1 + 1))
    body = body.edges("|Z").fillet(0.15)
    body = body.faces(">Z").edges().fillet(0.1)
    # Frame around the window stays higher at the rear
    frame = sym(d + 0.9, REAR - 2.1, REAR, Z1 - 1.0, Z1 - 0.25)
    frame = frame.faces(">Y").edges("|Z").fillet(0.15)
    body = body.union(frame.faces(">Z").edges("not <Y").fillet(0.08))
    # Mating cavity and the latch slot above it
    cavity = sym(opening, FRONT - 1, REAR - 1.0, Z0 + 0.35, 3.2)
    body = body.cut(cavity.edges("|Y").fillet(0.25))
    latch = sym(d + 0.3, FRONT - 1, REAR - 1.0, 3.0, Z1 - 0.6)
    body = body.cut(latch.edges("|Y and >Z").fillet(0.2))
    # Tongue
    shelf = sym(tongue, FRONT + 0.5, REAR - 0.9, 1.75, Z_PICK)
    body = body.union(shelf.faces("<Y").edges().fillet(0.12))
    # Window, 2.4 deep
    window = sym(d, REAR - 3.4, REAR - 1.0, Z_PICK, Z1 + 1)
    body = body.cut(window.edges("|Z").fillet(0.15))
    # Slots at the rear for the vertical part of the terminals (approx.)
    for x in xs:
        slot = box(x - 0.27, x + 0.27, REAR - 0.55, REAR + 1, Z0 - 1, 2.3)
        body = body.cut(slot.edges("|Y and >Z").fillet(0.1))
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
