"""Fixed drawbar, central axles and rear carriers. Road space, Y up."""
from math import cos, sin, radians, tau

from chassis import _strip, _sweep

AXLES = (.32, -.88)
SPRING_HALF = .57
LEG_Z = 2.60
EYE = (0, .825, 3.98)
PORTS = {
    'airDoubleRed': (.152, 1.046, 3.246),
    'airDoubleYellow': (.076, 1.046, 3.246),
    'electric': (0, 1.046, 3.246),
    'hydraulicIn': (-.076, 1.046, 3.246),
    'hydraulicOut': (-.152, 1.046, 3.246),
}


def _frame(g, extension, hangers):
    # The ram swings between the rails. Its trunnions and the two bolsters
    # are part of bed.visual, with the feet of the bolsters at 1.0037 m.
    for s in (-1, 1):
        x = s*.414
        for y, h, width in ((.9927, .022, .125), (.878, .208, .028), (.763, .022, .125)):
            g.box('frame', (x, y, -.06), (width, h, 4.07+2*extension), .003)
        for z in (-2.-extension, *hangers, 1.88+extension):
            g.box('frame', (x, .878, z), (.118, .21, .023), .003)
        # Diagonal braces under the overhanging ball seats.
        for z in (-2.-extension, 1.88+extension):
            g.rod('frame', (s*.419, .813, z), (s*1.04, 1.043, z), .032, 8)
    for z in (-2.-extension, hangers[0], hangers[-1], 1.88+extension):
        g.box('frame', (0, .881, z), (.808, .183, .092), .01)


def _tongue(g):
    for s in (-1, 1):
        # Taper the rectangular draw tubes at the bolted nose forging.
        _sweep(g, 'frame', [
            [(s*x+dx, y+dy, z) for dx, dy in (
                (-w, -h+.009), (-w+.009, -h), (w-.009, -h), (w, -h+.009),
                (w, h-.009), (w-.009, h), (-w+.009, h), (-w, h-.009))]
            for z, x, y, w, h in ((1.94, .414, .874, .061, .115),
                                  (2.31, .341, .825, .058, .092),
                                  (3.53, .088, .825, .053, .078),
                                  (3.69, .054, .825, .052, .070))
        ])
        for z in (2.04, 2.20):
            x = .414-(z-1.94)*.197+.059
            for y in (.806, .909):
                g.rod('steel', (s*x, y, z), (s*(x+.015), y, z), .014, 6)
    g.box('frame', (0, .825, 3.681), (.23, .169, .066), .008)
    g.box('steel', (0, .825, 3.728), (.196, .151, .029), .006)
    for x in (-.073, .073):
        for y in (.779, .871):
            g.rod('steel', (x, y, 3.74), (x, y, 3.76), .015, 6)
    g.rod('steel', (0, .825, 3.74), (0, .825, 3.812), .054, 24)
    g.rod('steel', (0, .825, 3.80), (0, .825, 3.945), .031, 24)
    # A turned annulus, clear of the 38 mm coupling pin and flared jaws.
    profile = [(.025, -.020), (.029, -.024), (.055, -.024), (.063, -.016),
               (.063, .016), (.055, .024), (.029, .024), (.025, .020)]
    for i in range(40):
        a, b = tau*i/40, tau*(i+1)/40
        for j, p in enumerate(profile):
            q = profile[j-1]
            g.face('steel', [(r*cos(t), EYE[1]+h, EYE[2]+r*sin(t))
                             for (r, h), t in ((q, a), (p, a), (p, b), (q, b))])


def _services(g):
    for s in (-1, 1):
        g.box('frame', (s*.151, .955, 3.186), (.041, .137, .048), .006)
    g.box('frame', (0, 1.046, 3.186), (.397, .095, .042), .009)
    for name, (x, y, z) in PORTS.items():
        color = {'airDoubleRed': 'red', 'airDoubleYellow': 'amber',
                 'electric': 'black'}.get(name, 'steel')
        g.rod('steel', (x, y, 3.152), (x, y, 3.222), .028, 6)
        g.rod(color, (x, y, 3.221), (x, y, z), .022, 16)
        # Bundle the fixed tails down each arm, leaving the jack clear.
        s = 1 if x >= 0 else -1
        dx = abs(x)*.32
        path = [(x, y, 3.154), (x, 1.026, 3.063), (s*(.189+dx), .930, 2.92),
                (s*(.320+dx), .930, 2.31), (s*(.366+dx), .941, 2.05),
                (s*(.366+dx), .912, 1.90)]
        for a, b in zip(path, path[1:]):
            g.rod('rubber', a, b, .009, 10)


def _suspension(g, axles, hangers, extension):
    for z in axles:
        g.rod('frame', (-.692, .525, z), (.692, .525, z), .060, 16)
        for s in (-1, 1):
            x = s*.414
            g.rod('steel', (s*.50, .525, z), (s*.666, .525, z), .094, 20)
            g.rod('frame', (s*.527, .525, z), (s*.594, .525, z), .107, 24)
            # Graduated leaves sit above the axle on a clamped saddle.
            for layer in range(5):
                sections = []
                for i in range(-5, 6):
                    d = (SPRING_HALF-.065*layer)*i/5
                    y = .645+.048*(d/SPRING_HALF)**2-.011*layer
                    sections.append((z+d, y, y+.009))
                _strip(g, 'steel', x, .087, sections)
            g.box('frame', (x, .592, z), (.132, .031, .152), .005)
            g.box('frame', (x, .666, z), (.138, .026, .193), .005)
            g.box('frame', (x, .466, z), (.136, .021, .185), .005)
            for dx in (-.055, .055):
                for dz in (-.076, .076):
                    g.rod('steel', (x+dx, .466, z+dz), (x+dx, .692, z+dz), .009, 8)
                    g.rod('steel', (x+dx, .677, z+dz), (x+dx, .695, z+dz), .014, 6)
            # Diaphragm chamber, retaining band, slack adjuster and air feed.
            for mat, start, end, r in [('grey', .302, .438, .064), ('steel', .36, .372, .069),
                                       ('steel', .435, .495, .014)]:
                g.rod(mat, (s*start, .525, z+.155), (s*end, .525, z+.155), r, 16)
            g.rod('frame', (s*.489, .525, z+.155), (s*.507, .525, z), .019)
            g.rod('rubber', (s*.307, .525, z+.155), (s*.29, .644, z+.236), .009)
            g.rod('rubber', (s*.29, .644, z+.236), (s*.391, .803, z+.246), .009)
    for s in (-1, 1):
        x = s*.414
        for z, w in zip(hangers, (.068, *(.156 for _ in hangers[1:-1]), .068)):
            _strip(g, 'frame', x, .133, [(z-w-.055, .742, .786), (z-w, .666, .786),
                                         (z+w, .666, .786), (z+w+.055, .742, .786)])
            g.rod('steel', (x-.084, .699, z), (x+.084, .699, z), .028, 12)
        g.rod('rubber', (s*.391, .803, -1.24-extension), (s*.391, .803, 1.43+extension), .011)
    # Transverse air reservoir slung between the forward hangers.
    reservoir = 1.43+extension
    g.rod('frame', (-.332, .639, reservoir), (.332, .639, reservoir), .121, 24)
    for s in (-1, 1):
        g.rod('grey', (s*.202, .639, reservoir), (s*.234, .639, reservoir), .125, 24)
        g.box('frame', (s*.218, .763, reservoir), (.341, .042, .078), .006)
        g.rod('rubber', (s*.312, .639, 1.43), (s*.391, .803, 1.43), .011)


def _guards(g, axles, supports):
    # A single pressing per side, rolled around both ends. The central span
    # stays flat, with three shallow longitudinal beads as on the truck.
    clearance = .025
    front, rear = axles[0], axles[-1]
    path = [(rear, .45, -90)]
    path.extend((rear, .525, a) for a in range(-90, 1, 5))
    path.extend((front, .525, a) for a in range(0, 91, 5))
    path.append((front, .45, 90))
    for s in (-1, 1):
        for x, width, low, high in [(.925, .684, .620, .627), (.587, .021, .619, .631),
                                     (1.263, .021, .619, .631),
                                     *((u, .052, .626, .634) for u in (.724, .925, 1.126))]:
            rings = []
            for z, y, angle in path:
                a = radians(angle)
                rings.append([(s*x+dx, y+r*cos(a), z+r*sin(a)) for dx, r in
                              ((-width/2, low+clearance), (width/2, low+clearance),
                               (width/2, high+clearance), (-width/2, high+clearance))])
            _sweep(g, 'frame', rings)
        for axle, direction in ((front, 1), (rear, -1)):
            z, end = axle + direction*.701, axle + direction*.622
            g.rod('frame', (s*.420, .826, z), (s*.55, .673, z), .022)
            g.rod('frame', (s*.55, .673, z), (s*1.18, .673, z), .019)
            for u in (.63, 1.16):
                g.rod('frame', (s*u, .673, z), (s*u, .673, end), .023)
        for pos in supports:
            g.rod('frame', (s*.418, .857, pos), (s*.604, 1.123+clearance, pos), .021)
            g.rod('frame', (s*.59, 1.126+clearance, pos), (s*1.22, 1.126+clearance, pos), .020)


def _rear(g, plate_drop=0):
    # SK30 light castings and plate lights are mounted 1.94 m further forward.
    g.box('frame', (0, .627, -2.013), (1.057, .128, .125), .024)
    g.box('frame', (0, .682-plate_drop, -2.076), (.555, .174, .038), .012)
    g.box('frame', (0, .398, -1.984), (2.286, .118, .102), .014)
    for s in (-1, 1):
        g.box('frame', (s*.414, .604, -1.989), (.103, .408, .112), .009)
        g.rod('frame', (s*.414, .435, -1.961), (s*.414, .803, -1.594), .036, 8)
        g.box('rubber', (s*1.143, .398, -1.984), (.026, .119, .103), .008)
        g.box('frame', (s*.885, .805, -1.820), (.482, .201, .048), .023)
        g.box('frame', (s*.784, .762, -1.757), (.766, .065, .116), .009)
        g.rod('frame', (s*.44, .928, -1.704), (s*1.067, .817, -1.808), .023, 8)
        g.box('rubber', (s*.903, .458, -1.825), (.707, .520, .027), .012)
        g.box('steel', (s*.903, .700, -1.844), (.673, .033, .018), .005)
        for x in (.618, .756, 1.014, 1.152):
            g.rod('steel', (s*x, .700, -1.853), (s*x, .700, -1.862), .009, 6)


def _jack(g):
    z = LEG_Z
    g.box('frame', (0, .824, z), (.534, .145, .163), .008)
    g.box('frame', (0, .763, z), (.139, .498, .141), .009)
    g.box('frame', (0, .534, z), (.156, .048, .154), .006)
    g.rod('steel', (0, .95, z), (.193, .95, z), .017)
    g.rod('steel', (.191, .95, z), (.191, 1.071, z), .012)
    g.rod('rubber', (.186, 1.071, z), (.298, 1.071, z), .019)
    g.part('Feet')
    g.box('steel', (0, .304, z), (.102, .504, .102), .006)
    g.box('frame', (0, .060, z), (.132, .084, .129), .011)
    g.rod('steel', (-.074, .066, z), (.074, .066, z), .018)
    g.box('frame', (0, .014, z), (.20, .028, .22), .008)


def _front(g):
    g.part('Chassis')
    _tongue(g)
    _services(g)


def _back(g):
    from trailer_hitch import PLATE_DROP, build as rear_coupling
    g.part('Chassis')
    _rear(g, PLATE_DROP)
    rear_coupling(g)


def shifted(g, make_parts, dz):
    if dz == 0:
        make_parts(g)
        return
    from geometry import Geometry
    from mathutils import Vector
    assembly = Geometry()
    assembly.part('Chassis')
    make_parts(assembly)
    shift = Vector((0, 0, dz))
    for group, tris in assembly.parts.items():
        g.parts[group].extend((a+shift, b+shift, c+shift, n) for a,b,c,n in tris)


def build(g, axles=AXLES, extension=0):
    supports = tuple((a+b)/2 for a,b in zip(reversed(axles[1:]), reversed(axles[:-1])))
    hangers = (axles[-1]-SPRING_HALF, *supports, axles[0]+SPRING_HALF)
    g.part('Chassis')
    _frame(g, extension, hangers)
    shifted(g, _front, extension)
    _suspension(g, axles, hangers, extension)
    _guards(g, axles, supports)
    shifted(g, _back, -extension)
    shifted(g, _jack, extension)
