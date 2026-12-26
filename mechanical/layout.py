"""TPM A1, mm. Packaging model including the two isolated power interfaces.
X is the tilt axis, Z is vertical; camera looks along -Y. No production tolerances."""
from pathlib import Path
import math, csv
import cadquery as cq

OUT=Path(__file__).resolve().parents[1]/'output'
OUT.mkdir(exist_ok=True)
phones={'S20FE':(159.8,74.5,8.4,190),'Mi10':(162.6,74.8,8.96,208),'max':(172,85,13,260)}
Z=176
ARM=53
TOP=62
colors=dict(shell='e7e5dd', ceramic='f8f5ed',rim='b99a71',gold='d5b789',shadow='30373a',
            rubber='252d30',steel='768489',pcb='357b6b',track='f6af38',power='ec7a2c',
            wire='495055',phone='364e5a',frame='566b74',glass='101e29',optic='284264',
            lamp='fdefbf',led='22c999',black='10161b')
def box(x,y,z,w,d,h,r=0,axis=None):
    b=cq.Workplane().box(w,d,h)
    if r:b=(b.edges('|'+axis) if axis else b.edges()).fillet(r)
    return b.translate((x,y,z))
def disc(r,z,h,bore=0,x=0,y=0):
    b=cq.Workplane().circle(r)
    if bore:b=b.circle(bore)
    return b.extrude(h).translate((x,y,z))
def shaft(x,r,length,bore=0,y=0,z=Z):
    return disc(r,0,length,bore).rotate((0,0,0),(0,1,0),90).translate((x,y,z))
def along_y(x,y,z,r,length):
    return disc(r,0,length).rotate((0,0,0),(1,0,0),-90).translate((x,y,z))

def build(device):
    L,W,T,m=phones[device]
    parts=[]
    def add(g,n,wp,col):
        s=wp.val()
        assert s.isValid() and len(s.Solids())==1,n
        parts.append((g,n,s,colors[col]))
    def fixed(*p):add(0,*p)
    def pan(*p):add(1,*p)
    def tilt(*p):add(2,*p)
    # Rear inlet and external lead remain stationary. Last 65 mm shown.
    fixed('foot',disc(73,0,3,63).edges('<Z').fillet(1),'rubber')
    fixed('plinth',disc(79,3,5).edges('<Z').fillet(2),'shadow')
    fixed('trim',disc(80,8,1.5),'rim')
    lower=disc(83,9.5,22.5).edges('<Z').fillet(5).edges('>Z').fillet(2)
    lower=lower.cut(disc(78,13,21)).cut(box(0,81,19,16,12,8,3,'Y'))
    fixed('base',lower,'shell')
    fixed('inlet',box(0,80,19,15,6,7,3,'Y').cut(box(0,80,19,10,8,4,1.9,'Y')),'shadow')
    fixed('plug_in',box(0,94,19,13,22,6.4,2.8,'Y'),'wire')
    fixed('lead_in',along_y(0,105,19,2.3,43),'wire')
    fixed('PD_sink',box(0,54.5,18,30,43,8,2,'Z'),'pcb')
    fixed('feed_H',box(0,16.5,19,5,33,3,1,'Y'),'power')
    fixed('pad_H',disc(20,20.5,4.5),'shadow')
    fixed('support_H',disc(20,13,7.5,8).cut(box(0,14,19,6,28,4)),'steel')
    # Plane H. Two continuous concentric rails. Two pickups on opposite sides per pole.
    for name,rad in [('plus',10),('return',16)]:
        fixed('ring_H_'+name,disc(rad+1.8,25,1,rad-1.8),'track')
        for sign in [-1,1]:
            pan('brush_H_'+name+str(sign),disc(1.25,26,4,0,0,sign*rad),'gold')
    pan('pickup_H',disc(20,30,4),'pcb')
    pan('post_H',disc(6,34,6),'power')
    fixed('sun_hub',disc(26,13,10,22).cut(box(0,24,19,7,10,5)),'steel')
    fixed('sun_pitch80',disc(32,23,8,22),'rim')
    fixed('race_support',disc(68,13,12,56).cut(box(0,60,18,34,30,10)),'steel')
    fixed('bearing',disc(68,25,9,56),'shadow')
    fixed('reveal',disc(78,30,2,72),'shadow')
    pan('waist',disc(77,32,3,73),'shadow')
    pan('deck',disc(72,34,4,7).cut(disc(4,33,6,0,38.4)),'steel')
    pan('pinion_pitch16',disc(6.4,24,7,2.5,38.4),'gold')
    pan('drive_H',disc(2.5,24,14,0,38.4),'steel')
    pan('motor_H',box(38.4,0,47.5,28,28,19,2,'Z'),'shadow')
    pan('controller',box(-29,0,46,34,54,16,3,'Z'),'pcb')
    pan('bus',box(0,0,44,24,12,8,1,'Z'),'pcb')
    pan('feed_V1',box(0,16,44,5,20,3),'power')
    pan('feed_V2',box(32,28,44,69,4,3),'power')
    pan('feed_V3',box(64,14,44,5,24,3),'power')
    pan('feed_V4',box(64,0,101.75,5,4,118.5),'power')
    # Sculpted yoke; the tapered sides grow from the crown. Outer caps conceal drives.
    upper=disc(81,35,27).edges('>Z').fillet(12).edges('<Z').fillet(2)
    upper=upper.cut(disc(75,34,23))
    profile=(cq.Workplane('YZ').moveTo(-32,47)
      .threePointArc((-23,85),(-20,130)).lineTo(-20,Z)
      .threePointArc((0,Z+20),(20,Z)).lineTo(20,130)
      .threePointArc((23,85),(32,47)).close().extrude(24))
    arm=profile.translate((53,0,0)).edges('not |X').fillet(5)
    # Build the negative half away from the revolved surface seam, then mirror.
    half=upper.union(arm.mirror('YZ')).cut(disc(75,34,23)).intersect(box(-50,0,115,100,200,220))
    for side in [-1,1]:
        upper=half if side<0 else half.mirror('YZ')
        if side>0:
            upper=upper.cut(box(64,0,108,8,8,106)).cut(shaft(49,16,25))
        else:
            upper=upper.cut(shaft(-74,16,25)).cut(box(-65,0,143,21,31,82,1,'Z'))
        upper=upper.cut(box(0,-80,45,18,7,4,1.9,'Y'))
        assert upper.val().isInside((side*65,-18,110)), 'missing arm'
        pan('yoke'+str(side),upper,'ceramic')
    pan('status',box(0,-79,45,17,4,3,1.4,'Y'),'shadow')
    pan('light',box(0,-81.25,45,11,.5,1.5,.7,'Y'),'led')
    for sign,n in [(-1,'left'),(1,'right')]:
        def cap(start,r,d,bore=0):return shaft(start if sign>0 else -start-d,r,d,bore)
        pan(n+'_bezel',cap(77,14.5,.8).edges().fillet(.3),'shadow')
        pan(n+'_trim',cap(77.8,13.4,1.4,11.6).edges().fillet(.25),'gold')
        pan(n+'_cap',cap(77.8,11.6,1.6).edges().fillet(.6),'shell')
        pan(n+'_button',cap(79.4,3.5,.6).edges().fillet(.22),'rim')
    # Left packaged worm stepper; right annular collector with independent journal.
    pan('motor_V',box(-65,0,143,20,30,80,2),'shadow')
    tilt('drive_V',shaft(-55,5,9),'steel')
    tilt('flange_V',shaft(-52,12,6,5).edges().fillet(.7),'rim')
    pan('feed_V5',box(63.25,0,Z-14,6.5,4,2),'power')
    pan('pad_V',shaft(57,15,3,5),'pcb')
    pan('bearing_V',shaft(60,12.9,9,5),'steel')
    tilt('journal_V',shaft(50,4.8,19,3),'steel')
    tilt('pickup_V',shaft(50,15,3.5,5),'shadow')
    for n,r in [('plus',7.5),('return',12.4)]:
        tilt('ring_V_'+n,shaft(53.5,r+1.45,1,r-1.45),'track')
        for s in [-1,1]:
            pan('brush_V_'+n+str(s),shaft(54.5,1,2.5,0,s*r),'gold')
    tilt('boss_V',shaft(46,10,3,3),'rim')
    tilt('feed_hub',shaft(49,9,1),'pcb')
    tilt('feed_out',shaft(15,2,34),'power')
    # Common stationary-with-phone spine, power regulation on the phone side of both joints.
    carrier=box(0,0,Z,92,10,30,3).cut(shaft(14,2.6,34))
    carrier=carrier.cut(box(0,0,Z-7,30,9,20))
    tilt('bridge',carrier,'shadow')
    tilt('source_5V',box(0,0,Z-7,30,8,20,1),'pcb')
    tilt('screen_pad',box(0,-5.5,Z,61,1,24,3,'Y'),'rubber')
    yc=-6-T/2
    zbot=Z-L/2
    tilt('phone_'+device,box(0,yc,Z,W,T,L,9,'Y').edges('not |Y').fillet(1.6),'frame')
    tilt('back_glass',box(0,-6-T-.15,Z,W-3.2,.3,L-3.2,7.5,'Y'),'phone')
    front=-6-T-.3
    cx=W/2-12
    tilt('island',box(cx,front-1,Z+L/2-24,15,2,34,7,'Y'),'black')
    for j in range(3):
        z=Z+L/2-13.5-j*10.5
        tilt('lens_rim'+str(j),along_y(cx,front-2.8,z,4.65,.8),'steel')
        tilt('lens'+str(j),along_y(cx,front-3.1,z,4.15,.3),'glass')
        tilt('optic'+str(j),along_y(cx,front-3.2,z,2.45,.1),'optic')
        tilt('glint'+str(j),along_y(cx+1,front-3.3,z+.8,.56,.1),'steel')
    tilt('flash',along_y(cx,front-.7,Z+L/2-47,2.2,.7),'lamp')
    for s,side in [(-1,'l'),(1,'r')]:
        tilt(side+'_slider',box(s*(W/2-2),-1,Z-28,13,8,26,2,'Y'),'shadow')
        tilt(side+'_pad',box(s*(W/2+1),yc,Z-31,2,T,21,1.5,'X'),'rubber')
        tilt(side+'_grip',box(s*(W/2+3.5),yc,Z-31,3,T+2,24,1.4),'ceramic')
        tilt(side+'_lip',box(s*(W/2+.5),-8-T,Z-31,9,2,24,.95),'ceramic')
    # Mechanical capture in both directions. End stops straddle the phone connector.
    tilt('top_stay',box(0,0,Z+L/4+7.5,14,7,L/2-15,3,'Z'),'shadow')
    tilt('upper_hook',box(0,(-T-6.5)/2,Z+L/2+2,16,T+12.5,4,1.8,'Y'),'ceramic')
    tilt('upper_lip',box(0,-10.5-T,Z+L/2+0.5,16,2,7,.95),'ceramic')
    for s,side in [(-1,'l'),(1,'r')]:
        tilt(side+'_foot',box(s*14.25,0,zbot+4,15.5,6,14,1.5,'Y'),'shadow')
        tilt(side+'_stop',box(s*16,-6-T/2,zbot-2,11,T+6,4,1.5,'Y'),'ceramic')
        tilt(side+'_hook',box(s*16,-10-T,zbot,11,2,8,.95),'ceramic')
    # Short harness captive behind display, ending in a right-angle USB-C plug.
    tilt('short_lead',box(0,0,(Z-17+zbot-5)/2,5,3,Z-17-zbot+5,1,'Z'),'power')
    sh=box(0,0,(Z-17+zbot-4)/2,13,7,Z-17-zbot+4,3,'Z')
    sh=sh.cut(box(0,0,(Z-17+zbot-4)/2,6,4,Z-17-zbot+6))
    tilt('loom_cover',sh,'shadow')
    tilt('elbow',box(0,(yc+.5)/2,zbot-8.5,14,7.5-yc,7,2),'shadow')
    tilt('phone_USB',box(0,yc,zbot-2.5,11,5,5,2,'Z'),'rim')
    return parts

def verify(device,parts):
    bounds=[a.BoundingBox() for _,_,a,_ in parts]
    errors=[]
    for i,(_,n,a,_) in enumerate(parts):
        for j,(_,other,b,_) in enumerate(parts[:i]):
            aa,bb=bounds[i],bounds[j]
            if any(getattr(aa,k+'max')-getattr(bb,k+'min')<1e-5 or getattr(bb,k+'max')-getattr(aa,k+'min')<1e-5 for k in 'xyz'):continue
            vol=a.intersect(b).Volume()
            if vol>1e-4: errors.append((n,other,round(vol,3)))
    assert not errors,errors
    sweep=[b for (g,n,_,_),b in zip(parts,bounds) if g==2 and n not in ('drive_V','journal_V','pickup_V') and not n.startswith('ring_V')]
    radius=max(math.hypot(y,z-Z) for b in sweep for y in (b.ymin,b.ymax) for z in (b.zmin,b.zmax))
    grip=ARM-phones[device][1]/2-5
    gap=Z-TOP-radius
    assert min(grip,gap)>4
    reach=max(math.hypot(max(abs(b.xmin),abs(b.xmax)),math.hypot(max(abs(b.ymin),abs(b.ymax)),max(abs(b.zmin-Z),abs(b.zmax-Z)))) for b in sweep)
    return [device,round(radius,2),round(gap,2),round(grip,2),round(reach,2),len(parts)]

if __name__=='__main__':
    rows=[]
    for device in phones:
        parts=build(device)
        rows.append(verify(device,parts))
        a=cq.Assembly(name='TPM_A1_'+device)
        for g,n,s,c in parts:
            a.add(s,name=['base_','pan_','tilt_'][g]+n,color=cq.Color(*[x/255 for x in bytes.fromhex(c)]))
        path=OUT/('A1_'+device+'.step')
        a.export(str(path))
        solids=cq.importers.importStep(str(path)).solids().vals()
        assert len(solids)==len(parts) and all(s.isValid() for s in solids)
        print(rows[-1],flush=True)
    with (OUT/'clearance.csv').open('w') as f:
        csv.writer(f).writerows([['phone','tilt_radius_upper_mm','gap_lower_mm','jaw_side_mm','pan_radius_cradle_upper_mm','solids'],*rows])
