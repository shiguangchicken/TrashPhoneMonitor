# A5 removable covers for revised P01 and P03.
def rounded(w,h,d,r):
    return cq.Workplane().box(w,h,d).edges('|Z').fillet(r).val()
def facehole(x,y,z,d):
    return tube(-6,6,d/2).rotate((0,0,0),(1,0,0),90).translate((x,y,z))
def pod(lid):
    if lid:
        s=rounded(164,62,2.5,8).translate((0,-99,39.25))
        for x in range(-34,20,6):s=cut(s,x,-102,2.6,14)
    else:
        s=rounded(164,62,26,8).translate((0,-99,25)).cut(rounded(159,57,26,5.5).translate((0,-99,27.5)))
        for x,d in [(32,6.6),(58,7.4)]:s=s.cut(facehole(x,-129,26,d))
        s=cut(s.cut(box(-51,-129,26,13,10,7)),0,-80,12)
        for x,y in mount:
            s=s.fuse(tube(13,38,6).translate((x,y,0)))
            s=s.cut(tube(10,22,2.8).translate((x,y,0)),tube(27,40,1.3).translate((x,y,0)))
    if lid:
        for x,y in mount:s=cut(s,x,y,3.5)
    return s.clean()
def bonnet():
    def form(i,d,z):
        return rounded(260-2*i,61-2*i,d,8-i).translate((0,-94.5,z)).fuse(rounded(164-2*i,49-2*i,d,8-i).translate((0,-53.5,z)))
    s=form(0,42,21).cut(form(2.4,42,18.6))
    for x,y in front+back:s=cut(s,x,y,3.6)
    for ctr in [-31,32,88]:
        for x in range(ctr-15,ctr+16,6):s=cut(s,x,-94,3.2,25)
    for x in range(-30,31,6):s=cut(s,x,-50,3.2,14)
    for x in [-48,0,48]:s=s.cut(box(x,-30,21,18,9,14))
    for x in range(-99,100,9):s=s.cut(box(x,-124,8,3,8,10))
    return s.clean()
def beltguard():
    # local X along deck Y, local Y up, local Z from plate out
    s=rounded(118,245,34,13).translate((0,125.5,17)).cut(rounded(113,240,35,11).translate((0,125.5,14)))
    for x in [-50,50]:
        for y in [18,228]:
            s=s.fuse(tube(0,34,5.5).translate((x,y,0)))
            s=cut(s,x,y,5.6)
    for y in [94,104,114,124,134,144,154]:s=s.cut(box(0,y,33,45,3,7))
    return s.clean()
def shells():
    return {'T05_console':pod(False),'T06_top':pod(True),'T07_dome':bonnet(),'T09_side':beltguard()}
def integrate(add):
    skins=shells()
    for n in ('T05_console','T06_top'):add(0,n,skins[n])
    add(1,'T07_dome',skins['T07_dome'],0,0,T)
    add(1,'T09_side',upright(skins['T09_side'].mirror('XY'),-115))
    add(0,'B_PD',box(-51,-110,26,30,34,15))
    add(0,'port_C',rounded(11,5,5,2).rotate((0,0,0),(1,0,0),90),-51,-129.5,26)
    add(0,'B_EF',box(-17,-107,23,36,24,12))
    add(0,'B_F1',box(13,-107,26,14,30,20))
    for x,n,r,deep,w in [(32,'S2',5,17,15),(58,'S3',5,5,14)]:
        add(0,'B_'+n,box(x,-115,26,w,24,17))
        add(0,'btn_'+n,tube(0,deep,r).rotate((0,0,0),(1,0,0),90),x,-130,26)
    for n,w,h,y,holes in [('B_board',244,54,-94,front),('B_aux',140,31,-49.5,back)]:
        s=box(0,y,8.8,w,h,1.6)
        for x,v in holes:s=cut(s,x,v,3.6)
        add(1,n,s,z=T)
    for j,(x,y) in enumerate(front+back):add(1,'post_case'+str(j),tube(9.6,39.6,3,1.6),x,y,T)
    for n,x,y,w,h,d in layout:add(1,'B_'+n,box(x,y,T+10+d/2,w,h,d))
    pts=[(47,4,0),(44,19,0),(0,19,-22),(0,19,-88),(0,1.9,-95)]
    def run(a,b):
        vec=cq.Vector(*b)-cq.Vector(*a)
        return cq.Solid.makeCylinder(2,vec.Length,a,vec.normalized())
    wire=run(*pts[:2])
    for a,b in zip(pts[1:-1],pts[2:]):wire=wire.fuse(run(a,b),cq.Solid.makeSphere(2,a,angleDegrees1=-90))
    add(2,'W1_tail',wire,z=Z)
layout=[('U2',-90,-94,29,52,20),('U3',-30,-106,45,23,20),('DRVH',-18,-50,18,24,23),('DRVV',18,-50,18,24,23),
        ('K5',10,-106,23,19,19),('K4',10,-82,23,19,19),('U4',40,-105,23,12,12),('BU2',40,-81,17,11,20),
        ('C1',-32,-82,32,16,16),('USB',88,-94,46,48,20),('F2',-44,-50,14,28,21),('C2',42,-50,12,12,20)]
