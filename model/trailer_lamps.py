"""Rear lamp arrangement shared with the authored SK 30 study."""
from mathutils import Vector

from geometry import Geometry
import rear


def lamps(g):
    # The same R3D castings, prismatic lenses and reflectors as the tractor.
    light = Geometry()
    rear.build(light)
    rear.sources(light, 1, 'Left')
    rear.sources(light, -1, 'Right')
    for ((_, name), mat), tris in light.parts.items():
        g.part(name)
        for a,b,c,n in tris:
            if max(a.y,b.y,c.y) < .70:  # truck's separate plate carrier
                continue
            shift=Vector((-.040 if a.x>0 else .040,.034,-2.39))
            g.parts[g.current,mat].append((a+shift,b+shift,c+shift,n))
    g.part('Heckleuchten')
    for s in (-1,1):
        for size, depth, key in [(.090, -3.796, 'silver'),(.079, -3.798, 'reflector')]:
            x = s*1.067
            g.face(key,[(x-size,.629,depth),(x+size,.629,depth),(x,.629-1.6*size,depth)])
        g.box('black',(s*.177,.755,-4.054),(.078,.023,.042),.005)
        g.box('opticGlass',(s*.177,.742,-4.057),(.064,.005,.028),.002)
