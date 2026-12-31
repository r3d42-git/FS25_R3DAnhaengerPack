"""TK 15. +Z points towards the tractor. Body coordinates match the rigid tipper."""
from dataclasses import replace
import bed
from drawbar import AXLES
NAME = 'R3D TK 15'
LAMP_OFFSET = 1.94
EXTEND = 0
BODY = replace(bed.BODY, rear_swing=70)
