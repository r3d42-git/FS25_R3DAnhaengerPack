"""Authored TK and DK visual meshes in GIANTS coordinates."""
from mathutils import Vector

from layout import DROP
import turntable
import dk_layout
import dk20_layout
import drawbar
import trailer_hitch
import bed
from geometry import Geometry
import trailer_layout as tk
import tk20_layout as tk20
from trailer_lamps import lamps


def visual(g, spec=tk):
    dk = spec in (dk_layout, dk20_layout)
    extension = spec.EXTEND
    # Keep the aft bump stops forward of the hinge as the deck rolls back.
    bed.visual(g, rear_stop=-1.86-extension, body=spec.BODY, integrated_seats=dk, join_stops=not dk)
    # The body hierarchy is lowered as a unit at assembly time. Only its
    # fixed bolsters share a mesh with the running gear in road coordinates.
    for ((_, part), _), tris in g.parts.items():
        if part == 'Chassis':
            offset = Vector((0, -turntable.BED_DROP if dk else -DROP, 0))
            tris[:] = [(a+offset, b+offset, c+offset, n) for a,b,c,n in tris]
    if dk:
        turntable.build(g, long=spec is dk20_layout)
    else:
        drawbar.build(g, spec.AXLES, extension)
    lights = Geometry()
    lamps(lights)
    offset = Vector((0, 0, tk.LAMP_OFFSET-extension))
    for group, tris in lights.parts.items():
        for a,b,c,n in tris:
            # The two number-plate lamps follow the lowered plate.
            plate = max(abs(p.x) for p in (a,b,c)) < .25 and a.z < -4
            shift = offset if not plate else offset+Vector((0,-trailer_hitch.PLATE_DROP,0))
            g.parts[group].append((a+shift,b+shift,c+shift,n))
