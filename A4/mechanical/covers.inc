# Removable skins, with A3 interfaces unchanged.
def rounded(w,h,d,r):
    return cq.Workplane().box(w,h,d).edges('|Z').fillet(r).val()
def facehole(x,y,z,d):
    return tube(-6,6,d/2).rotate((0,0,0),(1,0,0),90).translate((x,y,z))
def pod(lid):
    if lid:
        s=rounded(206,110,3,13).translate((0,-187,14.5))
        for x in range(-42,39,8):s=cut(s,x,-174,3,22)
    else:
        s=rounded(206,110,51,13).translate((0,-187,-12.5)).cut(rounded(200,104,54,10).translate((0,-187,-8)))
        for x,d in [(-22,6.6),(10,7.4),(65,22.5)]:s=s.cut(facehole(x,-241,-11,d))
        s=s.cut(box(-69,-241,-11,13,10,7)).cut(box(0,-133,-17,24,8,10))
        for x in [-70,70]:
            s=s.fuse(box(x,-108,-2.5,32,54,5))
            for y in [-115,-94]:
                s=cut(s,x,y,4.5)
                s=s.cut(tube(-8,-3,4.5).translate((x,y,0)))
        for x,y in four(93,45):
            s=s.fuse(tube(-35,13,5).translate((x,y-187,0)))
    for x,y in four(93,45):
        if lid:s=cut(s,x,y-187,3.5)
        else:s=s.cut(tube(3,16,1.3).translate((x,y-187,0)))
    return s.clean()
def bonnet():
    s=rounded(152,88,67,10).translate((0,0,33.5)).cut(rounded(147,83,68,8).translate((0,0,30.6)))
    for x,y in four(62,31):s=cut(s,x,y,3.6)
    for x in range(-45,46,9):s=cut(s,x,0,3.4,30)
    for x in [-42,0,42]:s=s.cut(box(x,43,18,24,9,17))
    for x in range(-50,51,10):s=s.cut(box(x,-43,12,4,8,14))
    return s.clean()
def phonehood():
    s=rounded(58,76,43,6).translate((0,0,21.5)).cut(rounded(54,72,44,4).translate((0,0,19)))
    for x in range(-16,17,8):s=cut(s,x,0,3,20)
    for y in [-26,26]:s=s.cut(box(0,y,43.5,68,7,3))
    for y in [-37,37]:s=s.cut(box(0,y,10,22,8,15))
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
    return {'T05_console':pod(False),'T06_top':pod(True),'T07_dome':bonnet(),'T08_pack':phonehood(),'T09_side':beltguard()}
def integrate(add):
    def shell(n):return skins[n]
    skins=shells()
    add(0,'T05_console',shell('T05_console'));add(0,'T06_top',shell('T06_top'))
    add(1,'T07_dome',shell('T07_dome'),0,-74,T)
    add(2,'T08_pack',shell('T08_pack').rotate((0,0,0),(1,0,0),-90),0,4,Z)
    add(1,'T09_side',upright(shell('T09_side').mirror('XY'),-115))
    # Boxes are purchased-part limits. No footprint assumed for marketplace boards.
    add(0,'B_PD',box(-69,-222,-11,30,34,15))
    add(0,'port_C',rounded(11,5,5,2).rotate((0,0,0),(1,0,0),90),-69,-241.5,-11)
    add(0,'B_EF',box(-54,-166,-23,36,24,12))
    add(0,'B_K0',box(8,-162,-19,32,24,27))
    add(0,'B_F1',box(-16,-165,-22,14,32,21))
    for x,n,r,deep,w in [(-22,'S2',5,17,15),(10,'S3',5,5,14),(65,'S0',20,31,43)]:
        add(0,'B_'+n,box(x,-208,-11,w,62,w))
        add(0,'btn_'+n,tube(0,deep,r).rotate((0,0,0),(1,0,0),90),x,-242,-11)
    add(1,'B_board',box(0,-74,T+8.8,135,76,1.6))
    for j,(x,y) in enumerate(four(62,31)):add(1,'post_case'+str(j),tube(9.6,64.6,3),x,y-74,T)
    # Local centers x,y; maximum component body sizes; control board mounting grid.
    for n,x,y,w,h,d in layout:
        add(1,'B_'+n,box(x,y-74,T+10+d/2,w,h,d))
    add(2,'B_USB',box(0,15,Z+8,46,20,48))
    add(2,'B_K4',box(0,35,Z-5,26,16,27))
layout=[('U2',-28,-18,52,29,20),('U3',-30,17,45,23,20),('DRVH',14,20,18,24,23),('DRVV',39,20,18,24,23),
        ('K5',43,-19,23,19,19),('U4',14,-21,23,12,12),('BU2',43,-1,17,11,20),('C1',14,-3,16,16,30)]
