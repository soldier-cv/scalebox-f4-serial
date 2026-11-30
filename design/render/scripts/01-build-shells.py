# -*- coding: utf-8 -*-
"""FINAL 5-hole shell: NO sensor port (sensor deferred to customer confirmation).
H1 serial M12-8 (+X Y100 Z22) / H2 Type-C 6P (+X Y64 Z22, moved 2026-11-20 from -X Y75) / H3-H4 panel-mount LEDs (-X Y52,Y98 Z22, Ø8, raised 2026-11-20 from Z12/Ø5) / H5 vent (+Y).
Coordinates UNIFIED with the render script (panel sockets, terminals, wire fan-out)."""
import os, cadquery as cq
from cadquery import Vector
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN,TopAbs_ON

SRC=r"D:\dev\agent-repos\hardware\F4-serial\F3-2座产品图.stp"
OUT=r"D:\dev\agent-repos\hardware\F4-serial\design\render"
os.makedirs(OUT,exist_ok=True)
solids=cq.importers.importStep(SRC).solids().vals()
box0,lid0=solids[0],solids[1]
b=box0.BoundingBox(); OX,OY,OZ=b.xmin,b.ymin,b.zmin
loc=lambda s:s.translate(Vector(-OX,-OY,-OZ))
box,lid=loc(box0),loc(lid0)
cyl_x=lambda x0,y,z,d,L=14:cq.Solid.makeCylinder(d/2,L,Vector(x0,y,z),Vector(1,0,0))
cyl_y=lambda y0,x,z,d,L=14:cq.Solid.makeCylinder(d/2,L,Vector(x,y0,z),Vector(0,1,0))

# unified coordinates (match render script exactly)
SERIAL=("H1_serial",100.0,22.0,12.2)   # +X wall, Y100
TYPEC =("H2_typec", 64.0,22.0,16.2)    # +X wall, Y64 (was -X Y75)
LED1  =("H3_led1",  52.0,22.0,8.0)     # -X wall, Y52, Z22, 5mm panel-mount holder
LED2  =("H4_led2",  98.0,22.0,8.0)     # -X wall, Y98, Z22, 5mm panel-mount holder
VENT  =("H5_vent",  45.5,25.0,12.2)    # +Y end face

def build():
    cut=box
    _,sy,sz,sd=SERIAL; cut=cut.cut(cyl_x(86.0,sy,sz,sd))
    _,ty,tz,td=TYPEC;  cut=cut.cut(cyl_x(86.0,ty,tz,td))
    for _,ly,lz,ld in (LED1,LED2): cut=cut.cut(cyl_x(-6.0,ly,lz,ld))
    _,vx,vz,vd=VENT;   cut=cut.cut(cyl_y(127.0,vx,vz,vd))
    return cut

def verify(cut):
    clf=BRepClass3d_SolidClassifier(cut.wrapped)
    def ins(x,y,z):
        clf.Perform(gp_Pnt(x,y,z),1e-6); return clf.State() in (TopAbs_IN,TopAbs_ON)
    rows=[];ok=True
    for nm,y,z,d,wall,axis in [
        (SERIAL[0],SERIAL[1],SERIAL[2],SERIAL[3],89.5,'x'),
        (TYPEC[0], TYPEC[1], TYPEC[2], TYPEC[3], 89.5,'x'),
        (LED1[0],  LED1[1],  LED1[2],  LED1[3],  2.0,'x'),
        (LED2[0],  LED2[1],  LED2[2],  LED2[3],  2.0,'x'),
    ]:
        if axis=='x':
            c=not ins(wall,y,z); s=ins(wall,y+d/2+4,z)
        rows.append((nm,d,c,s)); ok&=c and s
    _,vx,vz,vd=VENT
    c=not ins(vx,131.0,vz); s=ins(vx+vd/2+4,131.0,vz)
    rows.append((VENT[0],vd,c,s)); ok&=c and s
    print("=== FINAL 5-hole shell verify ===")
    for r in rows: print(f"  {r[0]:14s} d={r[1]:5.1f} empty={r[2]} solidBeside={r[3]}")
    print(f"  ALL PASS = {ok}")
    return ok

cut=build(); verify(cut)
cq.exporters.export(cq.Workplane().add(cut),os.path.join(OUT,"shell_A.stl"),tolerance=0.02,angularTolerance=0.15)
cq.exporters.export(cq.Workplane().add(lid),os.path.join(OUT,"lid.stl"),tolerance=0.02,angularTolerance=0.15)
print("exported shell_A.stl + lid.stl (5 holes, no sensor)")
