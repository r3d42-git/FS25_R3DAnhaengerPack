"""Fixed rear pin hitch and line sockets on all drawbar trailers, in road coordinates."""
import rear_hitch

PIN = (0, .825, -2.36)
PLATE_DROP = .12
PORTS = {
    'airDoubleRed': (.359, .945, -2.154),
    'airDoubleYellow': (.198, .945, -2.154),
    'electric': (.278, .822, -2.154),
    'hydraulicIn': (-.208, .926, -2.154),
    'hydraulicOut': (-.336, .926, -2.154),
}


def build(g):
    from geometry import Geometry
    from mathutils import Vector
    g.part('Chassis')
    # Both cheeks pick up the rear crossmember. A central boss seats the
    # same cast jaws as on the truck, leaving the number plate below them.
    g.box('frame', (0,.861,-2.116), (.86,.242,.052), .009)
    for s in (-1,1):
        g.box('frame', (s*.367,.866,-2.058), (.10,.215,.126), .008)
        g.rod('frame', (s*.16,.812,-2.105), (s*.413,.844,-1.815), .038, 8)
        g.box('frame', (s*.28,.875,-2.146), (.286,.237,.008), .003)
        for x in (.164,.396):
            for y in (.774,.98):
                g.rod('steel',(s*x,y,-2.148),(s*x,y,-2.158),.008,6)
    for x,y,z in PORTS.values():
        g.rod('rubber',(x,y,z+.012),(x,y,z),.038,16)
    hardware = Geometry()
    rear_hitch.build_pin(hardware)
    shift = Vector(PIN)
    for (_, material), tris in hardware.parts.items():
        g.parts[g.current,material].extend((a+shift,b+shift,c+shift,n) for a,b,c,n in tris)
