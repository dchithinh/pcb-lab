# -*- coding: utf-8 -*-
"""Dimensioned drawing of the Pi3B + MSP3526 case, straight from the model.

Run inside FreeCAD, with Pi3_3_5inchSPI_box open:

    exec(open(r"D:\\learn\\pcb-lab\\PiLCDBox\\make_drawing.py").read())

It reads build_case.py and REF_Pi3B, so the drawing can never drift from the
geometry the way a hand-typed one does.  Output: case_dims.svg next to it.
"""

import os
import importlib.util
import FreeCAD as App

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() \
    else r"D:\learn\pcb-lab\PiLCDBox"
OUT = os.path.join(HERE, "case_dims.svg")

_spec = importlib.util.spec_from_file_location(
    "_bc_dwg", os.path.join(HERE, "build_case.py"))
bc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bc)

_pi = App.getDocument(bc.DOC_NAME).getObject("REF_Pi3B").Shape
_yin, _yout = bc.port_bay(_pi, "+Y")
_xin, _xout = bc.port_bay(_pi, "+X")

d = dict(
    OX0=bc.OX0, OX1=bc.OX1, OY0=bc.OY0, OY1=bc.OY1, OZ0=bc.OZ0, OZ1=bc.OZ1,
    IZ0=bc.IZ0, IZ1=bc.IZ1, SPLIT=bc.SPLIT, WALL=bc.WALL, RCORN=bc.RCORN,
    BEZEL_T=bc.BEZEL_T, LENS_X0=bc.LENS_X0, LENS_X1=bc.LENS_X1,
    LENS_Y0=bc.LENS_Y0, LENS_Y1=bc.LENS_Y1, OPEN_GAP=bc.OPEN_GAP,
    VA_X0=bc.VA_X0, VA_X1=bc.VA_X1, VA_Y0=bc.VA_Y0, VA_Y1=bc.VA_Y1,
    DISP_GLASS_Z=bc.DISP_GLASS_Z, DISP_HOLES=bc.DISP_HOLES,
    DISP_POST_PILOT=bc.DISP_POST_PILOT, DISP_FACE_MIN=bc.DISP_FACE_MIN,
    PCB_BOT=bc.PCB_BOT, PI_POST_OD=bc.PI_POST_OD,
    PI_POST_PILOT=bc.PI_POST_PILOT, SCREWS=bc.SCREWS,
    SCR_CLEAR=bc.SCR_CLEAR, SCR_CBORE_D=bc.SCR_CBORE_D,
    SCR_CBORE_H=bc.SCR_CBORE_H, INSERT_D=bc.INSERT_D, INSERT_H=bc.INSERT_H,
    BOSS_OD=bc.BOSS_OD, LIP_H=bc.LIP_H, LIP_T=bc.LIP_T,
    PORT_WALL=bc.PORT_WALL, yin=_yin, yout=_yout, xin=_xin, xout=_xout,
)
g = d.get

OX0,OX1,OY0,OY1 = g('OX0'),g('OX1'),g('OY0'),g('OY1')
OZ0,OZ1,IZ1,SPLIT = g('OZ0'),g('OZ1'),g('IZ1'),g('SPLIT')
L,W,H = OX1-OX0, OY1-OY0, OZ1-OZ0
wx0,wx1 = g('LENS_X0')-g('OPEN_GAP'), g('LENS_X1')+g('OPEN_GAP')
wy0,wy1 = g('LENS_Y0')-g('OPEN_GAP'), g('LENS_Y1')+g('OPEN_GAP')

S = 4.2
LEFT, RIGHT = 150.0, 430.0
PW = LEFT + L*S + RIGHT
FTOP = 172.0                       # front view top edge (px)
FBOT = FTOP + W*S
STOP = FBOT + 300.0                # side view top edge
SBOT = STOP + H*S
PH = SBOT + 120.0

def X(v): return LEFT + (v-OX0)*S
def Y(v): return FTOP + (OY1-v)*S
def Z(v): return STOP + (OZ1-v)*S

o=[]; A=o.append
A('<?xml version="1.0" encoding="UTF-8"?>')
A('<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f">'%(PW,PH,PW,PH))
A('<rect width="100%" height="100%" fill="#ffffff"/>')
A('<style>.o{fill:none;stroke:#1a1a1a;stroke-width:1.5}.m{fill:none;stroke:#1a1a1a;stroke-width:1}'
  '.h{fill:none;stroke:#9a9a9a;stroke-width:0.7;stroke-dasharray:7 4}'
  '.c{fill:none;stroke:#b03030;stroke-width:0.6;stroke-dasharray:16 3 2 3}'
  '.d{fill:none;stroke:#1a5fa5;stroke-width:0.9}.t{font:12.5px sans-serif;fill:#1a5fa5}'
  '.lb{font:12px sans-serif;fill:#333}.ti{font:bold 17px sans-serif;fill:#111}'
  '.sb{font:12.5px sans-serif;fill:#666}.ld{fill:none;stroke:#999;stroke-width:0.6}</style>')

def dimh(x0,x1,y,txt,up=True):
    a,b=X(x0),X(x1)
    A('<line class="d" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(a,y,b,y))
    for p in (a,b): A('<line class="d" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(p,y-4.5,p,y+4.5))
    A('<text class="t" x="%.1f" y="%.1f" text-anchor="middle">%s</text>'%((a+b)/2, y-7 if up else y+15, txt))

def dimv(p0,p1,x,txt,fn,left=True):
    a,b=fn(p0),fn(p1)
    A('<line class="d" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(x,a,x,b))
    for p in (a,b): A('<line class="d" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(x-4.5,p,x+4.5,p))
    tx = x-7 if left else x+16
    A('<text class="t" x="%.1f" y="%.1f" text-anchor="middle" transform="rotate(-90 %.1f %.1f)">%s</text>'%(tx,(a+b)/2,tx,(a+b)/2,txt))

def leader(x0,y0,x1,y1,txt):
    A('<line class="ld" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(x0,y0,x1,y1))
    A('<circle cx="%.1f" cy="%.1f" r="1.8" fill="#999"/>'%(x0,y0))
    A('<text class="lb" x="%.1f" y="%.1f">%s</text>'%(x1+5,y1+4,txt))

# ---------- FRONT ----------
A('<text class="ti" x="%.1f" y="40">Mat truoc</text>'%LEFT)
A('<text class="sb" x="%.1f" y="62">Pi 3B + MSP3526 3.5 inch. Don vi mm. So lay truc tiep tu CASE_Bezel va CASE_Tray.</text>'%LEFT)
A('<rect class="o" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/>'%(X(OX0),Y(OY1),L*S,W*S,g('RCORN')*S))
A('<rect class="m" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>'%(X(wx0),Y(wy1),(wx1-wx0)*S,(wy1-wy0)*S))
A('<rect class="h" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>'%(X(g('VA_X0')),Y(g('VA_Y1')),(g('VA_X1')-g('VA_X0'))*S,(g('VA_Y1')-g('VA_Y0'))*S))
for hx,hy in g('DISP_HOLES'):
    A('<circle class="m" cx="%.1f" cy="%.1f" r="%.1f"/>'%(X(hx),Y(hy),g('DISP_POST_PILOT')/2*S))
for sx,sy in g('SCREWS'):
    A('<circle class="m" cx="%.1f" cy="%.1f" r="%.1f"/>'%(X(sx),Y(sy),g('BOSS_OD')/2*S))
    A('<circle class="h" cx="%.1f" cy="%.1f" r="%.1f"/>'%(X(sx),Y(sy),g('INSERT_D')/2*S))
cy=Y((OY0+OY1)/2); cx=X((OX0+OX1)/2)
A('<line class="c" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(X(OX0)-16,cy,X(OX1)+16,cy))
A('<line class="c" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(cx,Y(OY1)-16,cx,Y(OY0)+16))

dimh(OX0,OX1,FTOP-74,'%.2f'%L)
dimh(wx0,wx1,FTOP-40,'%.2f  lo kinh'%(wx1-wx0))
dimh(OX0,wx0,FBOT+34,'%.2f'%(wx0-OX0),up=False)
dimh(wx1,OX1,FBOT+34,'%.2f'%(OX1-wx1),up=False)
dimh(g('SCREWS')[0][0],g('SCREWS')[1][0],FBOT+74,'%.2f  tam vit vo'%(g('SCREWS')[1][0]-g('SCREWS')[0][0]),up=False)
dimh(g('VA_X0'),g('VA_X1'),FBOT+114,'%.2f  vung hien thi'%(g('VA_X1')-g('VA_X0')),up=False)
dimv(OY0,OY1,LEFT-76,'%.2f'%W,Y)
dimv(wy0,wy1,LEFT-40,'%.2f'%(wy1-wy0),Y)
dimv(g('VA_Y0'),g('VA_Y1'),X(OX1)+40,'%.2f'%(g('VA_Y1')-g('VA_Y0')),Y,left=False)
dimv(g('SCREWS')[0][1],g('SCREWS')[2][1],X(OX1)+76,'%.2f'%(g('SCREWS')[2][1]-g('SCREWS')[0][1]),Y,left=False)

leader(X(OX0)+5,Y(OY1)+5,X(OX1)+104,FTOP+6,'R%.1f goc ngoai'%g('RCORN'))
leader(X(g('SCREWS')[2][0]),Y(g('SCREWS')[2][1]),X(OX1)+104,FTOP+30,'4x tru O%.2f, lo ecu O%.2f sau %.2f'%(g('BOSS_OD'),g('INSERT_D'),g('INSERT_H')))
leader(X(g('DISP_HOLES')[2][0]),Y(g('DISP_HOLES')[2][1]),X(OX1)+104,FTOP+54,'4x O%.2f bat man, sau %.2f'%(g('DISP_POST_PILOT'),OZ1-g('DISP_FACE_MIN')-IZ1))
leader(X(g('VA_X0'))+30,Y(g('VA_Y1')),X(OX1)+104,FTOP+78,'vung hien thi (net dut)')
_bl = g('VA_X0')-wx0; _br = wx1-g('VA_X1'); _bt = g('VA_Y0')-wy0
_off = ((OX1-g('VA_X1')) - (g('VA_X0')-OX0))
A('<text class="sb" x="%.1f" y="%.1f">Le den cua kinh: trai %.2f, phai %.2f, tren va duoi %.2f.  Anh sang lech %.2f so voi tam hop.</text>'%(LEFT,FBOT+150,_bl,_br,_bt,abs(_off)))

# ---------- SIDE ----------
A('<text class="ti" x="%.1f" y="%.1f">Mat cat ben</text>'%(LEFT,STOP-44))
A('<text class="sb" x="%.1f" y="%.1f">Chong cao do theo truc Z.</text>'%(LEFT,STOP-24))
A('<rect class="o" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/>'%(X(OX0),Z(OZ1),L*S,H*S,g('RCORN')*S))
A('<line class="m" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(X(OX0),Z(SPLIT),X(OX1),Z(SPLIT)))
levels=[(g('DISP_GLASS_Z'),'kinh cam ung, phang mat vo'),(IZ1,'mat trong bezel, ti len PCB man'),
        (SPLIT,'mat phan chia bezel va tray'),(g('PCB_BOT'),'day PCB Pi'),(g('IZ0'),'san trong')]
for i,(z,txt) in enumerate(levels):
    A('<line class="h" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'%(X(OX0),Z(z),X(OX1)+90,Z(z)))
    A('<text class="lb" x="%.1f" y="%.1f">Z %.2f   %s</text>'%(X(OX1)+95,Z(z)+4,z,txt))
dimv(OZ0,OZ1,LEFT-76,'%.2f'%H,Z)
dimv(SPLIT,OZ1,LEFT-40,'%.2f  bezel'%(OZ1-SPLIT),Z)
dimv(OZ0,SPLIT,LEFT-112,'%.2f  tray'%(SPLIT-OZ0),Z)
dimv(IZ1,OZ1,X(OX0)+30,'%.2f'%g('BEZEL_T'),Z)

A('<text class="sb" x="%.1f" y="%.1f">Vach cong: mat sau Y %.2f den %.2f, mat hong X %.2f den %.2f, day %.2f.  Vach thuong %.2f.</text>'%(LEFT,SBOT+46,g('yin'),g('yout'),g('xin'),g('xout'),g('PORT_WALL'),g('WALL')))
A('<text class="sb" x="%.1f" y="%.1f">Tru Pi O%.2f lo moi O%.2f.  Vit ghep vo: lo tron O%.2f, khoet dau O%.2f sau %.2f.  Go dinh vi cao %.2f day %.2f.</text>'%(LEFT,SBOT+68,g('PI_POST_OD'),g('PI_POST_PILOT'),g('SCR_CLEAR'),g('SCR_CBORE_D'),g('SCR_CBORE_H'),g('LIP_H'),g('LIP_T')))
A('</svg>')
open(OUT,'w',encoding='utf-8').write('\n'.join(o))
print('wrote %s  (%.0f x %.0f px)' % (OUT, PW, PH))
