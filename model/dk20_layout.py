"""DK 20. Both end assemblies move out by 700 mm, keeping the drawbar length."""
from dataclasses import replace
from dk_layout import BODY as SHORT_BODY
from turntable import EXTENSION as EXTEND, LONG_AXLES as AXLES, LONG_HINGE as HINGE, LONG_PIVOT as PIVOT
NAME = 'R3D DK 20'
# Set the cylinder back to retain overlap between all five stages at 42°.
BODY = replace(SHORT_BODY, half=2.80, ram=(0, 1.03, -.65),
               ribs=(-.452, -1.40, -2.348, .452, 1.40, 2.348))
