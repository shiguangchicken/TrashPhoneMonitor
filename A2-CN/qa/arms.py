"""Linear static sensitivity of the P11/P12 arm solids. Units N, mm, MPa."""
from pathlib import Path
import os,sys,csv,subprocess,tempfile,re
import gmsh as gm
import numpy as np
D=Path(__file__).resolve().parents[1]
output=Path(os.environ.get('FEM_OUT',D/'results'))
output.mkdir(exist_ok=True,parents=True)
def run(i,h,custom=None):
    part=custom or next((D/'release/CAD').glob(f'P{i}_*.step'))
    gm.initialize()
    gm.option.setNumber('General.Terminal',0)
    gm.option.setNumber('General.NumThreads',1)
    gm.model.occ.importShapes(str(part))
    gm.model.occ.synchronize()
    for key,v in [('MeshSizeMin',h/3),('MeshSizeMax',h),('MeshSizeFromCurvature',14),('SecondOrderLinear',1)]:
        gm.option.setNumber('Mesh.'+key,v)
    mesh=gm.model.mesh
    mesh.generate(3)
    mesh.setOrder(2)
    ids,xyz,_=mesh.getNodes()
    xyz=xyz.reshape(-1,3)
    types,tags,el=mesh.getElements(3)
    assert list(types)==[11]
    conn=el[0].reshape(-1,10)[:,[0,1,2,3,4,5,6,7,9,8]]
    gm.finalize()
    x,y,z=xyz.T
    foot=ids[(abs(z-76)<1e-5)&(abs(x)<=98.00001)&(abs(y)<=34.00001)]
    left=i==11
    # Distribute resultants over the central through-bore or inner bearing seat.
    ring=(abs(np.hypot(y,z-270)-(11.4 if left else 21))<1e-4)
    ring &= x<95.001
    pts=xyz[ring]-np.array([-93 if left else 93,0,270])
    assert len(pts)>15 and len(foot)>20
    A=np.zeros((6,3*len(pts)))
    for k,(a,b,c) in enumerate(pts):
        A[:,3*k:3*k+3]=np.vstack([np.eye(3),[[0,-c,b],[c,0,-a],[-b,a,0]]])
    case=[('weight', [0,0,-15,0,-350 if left else 0,0]),('lateral',[(-20 if left else 20),0,0,0,0,0])]
    if left:case.append(('motor_torque',[0,0,0,490,0,0]))
    lines=['*NODE']+['%d,%.8f,%.8f,%.8f'%(n,*p) for n,p in zip(ids,xyz)]
    lines+=['*ELEMENT,TYPE=C3D10,ELSET=ARM']+[str(n)+','+','.join(map(str,e)) for n,e in enumerate(conn,1)]
    lines+=['*NSET,NSET=FIX']+list(map(str,foot))+['*NSET,NSET=RING']+list(map(str,ids[ring]))
    lines+=['*MATERIAL,NAME=AL','*ELASTIC','68900.,0.33','*SOLID SECTION,ELSET=ARM,MATERIAL=AL','*BOUNDARY','FIX,1,3']
    for name,load in case:
        forces=A.T@np.linalg.solve(A@A.T,load)
        assert np.allclose(A@forces,load)
        lines+=['*STEP','*STATIC','*CLOAD,OP=NEW']
        lines+=['%d,%d,%.10e'%(n,j,v) for n,f in zip(ids[ring],forces.reshape(-1,3)) for j,v in enumerate(f,1)]
        lines+=['*NODE PRINT,NSET=RING','U','*NODE PRINT,NSET=FIX,TOTALS=ONLY','RF','*EL PRINT,ELSET=ARM','S','*END STEP']
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        (p/'arm.inp').write_text('\n'.join(lines)+'\n')
        cp=subprocess.run(['ccx','arm'],cwd=p,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if cp.returncode or '*ERROR' in cp.stdout or 'Job finished' not in cp.stdout:
            raise RuntimeError(cp.stdout[-1500:])
        dat=(p/'arm.dat').read_text()
        if os.environ.get('FEM_DEBUG'):(output/f'{i}-{h}.sample').write_text(dat[:300]+dat[dat.find('total force')-10:dat.find('total force')+450])
    rows=[]
    blocks=dat.split('displacements (')[1:]
    assert len(blocks)==len(case)
    for block,(name,load) in zip(blocks,case):
        u,r=block.split('total force (')
        r,s=r.split('stresses (')
        def parse(chunk):
            return np.array([list(map(float,l.split())) for l in chunk.splitlines() if re.match(r'^\s*[-+.0-9]',l)])
        by_id={int(a[0]):a[1:] for a in parse(u)}
        us=np.array([by_id[int(n)] for n in ids[ring]])
        rot=np.linalg.lstsq(A.T,us.ravel(),rcond=None)[0][3:]
        assert len(us)==len(pts)
        rf=parse(r)[0]
        assert np.allclose(rf,-np.array(load[:3]),atol=1e-3),rf
        st=parse(s)[:,2:8]
        assert len(st)==4*len(conn)
        xx,yy,zz,xy,xz,yz=st.T
        vm=np.sqrt(((xx-yy)**2+(yy-zz)**2+(zz-xx)**2)/2+3*(xy**2+xz**2+yz**2))
        row=[i,h,len(ids),len(conn),name,*us.mean(axis=0),np.linalg.norm(us,axis=1).max(),np.percentile(vm,99),vm.max(),*rf,*(1e3*rot)]
        rows.append(row);print(row,flush=True)
    return rows
if __name__=='__main__':
    with (output/'arms.csv').open('w') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow('part size_mm nodes elements case ringUx_mm ringUy_mm ringUz_mm maxRingU_mm p99VM_MPa maxVM_MPa Rx_N Ry_N Rz_N rx_mrad ry_mrad rz_mrad'.split())
        for size in (map(float,sys.argv[1:]) if sys.argv[1:] else [7,5,3.5]):
            for part in [11,12]:
                w.writerows(run(part,size));file.flush()
