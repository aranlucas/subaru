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
front_run = Loft(nose,[
    (267, (104,107,115,120,124,135,156,193,245,328,421,510)),
    (335, (84,88,95,97,98,103,121,157,222,309,407,510)),
    (447, (65,68,73,75,77,85,107,157,234,322,412,510)),
    (530, (40,44,50,54,56,66,105,160,228,309,406,510)),
    (595, (17,20,25,29,34,45,81,131,202,290,391,510)),
    (673, (28,31,37,41,47,57,87,128,181,269,383,510)),
    (772, (60,65,75,82,91,108,147,184,234,310,401,510)),
    (862, (75,79,88,94,104,137,207,278,339,389,446,510)),
    (935, (81,84,94,100,113,170,258,329,380,421,459,510)),
    (1016,(103,107,116,127,149,203,293,370,407,431,458,510)),
    (1075,(146,149,153,161,185,244,333,399,426,442,470,510)),
],0)
front_span = Loft(nose,[
    (271, (0,231,391,461,514,594,685,770,829,854,860,850)),
    (355, (0,232,394,463,521,602,702,786,844,871,876,865)),
    (503, (0,233,397,467,525,612,713,796,859,887,888,881)),
    (615, (0,233,398,468,528,615,715,801,864,893,893,887)),
    (740, (0,233,399,471,530,615,713,798,862,891,892,886)),
    (832, (0,233,398,472,530,615,711,791,854,887,890,883)),
    (914, (0,232,396,469,526,607,693,770,836,873,881,880)),
    (1013,(0,231,390,461,519,593,663,724,771,808,838,857)),
    (1075,(0,230,382,448,502,571,635,693,738,775,799,810)),
],1,0)

# Horizontal sections of the rear corner. The gate pocket is pressed
# into the middle afterwards, leaving an uninterrupted outer shoulder.
tail = (0,300,530,650,720,795,860,906,952,1003,1055,1100)
rear_run = Loft(tail,[
    (275, (112,116,125,135,147,170,204,234,273,319,360,395)),
    (351, (42,46,56,69,87,119,160,201,249,302,350,395)),
    (449, (21,26,37,50,69,102,145,185,234,293,348,395)),
    (523, (14.25,19.4,29.9,43,61,91,134,176,226,288,346,395)),
    (571, (17,22,32,43,58,82,116,155,207,275,340,395)),
    (616, (20,25,35,46,57,77,106,142,194,263,334,395)),
    (644, (23,28,38,48,59,78,104,138,189,257,330,395)),
    (707, (22,28,39,49,60,80,108,141,191,258,331,395)),
    (809, (19,25,37,49,61,82,113,148,196,262,332,395)),
    (935, (20,26,40,53,67,91,122,158,205,267,334,395)),
    (1015,(18,24,40,54,68,92,125,162,210,272,336,395)),
    (1040,(10,17,34,45,58,81,118,156,206,269,335,395)),
    (1080,(22,29,45,56,68,92,128,165,213,273,336,395)),
    (1150,(47,54,70,81,92,111,143,179,225,280,338,395)),
    (1217,(98,103,114,122,131,151,175,202,241,289,343,395)),
],0)
rear_span = Loft(tail,[
    (298, (0,294,507,616,673,730,775,799,819,834,842,848)),
    (370, (0,295,512,619,680,741,788,817,839,852,858,862)),
    (456, (0,297,517,627,693,751,803,838,866,881,882,872)),
    (539, (0,298,521,635,701,763,818,853,880,892,893,892)),
    (629, (0,298,521,634,699,764,821,857,881,892,893,892)),
    (740, (0,298,520,631,695,760,816,854,879,890,891,891)),
    (875, (0,298,516,624,688,749,803,840,864,878,881,880)),
    (994, (0,296,512,619,681,744,794,829,851,863,866,865)),
    (1148,(0,295,508,613,673,738,792,822,843,851,850,844)),
    (1220,(0,293,504,605,662,722,774,801,821,828,825,817)),
],1,0)

