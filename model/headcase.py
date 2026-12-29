"""Housing for the non-adaptive SK front lamp.

The inboard tab uses the body drawing. The keyed seats, adjusting screw,
plug and webs are visual estimates from photos of the removed unit.
"""
from geometry import *
from coachwork import lamp_edge
from taillamps import connector, socket


def headcase(sg, bucket):
    n=BACK
    out=RIGHT*sg
    def p(x,w,z):
        return V((x,w*sg,z))

    # Shallow spring seats face the optical modules. The service cap and
    # harness sit on the other side of the moulded back, inside the bay.
    for center,r in [(p(239,584,891),26),(p(358,721,897),45)]:
        lathe('Polymer',center,-n,[(r+5,-21),(r+5,5),(r+3,9),(r,10),
              (r-3,9),(r-4,6),(r-4,2)],48,False)
        ring('Rubber',center-n*7,-n,r-4,1.5,44,6)
        disc('Satin',center-n*3,-n,r-5,4,44,1.3)
        disc('Gap',center-n*5,-n,r*.52,1.7,36)
        for j in range(3):
            a=tau*j/3+.35
            direction=out*cos(a)+UP*sin(a)
            pt=center+direction*(r+2)
            cylinder('Polymer',pt+n*6,pt-n*13,5.7,12,1.2)
            bolt(pt-n*13,-n,3.5,'Brushed')
        for d in [-3.8,3.8]:
            block('Brass',center-n*7+out*d,(3.4,2.25,6.8),.6,segs=2)

    def pad(mat,x,w,z,dx,dw,dz,bevel=3):
        block(mat,p(x,w,z),(dx,dw,dz),bevel,segs=2)

    # Stepped rear case around the projector driver, with a removable
    # bottom cap, heat ribs, moulded seams and a transverse adjuster.
    pad('Polymer',389,717,890,81,128,123,14)
    pad('Trim',419,713,884,63,109,107,11)
    pad('Polymer',426,713,885,10,117,115,5)
    pad('Trim',409,714,827,74,100,18,5)
    for w in range(677,752,11):
        pad('Polymer',408,w,819,65,2,9,1)
    for h in [845,854,863]:
        pad('Polymer',436,717,h,36,77,2.3,1)
    for w,z in [(668,840),(762,840),(666,929),(762,927)]:
        cylinder('Polymer',p(410,w,z),p(451,w,z),7,16,1)
        bolt(p(451,w,z),n,4,'Steel')
    cylinder('Trim',p(399,670,902),p(399,638,902),12,22,2)
    disc('Porcelain',p(399,636,902),out,10,5,18,1)
    for dx,dz in [(1.3,11),(11,1.3)]:
        pad('Trim',399,633.5,902,dx,1,dz,.3)

    # The smaller signal well has a twist socket and a short wiring loom.
    pad('Polymer',269,589,883,48,98,105,11)
    pad('Trim',284,587,883,42,80,84,8)
    socket(p(305,587,887),n,16)
    ring('Rubber',p(451,724,901),n,13,3,32,7)
    disc('Satin',p(451,724,901),n,11,7,28,2)
    plug=p(390,625,833)
    connector(plug,n,out)
    for d,mat in [(-3,'Coolant'),(3,'Rubber')]:
        pipe(mat,[p(314,587+d,887),p(331,587+d,878),p(344,595+d,849),
                  p(362,608+d,833),plug-n*3+out*d],2.1,8)
        pipe('Rubber' if d<0 else 'Coolant',[p(451,724+d,901),p(466,720+d,895),
              p(470,702+d,870),p(457,659+d,849),p(423,643+d,837),plug+out*d],1.85,8)
    pad('Trim',366,640,837,55,56,8)
    pad('Polymer',384,628,845,7,30,18)

    # Strengthening ribs on the curved return, inset from the edge seal.
    for w0,z0,w1,z1 in [(923,908,1008,971),(907,889,984,913),
                        (880,865,930,919),(776,959,925,957),(690,936,753,950)]:
        edge=[bucket(mix(w0,w1,t),mix(z0,z1,t)) for t in seq(16)]
        tip=[q+n*(5+6*sin(t*pi)) for q,t in zip(edge,seq(16))]
        grid('Polymer',[edge,tip],smooth=False)
        tube('Polymer',tip,1.36,6)

    # The inboard return lands on the surveyed tab. Carry the load into
    # the housing with a ribbed flange, following the sloping lower edge.
    mount=V(spec.handed(spec.LAMP_TAB,sg))
    root=bucket(584,847)
    # A return below the aperture ties the two modules to the inboard
    # tab. Roll the front edge in behind the painted bumper.
    def floor(w,v,d=0):
        sill=bucket(w,lamp_edge(w,False))
        sill.x-=31
        bottom=curve([(569,794),(640,790),(704,782),(803,781),(888,824)],w)
        return p(sill.x+v*23+d,abs(sill.y),mix(sill.z+7,bottom,v))
    points=seq(54,569,888)
    grid('Polymer',[[floor(w,v) for w in points] for v in seq(5)],outside=-n)
    grid('Trim',[[floor(w,1,d) for w in points] for d in [0,4,52,63]],outside=-UP)
    grid('Trim',[[floor(w,v,63) for w in points] for v in seq(5)],outside=n)
    for w in [569,611,664,688,740,785,841,888]:
        grid('Polymer',[[floor(w,v,k) for k in [-3,0,16,63]] for v in [0,.94,1]])
    for w in [610,732,824]:
        lip=floor(w,1,23)
        block('Trim',lip-UP*4,(39,29,12),3,segs=2)
        bolt(lip-UP*10,-UP,5,'Steel')
    def arm(t,h,b):
        return mix(root,mount,t)+UP*(h+8*sin(t*pi))+n*b
    for h,b,dh,db in [(-15,-3,31,5),(-15,-3,3,22),(-1,-3,3,22),(13,-3,3,22)]:
        grid('Polymer',[[arm(t,h+a,b+k) for a,k in [(0,0),(dh,0),(dh,db),(0,db)]]
                        for t in seq(9,.01,.97)],True,smooth=False)
    for t in [.21,.34,.47,.60,.73,.86]:
        block('Polymer',arm(t,0,6),(20,2,32),.65,segs=2)
    disc('Satin',mount,n,18,13,28,2)
    bolt(mount-n*6,-n,7.5)
    for w,z in [(596,934),(946,968),(860,816)]:
        q=bucket(w,z)+n*44
        block('Polymer',q,(113,40,16),6,segs=2)
        for side in [-1,1]:
            block('Trim',q+UP*7+out*side*16,(88,2.5,7),1,segs=2)
        bolt(q+n*42+UP*8,UP,6.5)
