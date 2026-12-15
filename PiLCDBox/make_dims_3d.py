# -*- coding: utf-8 -*-
"""On-model dimensions for the Pi3B + MSP3526 case, as a toggleable group.

Run inside FreeCAD with Pi3_3_5inchSPI_box open:

    exec(open(r"D:\\learn\\pcb-lab\\PiLCDBox\\make_dims_3d.py").read())

It builds a group called DIMS holding Measure::MeasureDistanceDetached
objects.  Select DIMS in the model tree and press Space to show or hide the
whole set.  Every value is read from build_case.py and REF_Pi3B, so the
numbers follow the model instead of being typed in; re-run after any
rebuild.
"""

import os
import importlib.util
import FreeCAD as App
from FreeCAD import Vector as V

HERE = r"D:\learn\pcb-lab\PiLCDBox"
GROUP = "DIMS"
FONT = 7                      # 3D text height, mm
COLOR = (0.10, 0.37, 0.65)    # dimension colour

_spec = importlib.util.spec_from_file_location(
    "_bc_dim3d", os.path.join(HERE, "build_case.py"))
bc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bc)

doc = App.getDocument(bc.DOC_NAME)
pi = doc.getObject("REF_Pi3B").Shape
yin, yout = bc.port_bay(pi, "+Y")
xin, xout = bc.port_bay(pi, "+X")

# --- clear the previous set -------------------------------------------
old = doc.getObject(GROUP)
if old is not None:
    for child in list(old.Group):
        doc.removeObject(child.Name)
    doc.removeObject(GROUP)
grp = doc.addObject("App::DocumentObjectGroup", GROUP)
grp.Label = GROUP

def dim(name, p1, p2):
    o = doc.addObject("App::MeasureDistance", name)
    o.Position1 = V(*p1)
    o.Position2 = V(*p2)
    try:
        vo = o.ViewObject
        vo.FontSize = FONT
        vo.LineColor = COLOR
        vo.TextColor = COLOR
        vo.ShowDelta = False
    except Exception:
        pass
    grp.addObject(o)
    return o

wx0, wx1 = bc.LENS_X0 - bc.OPEN_GAP, bc.LENS_X1 + bc.OPEN_GAP
wy0, wy1 = bc.LENS_Y0 - bc.OPEN_GAP, bc.LENS_Y1 + bc.OPEN_GAP
OX0, OX1, OY0, OY1 = bc.OX0, bc.OX1, bc.OY0, bc.OY1
OZ0, OZ1 = bc.OZ0, bc.OZ1
F = OZ1 + 0.5                 # just above the front face
sx = [p[0] for p in bc.SCREWS]
sy = [p[1] for p in bc.SCREWS]

dim("D_dai_ngoai",   (OX0, OY0 - 14, F),  (OX1, OY0 - 14, F))
dim("D_rong_ngoai",  (OX0 - 14, OY0, F),  (OX0 - 14, OY1, F))
dim("D_cao_ngoai",   (OX0 - 14, OY0 - 14, OZ0), (OX0 - 14, OY0 - 14, OZ1))
dim("D_lo_kinh_dai", (wx0, OY0 - 5, F),   (wx1, OY0 - 5, F))
dim("D_lo_kinh_rong",(OX0 - 5, wy0, F),   (OX0 - 5, wy1, F))
dim("D_tam_vit_X",   (min(sx), OY1 + 8, F), (max(sx), OY1 + 8, F))
dim("D_tam_vit_Y",   (OX1 + 8, min(sy), F), (OX1 + 8, max(sy), F))
dim("D_day_mat_bezel", (OX1 + 16, OY0 - 5, bc.IZ1), (OX1 + 16, OY0 - 5, OZ1))
dim("D_cao_bezel",   (OX1 + 24, OY0 - 5, bc.SPLIT), (OX1 + 24, OY0 - 5, OZ1))
dim("D_cao_tray",    (OX1 + 32, OY0 - 5, OZ0), (OX1 + 32, OY0 - 5, bc.SPLIT))
dim("D_hoc_sau",     (40, yout, OZ0 - 8),  (40, OY1, OZ0 - 8))
dim("D_vach_cong_sau", (20, yin, OZ0 - 16), (20, yout, OZ0 - 16))

doc.recompute()
print("%s: %d thuoc do. Chon %s trong cay model roi bam Space de bat/tat."
      % (GROUP, len(grp.Group), GROUP))
for o in grp.Group:
    print("   %-18s %8.2f mm" % (o.Name, o.Distance.Value))
