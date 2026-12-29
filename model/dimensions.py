"""Body layout in millimetres. See docs/model-review.md for sources.

All points use the same frame. X increases from the front bumper toward
the tailgate, Y is positive on the passenger side and Z is above ground.
The mounting spans and diagonals are dimensioned in the SK body repair
manual. Its diagrams do not specify a unique XYZ position for every point.
"""
from math import sqrt, sin, cos, acos, radians, dist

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
# Suspension and subframe assembly diagram, BS-45–46. X and Z of the
# body datum are reconstructed from the front axle and sill. All offsets
# below are relative to that datum, including the two heights at the rear.
SILL_DATUM = 277
CROSS_REAR_X = FRONT - 80
CROSS = {
    74: (CROSS_REAR_X-144, 438, SILL_DATUM+220),
    75: (CROSS_REAR_X, 425.5, SILL_DATUM+220),
    79: (CROSS_REAR_X+718, 274, SILL_DATUM+6),
    90: (CROSS_REAR_X+2424, 548, SILL_DATUM+118),
    91: (CROSS_REAR_X+2424+573, 441.5, SILL_DATUM+231),
}
# Top mounts 10, 11, 66 and 57, 56. Use the same points for the pressed
# towers, dampers and studs. The short fore-aft pitch is estimated.
TOWER_F = (CROSS_REAR_X+45, 581.5, SILL_DATUM+632)
pitch = 96.5
TOWER_OUT = (TOWER_F[0]+pitch, 642.5, TOWER_F[2])
TOWER_IN = (TOWER_F[0]+pitch, 520.5, TOWER_F[2])
TOWER_R = (CROSS[90][0]+372, 543.5, SILL_DATUM+393)
# Trilaterate gauge 15 and the EyeSight plate 67, 68 from suspension
# mounting holes (BS-34 and BS-43). Positive roots select the roof side.
def above_mount(r, s, y):
    u = projected(r, TOWER_F[1]-y)
    v = projected(s, TOWER_OUT[1]-y)
    dx = (u*u - v*v + pitch*pitch)/(2*pitch)
    return (TOWER_F[0]+dx, y, TOWER_F[2]+projected(u,dx))


COWL_GAUGE = above_mount(608, 648, 0)
HOOD_BRACKET = (COWL_GAUGE[0]+projected(projected(770,751.5),1060-COWL_GAUGE[2]), 751.5, 1060)
CAMERA_FRONT = above_mount(1296,1249,TOWER_F[1]-(1249**2-1201**2)/244)
camera_z = CAMERA_FRONT[2]+6
CAMERA_BACK = (TOWER_R[0]-projected(projected(2012,TOWER_R[1]),camera_z-TOWER_R[2]),0,camera_z)
TOWER_AFT = (CAMERA_BACK[0]+projected(projected(2129,544),camera_z-TOWER_R[2]),544,TOWER_R[2])
TOWER_BOLTS = ((TOWER_F,TOWER_OUT,TOWER_IN), (TOWER_R,TOWER_AFT))


def tower(front, sign):
    bolts = TOWER_BOLTS[0 if front else 1]
    return handed(tuple(sum(axis)/len(axis) for axis in zip(*bolts)),sign)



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
def validate():
    # Check the assembly distances in the repair diagrams independently of
    # how the coordinates above were obtained, before generating geometry.
    span = {FRONT_UPPER:1050, FRONT_LOWER:1034, LAMP_TAB:733, HOOD_BRACKET:1503,
            TOWER_F:1163, TOWER_OUT:1285, TOWER_R:1087, TOWER_AFT:1088,
            STAY_BRACKET:1131, TAIL_TAB:1411, GAUGE:1590, REAR_BEAM:889}
    for point,length in span.items():
        assert abs(dist(point,handed(point,-1))-length)<.001, point
    diagonal = [(FRONT_UPPER,FRONT_LOWER,1054), (LAMP_TAB,FRONT_LOWER,940),
                (STAY_BRACKET,TAIL_TAB,1342), (STAY_BRACKET,GAUGE,1553),
                (TAIL_TAB,GAUGE,1536), (GAUGE,REAR_BEAM,1277)]
    for p,q,length in diagonal:
        assert abs(dist(p,handed(q,-1))-length)<.001, (p,q)
    direct = [(CAMERA_FRONT,TOWER_F,1296), (CAMERA_FRONT,TOWER_OUT,1249),
              (CAMERA_FRONT,TOWER_IN,1201), (CAMERA_BACK,TOWER_R,2012),
              (CAMERA_BACK,TOWER_AFT,2129), (COWL_GAUGE,TOWER_F,608),
              (COWL_GAUGE,TOWER_OUT,648), (COWL_GAUGE,HOOD_BRACKET,770)]
    for p,q,length in direct:
        assert abs(dist(p,q)-length)<.001, (p,q)
