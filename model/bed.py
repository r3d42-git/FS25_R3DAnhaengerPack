"""Three-way tipper body and low carrier. Dimensions in metres, Y up, Z forward."""
from layout import DROP

import bed_parts
import box_body
from mechanics import Body

# Keep the original hardware, with two straps per half leaf and the same
# 452 mm setback at both ends. Leave the ram socket clear of the deck beams.
BODY = Body(half=2.10, ram=(0, .79+DROP, -.21), stages=5,
            ribs=(-.452, -1.648, .452, 1.648))


def _carrier(g, rear_stop, front_seat, *, join_stops=False):
    """Two low bolsters and four short stops.

    No longitudinal subframe. The moving deck carries its own beams. Each
    bolster stands on both FH frame flanges and supports two ball seats.
    """
    g.part('Chassis')
    rail_top = 1.0037 + DROP
    holder_y, holder_height = 1.397, .090
    # Embed the foot slightly in the holder on models with extended supports.
    foot_top = holder_y - holder_height/2 + .002 if join_stops else 1.26
    for z in (rear_stop, front_seat):
        # Leave the centre of the rear member free for the PTO carriage.
        if z > 0:
            g.box('frame', (0, 1.306, z), (.816, .093, .106), .006)
        for s in (-1, 1):
            g.box('frame', (s*.414, (rail_top+foot_top)/2, z), (.096, foot_top-rail_top, .18), .003)
            g.box('frame', (s*.447, holder_y, z), (.148, holder_height, .108), .008)
            g.box('rubber', (s*.447, 1.450, z), (.135, .016, .106), .003)
            for x in (.369, .411):
                g.rod('steel', (s*x, 1.25, z+.073), (s*x, 1.27, z+.073), .012, 6)


def _ram_mount(g, ram):
    g.part('Chassis')
    for s in (-1, 1):
        # The trunnion blocks tie into the inside of the original rails.
        x, y, z = ram
        g.box('frame', (s*.287, y+.046, z), (.079, .20, .215), .016)
        g.box('frame', (s*.319, y+.098, z), (.031, .185, .308), .006)
        # Bolt the clevis to the inner web above the longitudinal hoses.
        g.box('frame', (s*.367, y+.136, z), (.112, .091, .263), .006)
        g.rod('steel', (s*.229, y, z), (s*.257, y, z), .062, 24)
        for dz in (-.127, .127):
            for dy in (.009, .135):
                g.rod('steel',(s*.302,y+dy,z+dz),(s*.32,y+dy,z+dz),.013,6)


def visual(g, *, rear_stop=-2., body=BODY, integrated_seats=False, join_stops=False):
    front_seat = body.half - .22
    if not integrated_seats:
        _carrier(g, rear_stop, front_seat, join_stops=join_stops)
    _ram_mount(g, body.ram)
    beams = ((.30, .995, 1.57, 2.16, 2.746) if body.half > BODY.half
             else (.578, 1.053, 1.535, 2.046))
    box_body.build(g, body.half, body.ribs, beams=beams, trim=.045)
    box_body.build_extension(g, body.half, body.ribs)
    bed_parts.latches(g, body)
    bed_parts.hydraulics(g, body, front_seat=front_seat, integrated_seats=integrated_seats)
