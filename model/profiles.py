"""Fair curves for the SK outer panels. Design coordinates are millimetres."""
from bisect import bisect_right
from functools import lru_cache
from math import hypot

from dimensions import FRONT, REAR


class Cubic:
    """Interpolate measured stations with continuous slope and curvature.

    Each end may have a prescribed slope to match the next panel. Otherwise
    the section straightens naturally at the end. Solve the tridiagonal
    system once, outside the mesh sampling loop.
    """
    def __init__(self, keys, left=None, right=None):
        self.x, y = zip(*keys)
        n = len(y)
        h = [b-a for a,b in zip(self.x,self.x[1:])]
        slopes = [(b-a)/step for a,b,step in zip(y,y[1:],h)]
        main = [1.] + [2*(a+b) for a,b in zip(h,h[1:])] + [1.]
        rhs = [0.] + [6*(b-a) for a,b in zip(slopes,slopes[1:])] + [0.]
        lower,upper = list(h),list(h)
        if left is None:
            upper[0] = 0.
        else:
            main[0],rhs[0] = 2*h[0],6*(slopes[0]-left)
        if right is None:
            lower[-1] = 0.
        else:
            main[-1],rhs[-1] = 2*h[-1],6*(right-slopes[-1])
        for j in range(1,n):
            t = lower[j-1]/main[j-1]
            main[j] -= t*upper[j-1]
            rhs[j] -= t*rhs[j-1]
        rhs[-1] /= main[-1]
        for j in range(n-2,-1,-1):
            rhs[j] = (rhs[j]-upper[j]*rhs[j+1])/main[j]
        self.coeffs = [(y[i], slopes[i]-h[i]*(2*rhs[i]+rhs[i+1])/6,
                        rhs[i]/2, (rhs[i+1]-rhs[i])/(6*h[i])) for i in range(n-1)]

    def __call__(self, x, derivative=False):
        x = max(self.x[0],min(x,self.x[-1]))
        j = min(len(self.coeffs)-1,bisect_right(self.x,x)-1)
        t = x-self.x[j]
        a,b,c,d = self.coeffs[j]
        return (3*d*t+2*c)*t+b if derivative else ((d*t+c)*t+b)*t+a


class Opening:
    """A single curved boundary shared by the steel cut, trim and liner.

    Index by distance along the wheel opening. Offset the return in the
    normal direction so the lip stays a consistent width through the crown.
    """
    def __init__(self, trace):
        s = [0]
        for a,b in zip(trace,trace[1:]):
            s.append(s[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.length = s[-1]
        self.x = Cubic([(t,p[0]) for t,p in zip(s,trace)])
        self.z = Cubic([(t,p[1]) for t,p in zip(s,trace)])
        self.edges = self.at(0,31)[0], self.at(self.length,31)[0]

    def at(self, s, depth=0):
        x,z = self.x(s),self.z(s)
        if not depth:
            return x,z
        u,v = self.x(s,True),self.z(s,True)
        step = depth/hypot(u,v)
        return x+v*step,z-u*step

    @lru_cache(maxsize=4096)
    def station(self,x,depth):
        low, high = 0, self.length
        for _ in range(24):
            mid = (low+high)/2
            if self.at(mid,depth)[0]<x:
                low = mid
            else:
                high = mid
        return (low+high)/2

    def cut(self,x):
        return self.at(self.station(x,31),31)[1]


# Outer edge of the black moulding. The two arches have different heights,
# fore-aft rake and shoulder radii, even with identical wheel fitment.
openings = {
    FRONT: Opening([(480,319),(494,409),(511,503),(535,587),(574,673),
                    (634,742),(709,794),(797,825),(888,844),(985,852),
                    (1077,850),(1166,837),(1251,806),(1327,752),(1384,679),
                    (1424,587),(1448,495),(1463,402),(1473,279)]),
    REAR: Opening([(3157,288),(3162,395),(3168,464),(3183,543),(3208,622),
                   (3248,699),(3301,760),(3367,807),(3442,841),(3522,863),
                   (3610,875),(3692,876),(3775,867),(3854,849),(3929,815),
                   (3996,764),(4051,692),(4087,615),(4112,538),(4129,458),
                   (4140,374)]),
}

class Loft:
    """C2 cubic surface through horizontal stations of a bumper cover."""
    def __init__(self, stations, sections, start=None, end=None):
        self.z = tuple(z for z,row in sections)
        self.rows = [Cubic(list(zip(stations,row,strict=True)),start,end)
                     for z,row in sections]

    @lru_cache(maxsize=8192)
    def column(self,w):
        return Cubic([(z,row(w)) for z,row in zip(self.z,self.rows)])

    def __call__(self,w,z):
        return self.column(w)(z)


# Developed station, not distance across the car. A turn around the
# front corner starts at the grille wing and ends tangent to the fender.
nose = (0,235,405,482,545,632,732,820,900,975,1040,1100)
# Sample the lower valance separately from the headlight ledge. The
# splitter runs forward under the side inlets before rolling inwards.
front_run = Loft(nose,[
    (267, (205,207,213,219,229,243,265,292,334,390,449,510)),
    (303, (121,129,143,155,172,191,221,245,290,357,430,510)),
    (328, (82,90,104,119,134,156,181,206,261,333,417,510)),
    (361, (54,59,72,86,94,113,134,177,245,322,412,510)),
    (402, (38,42,51,60,67,81,110,176,251,328,418,510)),
    (468, (27,29,35,39,45,58,104,175,251,328,418,510)),
    (532, (20,21,23,25,29,48,103,171,245,320,413,510)),
    (585, (17,18,20,21,25,52,101,164,233,312,405,510)),
    (647, (22,23,24,26,34,74,112,150,212,295,392,510)),
    (692, (34,34,35,38,50,88,116,151,207,291,390,510)),
    (734, (47,46,48,53,66,108,147,189,248,315,402,510)),
    (784, (59,57,55,60,80,125,169,217,268,327,406,510)),
    (829, (72,70,66,73,96,140,179,226,285,361,432,510)),
    (895, (86,84,79,89,111,155,193,247,316,381,443,510)),
    (946, (101,99,96,105,127,172,210,264,332,394,446,510)),
    (1016,(136,134,131,141,161,204,249,311,363,412,455,510)),
    (1075,(192,191,189,199,218,261,309,367,414,449,475,510)),
],0)
front_span = Loft(nose,[
    (271, (0,231,394,463,515,592,687,766,830,860,862,853)),
    (336, (0,232,396,466,523,602,701,789,846,874,879,865)),
    (432, (0,233,397,467,529,611,701,786,851,886,891,881)),
    (528, (0,233,398,469,532,615,710,792,856,896,898,883)),
    (615, (0,233,397,469,533,616,712,795,860,897,899,887)),
    (701, (0,233,399,471,530,615,711,795,864,890,892,886)),
    (772, (0,233,399,471,530,615,711,791,857,885,891,885)),
    (829, (0,233,399,472,530,614,713,795,850,881,889,883)),
    (896, (0,232,397,470,528,614,707,782,841,872,880,881)),
    (950, (0,232,395,467,524,609,698,767,821,859,872,875)),
    (1013,(0,231,390,462,520,600,686,752,802,829,849,857)),
    (1075,(0,230,382,448,503,576,645,707,763,801,812,810)),
],1,0)

# Horizontal sections of the rear corner. The gate pocket is pressed
# into the middle afterwards, leaving an uninterrupted outer shoulder.
tail = (0,300,530,650,720,795,860,906,952,1003,1055,1100)
rear_run = Loft(tail,[
    (275, (171,174,178,184,193,205,229,252,282,322,362,395)),
    (351, (73,76,87,101,115,145,183,218,259,306,352,395)),
    (449, (27,33,48,62,80,108,146,183,231,291,347,395)),
    (523, (14.25,19.4,29.9,43,61,91,134,176,226,288,346,395)),
    (571, (17,22,32,43,58,82,116,155,207,275,340,395)),
    (616, (20,25,35,46,57,77,106,142,194,263,334,395)),
    (644, (23,28,38,48,59,78,104,138,189,257,330,395)),
    (707, (25,29,39,50,62,81,108,143,194,259,332,395)),
    # The painted recess rolls into the lamp shelf. Keep the inboard
    # lens shallow in profile, then rake the pillar above the outer unit.
    (809, (19,25,41,55,66,84,112,148,196,262,332,395)),
    (935, (20,26,46,61,73,91,113,147,197,265,334,395)),
    (989, (19,25,45,60,73,90,111,148,201,267,334,395)),
    (1015,(18,25,52,68,80,95,112,151,204,268,334,395)),
    (1040,(10,20,56,74,85,96,114,155,206,269,335,395)),
    (1080,(22,33,65,82,92,108,128,164,213,273,336,395)),
    (1150,(47,60,86,104,117,131,146,173,220,277,337,395)),
    (1195,(85,102,137,155,165,178,192,216,249,299,347,395)),
    (1217,(98,119,152,171,184,199,214,235,265,307,351,395)),
],0)
rear_span = Loft(tail,[
    (298, (0,294,507,616,673,730,775,799,819,834,842,848)),
    (370, (0,295,512,619,680,741,788,817,839,852,858,862)),
    (456, (0,297,517,627,693,751,803,838,866,881,882,872)),
    (539, (0,298,521,635,701,763,818,853,883,896,897,892)),
    (629, (0,298,521,634,699,764,821,857,883,895,895,892)),
    (740, (0,298,520,631,695,760,816,854,879,890,891,891)),
    (875, (0,298,516,624,687,746,793,829,855,868,873,872)),
    (994, (0,296,512,619,679,741,786,816,831,840,846,850)),
    (1148,(0,295,508,613,673,739,789,811,821,828,833,837)),
    (1220,(0,293,504,606,666,725,771,796,810,818,822,817)),
],1,0)
