"""DK 15 and DK 20 running gear in road coordinates, Y up, Z towards the tow vehicle."""
from math import cos, radians, sin, tau

import drawbar
import trailer_hitch
from chassis import _strip, _sweep

AXLES = (1.29, -1.10)
PIVOT = (0, 1.04, AXLES[0])
HINGE = (0, .78, 1.92)

BED_DROP = .18
RAIL_TOP = 1.22
EXTENSION = .70
LONG_AXLES = (1.99, -.495, -1.745)
LONG_PIVOT = (0, PIVOT[1], LONG_AXLES[0])
LONG_HINGE = (0, HINGE[1], HINGE[2]+EXTENSION)
SPRING_HALF = .46


def _frame(g, long):
    # Deep rear webs carry the spring hangers. The shallow front section
    # clears the moving wings. The seat arms now enter the web from the side.
    extra = EXTENSION if long else 0
    rear, front = -2.-extra, 1.88+extra
    if long:
        stations = [(-2.093-extra, .79), (.14, .79), (.39, 1.015),
                    (.54, 1.16), (1.985+extra, 1.16)]
        # Keep the ram cradle at z=-.65 clear between the transverse beams.
        _, front_axle, rear_axle = LONG_AXLES
        mid = (front_axle+rear_axle)/2
        front_tie = front_axle+SPRING_HALF+.03
        deep = (rear, -2.37, rear_axle, mid, -.77, front_tie)
        ties = (rear, rear_axle, mid, front_tie)
        neck = .39
    else:
        stations = [(-2.093, .79), (-.46, .79), (-.18, 1.015),
                    (.035, 1.16), (1.985, 1.16)]
        deep = (rear, -1.67, -1.10, -.53)
        ties = (rear, -1.10, -.53)
        neck = -.21
    ribs = [(z, .808) for z in deep] + [(neck, 1.035)]
    ribs.extend((z+extra, 1.178) for z in (.84, 1.74, 1.88))
    for s in (-1, 1):
        x = s*.414
        _strip(g, 'frame', x, .132, [(z, y, y+.018) for z, y in stations])
        # The bed beam passes below the rail top behind the rear pivot.
        # Taper the web and flange together, ending before the buffer foot.
        end = rear-.093
        shoulder = rear+.026
        _strip(g, 'frame', x, .027, [(end,.808,1.14), (shoulder,.808,RAIL_TOP-.020),
                                     *((z,y+.018,RAIL_TOP-.020) for z,y in stations[1:])])
        _strip(g, 'frame', x, .132, [(end,1.14,1.16), (shoulder,RAIL_TOP-.020,RAIL_TOP),
                                      (1.985+extra,RAIL_TOP-.020,RAIL_TOP)])
        for z, low in ribs:
            top = 1.18 if z == rear else RAIL_TOP-.020
            g.box('frame', (x, (low+top)/2, z), (.123, top-low, .021), .003)
        _seats(g, s, rear, front)
    for z in ties:
        g.box('frame', (0, 1.016 if z==rear else 1.034, z), (.815, .280 if z==rear else .315, .093), .008)
    for z in (.84, 1.29, 1.74):
        g.box('frame', (0, (1.16+RAIL_TOP)/2, z+extra), (.817, RAIL_TOP-1.16, .114), .005)


def _seats(g, s, rear, front):
    # Recess the trunnion seats into the rails. At the front a tapered,
    # wide crossmember bridges the swept arc of the two rotating fenders.
    seat = 1.366 - BED_DROP
    rings = []
    for x, top in ((.415, RAIL_TOP), (.58, RAIL_TOP), (1.09, seat-.014), (1.216, seat-.014)):
        rings.append([(s*x, y, front+s*dz) for y,dz in
                      ((1.159,-.075),(top,-.075),(top,.075),(1.159,.075))])
    _sweep(g, 'frame', rings)
    g.rod('frame',(s*1.17,1.159,front),(s*1.17,seat-.009,front),.064,20)
    g.box('frame', (s*.808, 1.306-BED_DROP, rear), (.802,.093,.106), .01)
    g.rod('frame', (s*1.17,1.327-BED_DROP,rear), (s*1.17,seat-.009,rear), .064,20)
    g.rod('frame', (s*.414,.882,rear), (s*1.096,1.298-BED_DROP,rear), .037,8)
    # Both feet sit directly on the rail flange. At the rear the buffer
    # must stay 140 mm ahead of the tipping axis as the bed rotates.
    for z in (rear+.14, front):
        pad = 1.442-BED_DROP
        g.box('frame', (s*.414,RAIL_TOP+.006,z), (.132,.012,.174), .002)
        g.box('frame', (s*.431,(RAIL_TOP+.012+pad)/2,z), (.135,pad-RAIL_TOP-.012,.108), .005)
        g.box('rubber', (s*.447,pad+.008,z), (.135,.016,.106), .003)
        for dz in (-.069,.069):
            g.rod('steel',(s*.414,RAIL_TOP+.012,z+dz),(s*.414,RAIL_TOP+.023,z+dz),.011,6)


def _race(g, upper):
    # Opposed flanges with an exposed steel race and a 2 mm running gap.
    _, y, z = PIVOT
    side = 1 if upper else -1
    for material, inner, outer, a, b in [
            ('steel', .402, .495, .001, .026),
            ('frame', .417, .484, .026, .091),
            ('frame', .381, .538, .091, .120)]:
        low, high = sorted((y+side*a, y+side*b))
        profile = [(inner, low), (outer-.004, low), (outer, low+.004),
                   (outer, high-.004), (outer-.004, high), (inner, high)]
        for i in range(64):
            start, end = tau*i/64, tau*(i+1)/64
            for j, p in enumerate(profile):
                g.face(material, [(r*cos(t), h, z+r*sin(t)) for (r, h), t in
                                  ((profile[j-1], start), (p, start), (p, end), (profile[j-1], end))])
    for i in range(20):
        x, u = .511*cos(tau*i/20), z+.511*sin(tau*i/20)
        g.rod('steel', (x, y+side*.091, u), (x, y+side*.077, u), .014, 6)


def _axle(g, z, rail, equalizer=None):
    g.rod('frame', (-.712, .525, z), (.712, .525, z), .062, 16)
    for s in (-1, 1):
        x = s*.414
        # The spindle runs through the open centre of the single rim.
        g.rod('steel', (s*.50, .525, z), (s*.98, .525, z), .101, 20)
        g.rod('frame', (s*.593, .525, z), (s*.705, .525, z), .148, 24)
        # Five tapered leaf lengths, clamped to the axle between the eyes.
        for layer in range(5):
            sections = []
            for i in range(-5, 6):
                d = (SPRING_HALF-.053*layer)*i/5
                y = .647+.055*(d/SPRING_HALF)**2-.011*layer
                sections.append((z+d, y, y+.009))
            _strip(g, 'steel', x, .088, sections)
        for u in (z-SPRING_HALF, z+SPRING_HALF):
            if equalizer is not None and abs(u-equalizer) < .3:
                continue  # Inner spring eyes share the rocking beam.
            _strip(g, 'frame', x, .132, [(u-.095, rail-.02, rail+.01),
                                         (u-.043, .671, rail+.01),
                                         (u+.043, .671, rail+.01),
                                         (u+.095, rail-.02, rail+.01)])
            g.rod('steel', (x-.081, .705, u), (x+.081, .705, u), .026, 12)
        for y, h in ((.467, .024), (.595, .023), (.667, .026)):
            g.box('frame', (x, y, z), (.136, h, .19), .004)
        for dx in (-.055, .055):
            for dz in (-.078, .078):
                g.rod('steel', (x+dx, .466, z+dz), (x+dx, .696, z+dz), .009, 8)
                g.rod('steel', (x+dx, .680, z+dz), (x+dx, .699, z+dz), .014, 6)
        g.rod('grey', (s*.308, .525, z+.157), (s*.465, .525, z+.157), .069, 16)
        g.rod('steel', (s*.39, .525, z+.157), (s*.404, .525, z+.157), .074, 16)
        g.rod('frame', (s*.458, .525, z+.157), (s*.523, .525, z), .021)
        g.rod('rubber', (s*.316, .525, z+.157), (x, rail+.02, z+.275), .01)


def _equalizer(g, z, eye):
    # Twin rocker plates straddle both inner leaf springs. The central
    # bearing hangs from the reinforced web beneath the transverse tie.
    for s in (-1, 1):
        x = s*.414
        _strip(g, 'frame', x, .092, [(z-.13, .78, .81), (z-.052, .65, .81),
                                     (z+.052, .65, .81), (z+.13, .78, .81)])
        for dx in (-.058, .058):
            _strip(g, 'frame', x+dx, .021, [
                (z+u, .705-h, .705+h) for u, h in
                ((-eye-.04, .026), (-eye, .044), (0, .068), (eye, .044), (eye+.04, .026))])
        for u, radius in ((z-eye, .026), (z, .039), (z+eye, .026)):
            g.rod('steel', (x-.081, .705, u), (x+.081, .705, u), radius, 16)
            for d in (-1, 1):
                g.rod('grey', (x+d*.081, .705, u), (x+d*.093, .705, u), radius*.69, 6)


def _guards(g, z, rail, tandem_front=None):
    # Roll the two ends of the pressing around the outer half of each tyre.
    # The return lips and raised beads run across the entire tandem span.
    front = z if tandem_front is None else tandem_front
    clearance = 0 if tandem_front is None else .045
    path = [(z, a) for a in range(-80, 1, 5)]
    path.extend((front, a) for a in range(5 if front == z else 0, 81, 5))
    for s in (-1, 1):
        for x, width, low, high in [(.98, .516, .607, .615),
                                     (.726, .014, .603, .620), (1.234, .014, .603, .620),
                                     (.876, .044, .614, .622), (1.084, .044, .614, .622)]:
            rings = []
            for centre, angle in path:
                a = radians(angle)
                rings.append([(s*x+dx, .525+r*cos(a), centre+r*sin(a)) for dx, r in
                              ((-width/2, low+clearance), (width/2, low+clearance),
                               (width/2, high+clearance), (-width/2, high+clearance))])
            _sweep(g, 'frame', rings)
        if tandem_front is not None:
            mid = (z+front)/2
            g.rod('frame', (s*.414, .947, mid), (s*.646, 1.111+clearance, mid), .023)
            g.rod('frame', (s*.634, 1.111+clearance, mid), (s*1.197, 1.111+clearance, mid), .022)
        for centre, d in ((z, -1), (front, 1)):
            span = .542 if tandem_front is None else .59
            u = centre+d*span
            g.rod('frame', (s*.43, rail+.045, centre+d*.39), (s*.638, .85, u), .022)
            g.rod('frame', (s*.638, .85, u), (s*1.175, .85, u), .022)


def _bogie(g):
    for s in (-1, 1):
        x = s*.414
        g.box('frame', (x, .854, 1.237), (.132, .132, 1.144), .012)
        # Fork cheeks leave clearance on either side of the draw tube.
        for dx in (-.086, .086):
            _strip(g, 'frame', x+dx, .028, [(1.702, .79, .902),
                                            (1.864, .718, .869), (1.964, .718, .833)])
        # Model only the exposed ends of the pins outside the hinge bushes.
        for d in (-1, 1):
            g.rod('steel', (x+d*.066, *HINGE[1:]), (x+d*.118, *HINGE[1:]), .032, 16)
    for z in (.85, 1.73):
        g.box('frame', (0, .854, z), (.816, .132, .128), .012)
    g.rod('frame', (-.324, .63, .885), (.324, .63, .885), .109, 24)
    for s in (-1, 1):
        g.rod('grey', (s*.19, .63, .885), (s*.22, .63, .885), .114, 24)
        g.box('frame', (s*.205, .758, .885), (.036, .081, .068), .006)


def _rear(g):
    g.part('Chassis')
    drawbar._rear(g, trailer_hitch.PLATE_DROP)
    trailer_hitch.build(g)


def _front(g):
    g.part('Chassis')
    _race(g, True)
    g.part('Turntable')
    _race(g, False)
    _bogie(g)
    _axle(g, AXLES[0], .788)
    _guards(g, AXLES[0], .788)

    g.part('Tongue')
    drawbar._tongue(g)
    drawbar._services(g)
    for s in (-1, 1):
        x = s*.414
        g.rod('frame', (x-.065, *HINGE[1:]), (x+.065, *HINGE[1:]), .059, 24)
        g.box('frame', (x, .87, 1.935), (.121, .160, .069), .01)
    g.box('frame', (0, .852, 2.306), (.681, .103, .093), .009)


def build(g, long=False):
    g.part('Chassis')
    _frame(g, long)
    if long:
        _, front, rear = LONG_AXLES
        mid = (front+rear)/2
        for z in (front, rear):
            _axle(g, z, .79, mid)
        _equalizer(g, mid, (front-rear)/2-SPRING_HALF)
        _guards(g, rear, .79, front)
        drawbar.shifted(g, _rear, -EXTENSION)
        drawbar.shifted(g, _front, EXTENSION)
    else:
        _axle(g, AXLES[1], .79)
        _guards(g, AXLES[1], .79)
        _rear(g)
        _front(g)
