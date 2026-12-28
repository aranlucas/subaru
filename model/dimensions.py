"""Body layout in millimetres. See docs/model-review.md for sources.

All points use the same frame. X increases from the front bumper toward
the tailgate, Y is positive on the passenger side and Z is above ground.
The mounting spans and diagonals are dimensioned in the SK body repair
manual. Its diagrams do not specify a unique XYZ position for every point.
"""
from math import sqrt, sin, cos, acos, radians

LENGTH = 4625
WIDTH = 1815
HEIGHT = 1715
RAIL_HEIGHT = 1730
WHEELBASE = 2670
FRONT = 965
REAR = FRONT + WHEELBASE
AXLE = 351
TRACK = (1565, 1570)
CLEARANCE = 220

# Nominal fit at adjacent painted edges. Entries are full gap widths.
HOOD_FENDER = 3.5
HOOD_LAMP = 4.5
HOOD_BUMPER = 6.5
FENDER_DOOR = 3.9
DOOR_PAIR = 4.0
PILLAR_COVERS = 5.5
HATCH_SIDE = 6.0
HATCH_SILL = 7.0

# Right-hand body references BS-31–34, 41. Symmetry about Y=0.
def projected(diagonal, span):
    return sqrt(diagonal**2 - span**2)


FRONT_LOWER = (306, 517, 453)
FRONT_UPPER = (306, 525, 453 + projected(1054, 525 + 517))
LAMP_TAB = (306, 366.5, 453 + projected(940, 517 + 366.5))
HOOD_BRACKET = (1222, 751.5, 1060)
STAY_EYE = (4429, 585, 1094)
STAY_BRACKET = (4156, 565.5, 1448)
# Solve the stay, lamp and gauge-hole triangle in the longitudinal plane.
# Orientation comes from the rake of the opening in the reference views.
a = projected(1342, 565.5 + 705.5)
b = projected(1553, 565.5 + 795)
c = projected(1536, 705.5 + 795)
slope = radians(32)
gauge_slope = slope - acos((a*a + b*b - c*c)/(2*a*b))
TAIL_TAB = (STAY_BRACKET[0] + a*sin(slope), 705.5, STAY_BRACKET[2] - a*cos(slope))
GAUGE = (STAY_BRACKET[0] + b*sin(gauge_slope), 795, STAY_BRACKET[2] - b*cos(gauge_slope))
REAR_BEAM = (4315, 444.5, GAUGE[2] -
             sqrt(1277**2 - (795 + 444.5)**2 - (GAUGE[0] - 4315)**2))


def handed(point, sign):
    x, y, z = point
    return (x, y*sign, z)
