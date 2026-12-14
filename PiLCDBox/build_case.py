# -*- coding: utf-8 -*-
"""
Pi3B + MSP3526 3.5" SPI LCD desktop enclosure - parametric build script.

Run inside FreeCAD (Python console or via MCP execute_code) with the
document Pi3_3_5inchSPI_box open.  Re-running replaces CASE_Bezel and
CASE_Tray; the REF_* reference bodies are never touched.

Coordinate system (inherited from the reference bodies, millimetres):
  X 0..98        display module length   (pin header end at X=0)
  Y 0..55.5      display module width
  Z -2.40        front face of the case AND top of the touch glass:
                 the glass drops through the opening and finishes flush
  Pi 3B PCB      X 11..96, Y -0.25..55.75, Z -20.5 (bottom) .. -19.0 (top)
                 component side faces -Z (board is mounted flipped)

All connector figures below were measured from
"RASPBERRY PI 3 MODEL B---3DModel-STEP-56544.STEP" as placed in this
document; display figures come from the MSP3526 outline drawing
(datasheet V1.0, page 7).

Manufacturing intent: FDM, 2.4 mm walls, no draft, M3 heat-set inserts.
"""

import math
import FreeCAD as App
import Part
from FreeCAD import Vector as V

DOC_NAME = "Pi3_3_5inchSPI_box"

# ----------------------------------------------------------------------
# 1. PARAMETERS
# ----------------------------------------------------------------------

WALL = 2.4                      # nominal wall thickness
RCORN = 4.0                     # outer vertical corner radius
RCAV = 2.0                      # cavity vertical corner radius

# --- display front-face datum (drives the whole envelope in Z) -------
# MSP3526 stack, from the outline drawing (datasheet V1.0, page 7):
#   PCB              98.00 x 55.50 x 1.60   back -8.30, front -6.70
#   LCD + touch lens 84.96 x 55.50 x 4.30   centred on the PCB
# so the top of the glass lands at -2.40.
DISP_GLASS_Z = -2.40            # front of the touch lens
GLASS_PROUD = 0.00              # glass height above the case face:
                                # 0.00 = dead flush, 0.30..0.60 = slightly proud

# --- outer envelope -------------------------------------------------
OX0, OX1 = -3.70, 101.90        # 105.60 long
OY0, OY1 = -11.05, 66.55        # 77.60 deep
OZ0 = -41.50
OZ1 = DISP_GLASS_Z - GLASS_PROUD        # -2.40, level with the glass

SPLIT = -16.80                  # bezel / tray parting plane
LIP_H = 3.00                    # tray locating lip height
LIP_T = 1.20                    # tray locating lip thickness
LIP_C = 0.15                    # lip clearance to bezel wall

# --- internal cavity ------------------------------------------------
IX0, IX1 = OX0 + WALL, OX1 - WALL        # -1.30 .. 99.50
IY0, IY1 = OY0 + WALL, OY1 - WALL        # -8.65 .. 64.15
IZ0 = OZ0 + WALL                         # -39.10  (inner floor)
BEZEL_T = 2.40                           # front face thickness
IZ1 = OZ1 - BEZEL_T                      # -4.80  (inner face of bezel)

# --- display (MSP3526) ----------------------------------------------
DISP_X0, DISP_X1 = 0.0, 98.0
DISP_Y0, DISP_Y1 = 0.0, 55.5
DISP_PCB_FRONT_Z = -6.70        # PCB front face (outside the lens area)
DISP_PCB_BACK_Z = -8.30
# viewing area: 74.04 x 49.56, 9.65 from the far end, 2.97 from each side
VA_X0, VA_X1 = 14.31, 88.35
VA_Y0, VA_Y1 = 2.97, 52.53
# touch lens outline (TP LENS OD) 84.96 x 55.50, centred on the 98.00 PCB and
# running the full PCB width.  This, not the viewing area, is what the front
# opening has to clear: the glass passes through it and sits flush.
LENS_X0, LENS_X1 = 6.52, 91.48
LENS_Y0, LENS_Y1 = 0.00, 55.50
OPEN_GAP = 0.35                 # opening clearance around the glass, per side
OPEN_R = 1.00                   # opening corner radius
OPEN_CHAM = 0.30                # edge break on the outer face
# The glass corners are square.  A rounded opening corner cuts back towards
# them, so the radius is capped: the arc centre sits (OPEN_R - OPEN_GAP) in
# from both glass faces, and its distance to the glass corner must not exceed
# OPEN_R.  That gives OPEN_R <= (2 + sqrt(2)) * OPEN_GAP; 0.05 keeps a margin.
OPEN_R = min(OPEN_R, (2.0 + math.sqrt(2.0)) * OPEN_GAP - 0.05)
# 4 x M3 mounting holes, 92.00 x 49.50 pattern, 3.00 in from every edge
DISP_HOLES = [(3.0, 3.0), (95.0, 3.0), (3.0, 52.5), (95.0, 52.5)]
DISP_POST_OD = 6.0
DISP_POST_PILOT = 2.6
DISP_FACE_MIN = 1.20            # solid front face left above the pilot holes

# --- Raspberry Pi 3B -------------------------------------------------
PCB_BOT = -20.50
PI_HOLES = [(14.5, 3.25), (72.5, 3.25), (14.5, 52.25), (72.5, 52.25)]
PI_POST_OD = 6.5
PI_POST_PILOT = 2.5             # M2.5 self-tapping
PI_POST_SKIRT = 2.0             # conical base skirt height

# --- case screws: M3 heat-set inserts in the bezel, screws from below
SCREWS = [(8.0, -6.00), (90.0, -6.00), (8.0, 61.50), (90.0, 61.50)]
PORT_R = 1.00                   # corner radius of the rectangular port cutouts
SCR_TUBE_OD = 7.0
SCR_CLEAR = 3.40                # M3 clearance
SCR_CBORE_D = 6.40              # cap head counterbore
SCR_CBORE_H = 3.00
INSERT_D = 4.00                 # M3 heat-set insert
INSERT_H = 6.50
BOSS_OD = 7.0
BOSS_TOP = -8.00

# --- rear I/O bay (+Y face steps in so plugs can reach) --------------
BAY_X0, BAY_X1 = 13.0, 73.0
BAY_WALL_IN = 58.25             # inner face of the stepped wall
BAY_WALL_OUT = 60.65            # outer face of the stepped wall

# --- port openings ----------------------------------------------------
# Every opening is the connector's own projected silhouette, taken from the
# STEP model and grown by PORT_CLEAR all round - not a bounding rectangle.
# Geometry above PORT_ZMAX is ignored: that is only the through-pins poking
# past the PCB, and following them would open a window onto the board edge.
PORT_CLEAR = 0.40
PORT_ZMAX = PCB_BOT             # -20.50, the underside of the PCB
PORT_SAMPLES = 24               # section planes used to build a silhouette

# name, face, XY region selecting the connector's solids in REF_Pi3B
CONNECTORS = [
    ("USB_lower", "+X", (80.60, 98.80, 1.25, 16.25)),
    ("USB_upper", "+X", (80.60, 98.80, 19.25, 34.25)),
    ("Ethernet", "+X", (76.65, 98.15, 37.40, 53.60)),
    ("Power_microUSB", "+Y", (17.90, 25.30, 51.20, 56.75)),
    ("HDMI", "+Y", (35.50, 50.50, 45.70, 57.25)),
    ("Audio", "+Y", (61.35, 67.65, 43.75, 57.75)),
]

# -X face: microSD access slot
SD_Y0, SD_Y1 = 20.00, 35.50
SD_Z0, SD_Z1 = -24.20, -20.40

# --- ventilation -------------------------------------------------------
FLOOR_VENT_X0, FLOOR_VENT_X1 = 24.0, 84.0
FLOOR_VENT_Y0, FLOOR_VENT_Y1 = 7.0, 48.0
FLOOR_VENT_W = 2.5
FLOOR_VENT_PITCH = 6.0
SIDE_VENT_Z0, SIDE_VENT_Z1 = -36.0, -25.0
SIDE_VENT_Y0, SIDE_VENT_Y1 = 9.0, 47.0
SIDE_VENT_W = 2.5
SIDE_VENT_PITCH = 6.5


# ----------------------------------------------------------------------
# 2. HELPERS
# ----------------------------------------------------------------------

def rrect_wire(x0, x1, y0, y1, z, r):
    """Closed rounded-rectangle wire in the Z=z plane."""
    r = min(r, (x1 - x0) / 2.0 - 1e-6, (y1 - y0) / 2.0 - 1e-6)
    if r <= 1e-6:
        pts = [V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z), V(x0, y0, z)]
        return Part.makePolygon(pts)

    def arc(cx, cy, a0, a1):
        p0 = V(cx + r * math.cos(a0), cy + r * math.sin(a0), z)
        pm = V(cx + r * math.cos((a0 + a1) / 2), cy + r * math.sin((a0 + a1) / 2), z)
        p1 = V(cx + r * math.cos(a1), cy + r * math.sin(a1), z)
        return Part.Arc(p0, pm, p1).toShape()

    e = [
        Part.LineSegment(V(x0 + r, y0, z), V(x1 - r, y0, z)).toShape(),
        arc(x1 - r, y0 + r, -math.pi / 2, 0.0),
        Part.LineSegment(V(x1, y0 + r, z), V(x1, y1 - r, z)).toShape(),
        arc(x1 - r, y1 - r, 0.0, math.pi / 2),
        Part.LineSegment(V(x1 - r, y1, z), V(x0 + r, y1, z)).toShape(),
        arc(x0 + r, y1 - r, math.pi / 2, math.pi),
        Part.LineSegment(V(x0, y1 - r, z), V(x0, y0 + r, z)).toShape(),
        arc(x0 + r, y0 + r, math.pi, 1.5 * math.pi),
    ]
    return Part.Wire(e)


def rrect_solid(x0, x1, y0, y1, z0, z1, r):
    """Prism with rounded vertical corners."""
    return Part.Face(rrect_wire(x0, x1, y0, y1, z0, r)).extrude(V(0, 0, z1 - z0))


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def slot_x(x0, x1, y0, y1, z0, z1):
    """Rounded-end slot in the XY plane, extruded in Z (rounded in X-Y)."""
    r = min((x1 - x0), (y1 - y0)) / 2.0
    return rrect_solid(x0, x1, y0, y1, z0, z1, r)


def zcyl(x, y, z0, z1, d):
    lo, hi = (z0, z1) if z0 <= z1 else (z1, z0)
    return Part.makeCylinder(d / 2.0, hi - lo, V(x, y, lo))


def xcyl(x0, x1, y, z, d):
    return Part.makeCylinder(d / 2.0, x1 - x0, V(x0, y, z), V(1, 0, 0))


def ycyl(y0, y1, x, z, d):
    return Part.makeCylinder(d / 2.0, y1 - y0, V(x, y0, z), V(0, 1, 0))


def yslot(x0, x1, z0, z1, y0, y1, r=None):
    """Slot cut through a wall whose normal is Y. r=None -> stadium ends."""
    if r is None:
        r = min((x1 - x0), (z1 - z0)) / 2.0
    f = Part.Face(rrect_wire(x0, x1, z0, z1, 0.0, r))
    f.rotate(V(0, 0, 0), V(1, 0, 0), 90)      # XZ plane, normal +Y
    f.translate(V(0, y0, 0))
    return f.extrude(V(0, y1 - y0, 0))


def xslot(y0, y1, z0, z1, x0, x1, r=None):
    """Slot cut through a wall whose normal is X. r=None -> stadium ends."""
    if r is None:
        r = min((y1 - y0), (z1 - z0)) / 2.0
    f = Part.Face(rrect_wire(y0, y1, z0, z1, 0.0, r))
    f.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    f.rotate(V(0, 0, 0), V(0, 0, 1), 90)
    f.translate(V(x0, 0, 0))
    return f.extrude(V(x1 - x0, 0, 0))


def _plane_rect(axis, pos, a0, a1, b0, b1):
    """Rectangular face lying in the section plane of `axis` at `pos`."""
    if axis == "X":
        pts = [V(pos, a0, b0), V(pos, a1, b0), V(pos, a1, b1), V(pos, a0, b1)]
    else:
        pts = [V(a0, pos, b0), V(a1, pos, b0), V(a1, pos, b1), V(a0, pos, b1)]
    return Part.Face(Part.makePolygon(pts + [pts[0]]))


def section_faces(solids, axis, plane_pos):
    """Cross-sections of `solids` at PORT_SAMPLES planes, moved onto one plane.

    Closed section wires are filled deliberately: a port opening follows the
    connector's outer boundary, not its hollow interior.  Identical sections
    (prismatic bodies repeat) are collapsed so the later union stays cheap.
    """
    norm = V(1, 0, 0) if axis == "X" else V(0, 1, 0)
    lo = min((s.BoundBox.XMin if axis == "X" else s.BoundBox.YMin) for s in solids)
    hi = max((s.BoundBox.XMax if axis == "X" else s.BoundBox.YMax) for s in solids)
    span = hi - lo
    out, seen = [], set()
    for i in range(PORT_SAMPLES + 1):
        t = lo + span * (i / float(PORT_SAMPLES))
        t = min(max(t, lo + span * 1e-3), hi - span * 1e-3)
        for s in solids:
            b = s.BoundBox
            slo, shi = (b.XMin, b.XMax) if axis == "X" else (b.YMin, b.YMax)
            if not (slo < t < shi):
                continue
            try:
                wires = s.slice(norm, t)
            except Exception:
                continue
            for w in wires:
                if not w.isClosed():
                    continue
                try:
                    f = Part.Face(w)
                except Exception:
                    continue
                if f.Area < 0.20:
                    continue
                bb = f.BoundBox
                a0, a1 = ((bb.YMin, bb.YMax) if axis == "X" else (bb.XMin, bb.XMax))
                key = (round(f.Area, 2), round(a0, 2), round(a1, 2),
                       round(bb.ZMin, 2), round(bb.ZMax, 2))
                if key in seen:
                    continue
                seen.add(key)
                d = plane_pos - t
                f.translate(V(d, 0, 0) if axis == "X" else V(0, d, 0))
                out.append(f)
    return out


def grow_face(face, d):
    """Offset a planar face's outer wire outwards by d."""
    ow = face.OuterWire
    for sign in (d, -d):
        try:
            w2 = ow.makeOffset2D(sign)
            f2 = Part.Face(w2)
            if f2.Area > face.Area:
                return f2
        except Exception:
            continue
    return Part.Face(ow)


def port_cutter(solids, axis, t_from, t_to, clear, zmax):
    """Prism through the wall following the connectors' true silhouette.

    Each cross-section is extruded to a prism at the wall and the prisms are
    unioned as solids -- a 3D union is far more dependable in OCCT than
    fusing a few hundred coplanar faces, which collapses to slivers.
    """
    mid = (t_from + t_to) / 2.0
    length = t_to - t_from
    bvec = V(t_from - mid, 0, 0) if axis == "X" else V(0, t_from - mid, 0)
    evec = V(length, 0, 0) if axis == "X" else V(0, length, 0)

    prisms = []
    for f in section_faces(solids, axis, mid):
        g = f.copy()
        g.translate(bvec)
        prisms.append(g.extrude(evec))
    if not prisms:
        return None
    shadow = fuse_all(prisms).removeSplitter()

    # discard anything above the PCB underside (through-pins only)
    bb = shadow.BoundBox
    shadow = shadow.cut(Part.makeBox(bb.XLength + 20, bb.YLength + 20, 80,
                                     V(bb.XMin - 10, bb.YMin - 10, zmax)))
    if clear <= 0:
        return shadow

    # grow by `clear`: offset the outline on the mid-plane and re-extrude
    norm = V(1, 0, 0) if axis == "X" else V(0, 1, 0)
    tools = []
    for w in shadow.slice(norm, mid):
        if not w.isClosed():
            continue
        try:
            f = Part.Face(w)
        except Exception:
            continue
        if f.Area < 1.0:
            continue
        g = grow_face(f, clear)
        g.translate(bvec)
        tools.append(g.extrude(evec))
    if not tools:
        return shadow
    return fuse_all(tools)


def connector_solids(pi_shape, region, zmax_sel):
    x0, x1, y0, y1 = region
    out = []
    for s in pi_shape.Solids:
        b = s.BoundBox
        cx, cy = (b.XMin + b.XMax) / 2.0, (b.YMin + b.YMax) / 2.0
        if x0 - 0.5 <= cx <= x1 + 0.5 and y0 - 0.5 <= cy <= y1 + 0.5 \
                and b.ZMin < zmax_sel:
            out.append(s)
    return out


def fuse_all(shapes):
    out = shapes[0]
    for i, s in enumerate(shapes[1:]):
        if s is None or s.isNull():
            raise ValueError("fuse operand %d is a null shape" % (i + 1))
        out = out.fuse(s)
    return out


def cut_all(base, shapes):
    for i, s in enumerate(shapes):
        if s is None or s.isNull():
            raise ValueError("cut operand %d is a null shape" % i)
        base = base.cut(s)
    return base


# ----------------------------------------------------------------------
# 3. SHELL BODY
# ----------------------------------------------------------------------

def build_bodies():
    outer = rrect_solid(OX0, OX1, OY0, OY1, OZ0, OZ1, RCORN)
    cavity = rrect_solid(IX0, IX1, IY0, IY1, IZ0, IZ1 + 0.001, RCAV)
    body = outer.cut(cavity)

    # --- display opening: the glass passes through and finishes flush
    wx0, wx1 = LENS_X0 - OPEN_GAP, LENS_X1 + OPEN_GAP
    wy0, wy1 = LENS_Y0 - OPEN_GAP, LENS_Y1 + OPEN_GAP
    body = body.cut(rrect_solid(wx0, wx1, wy0, wy1,
                                IZ1 - 1.0, OZ1 + 1.0, OPEN_R))
    if OPEN_CHAM > 0:
        try:
            f_in = Part.Face(rrect_wire(wx0, wx1, wy0, wy1,
                                        OZ1 - OPEN_CHAM, OPEN_R))
            f_out = Part.Face(rrect_wire(wx0 - OPEN_CHAM, wx1 + OPEN_CHAM,
                                         wy0 - OPEN_CHAM, wy1 + OPEN_CHAM,
                                         OZ1 + 0.001, OPEN_R + OPEN_CHAM))
            body = body.cut(Part.makeLoft([f_in.OuterWire, f_out.OuterWire], True))
        except Exception as exc:      # cosmetic only
            App.Console.PrintWarning("opening chamfer skipped: %s\n" % exc)

    bezel = body.common(rrect_solid(OX0, OX1, OY0, OY1, SPLIT, OZ1, RCORN))
    tray = body.common(rrect_solid(OX0, OX1, OY0, OY1, OZ0, SPLIT, RCORN))
    return bezel, tray


# ----------------------------------------------------------------------
# 4. BEZEL (upper part: front face, display, inserts)
# ----------------------------------------------------------------------

def build_bezel(bezel):
    adds, cuts = [], []

    # display support posts (stand on the bezel inner face, reach the PCB)
    for (hx, hy) in DISP_HOLES:
        adds.append(zcyl(hx, hy, IZ1 + 0.20, DISP_PCB_FRONT_Z, DISP_POST_OD))
        cuts.append(zcyl(hx, hy, DISP_PCB_FRONT_Z - 0.01,
                         OZ1 - DISP_FACE_MIN, DISP_POST_PILOT))

    # M3 heat-set insert bosses, hanging from the bezel down to the joint
    for (sx, sy) in SCREWS:
        adds.append(zcyl(sx, sy, SPLIT, BOSS_TOP, BOSS_OD))
        cuts.append(zcyl(sx, sy, SPLIT - 0.01, SPLIT + INSERT_H, INSERT_D))

    bezel = fuse_all([bezel] + adds)
    bezel = cut_all(bezel, cuts)
    return bezel.removeSplitter()


# ----------------------------------------------------------------------
# 5. TRAY (lower part: Pi, all port openings, vents)
# ----------------------------------------------------------------------

def build_tray(tray, pi_shape):
    # --- stepped rear I/O bay: thicken, then open the outer face
    tray = tray.fuse(box(BAY_X0, BAY_X1, BAY_WALL_IN, IY1 + 0.01, IZ0, SPLIT))
    tray = tray.cut(rrect_solid(BAY_X0 - 0.01, BAY_X1 + 0.01,
                                BAY_WALL_OUT, OY1 + 1.0,
                                OZ0 - 1.0, SPLIT + 0.01, 1.5))

    adds, cuts = [], []

    # --- tray locating lip (omitted across the I/O bay)
    # the lip root is flush with the wall so it fuses into the tray; the
    # clearance to the bezel is taken off its outer face above the split
    lip_out = rrect_solid(IX0, IX1, IY0, IY1, SPLIT - 0.80, SPLIT + LIP_H, RCAV)
    lip_in = rrect_solid(IX0 + LIP_T, IX1 - LIP_T, IY0 + LIP_T, IY1 - LIP_T,
                         SPLIT - 2.0, SPLIT + LIP_H + 1.0, RCAV)
    lip = lip_out.cut(lip_in)
    lip = lip.cut(box(BAY_X0 - 1.0, BAY_X1 + 1.0, BAY_WALL_IN - 1.0, OY1 + 1.0,
                      SPLIT - 1.0, SPLIT + LIP_H + 1.0))
    # interrupt the lip where the screw bosses come down from the bezel
    for (sx, sy) in SCREWS:
        lip = lip.cut(zcyl(sx, sy, SPLIT - 1.0, SPLIT + LIP_H + 1.0, BOSS_OD + 0.8))
    adds.append(lip)

    # --- Raspberry Pi standoffs
    for (hx, hy) in PI_HOLES:
        adds.append(zcyl(hx, hy, IZ0, PCB_BOT, PI_POST_OD))
        adds.append(Part.makeCone(PI_POST_OD / 2.0 + 1.5, PI_POST_OD / 2.0,
                                  PI_POST_SKIRT, V(hx, hy, IZ0)))
        cuts.append(zcyl(hx, hy, PCB_BOT - 8.0, PCB_BOT + 0.01, PI_POST_PILOT))

    # --- case screw tubes, counterbored from the underside
    for (sx, sy) in SCREWS:
        adds.append(zcyl(sx, sy, OZ0, SPLIT, SCR_TUBE_OD))
        cuts.append(zcyl(sx, sy, OZ0 - 0.01, SPLIT + 0.01, SCR_CLEAR))
        cuts.append(zcyl(sx, sy, OZ0 - 0.01, OZ0 + SCR_CBORE_H, SCR_CBORE_D))

    tray = fuse_all([tray] + adds)

    # --- lip-to-bezel clearance, taken off the lip's outer face
    ring = rrect_solid(IX0 - 0.01, IX1 + 0.01, IY0 - 0.01, IY1 + 0.01,
                       SPLIT, SPLIT + LIP_H + 0.5, RCAV)
    ring = ring.cut(rrect_solid(IX0 + LIP_C, IX1 - LIP_C,
                                IY0 + LIP_C, IY1 - LIP_C,
                                SPLIT - 0.5, SPLIT + LIP_H + 1.0, RCAV))
    cuts.append(ring)

    # --- port openings: the connectors' own silhouettes, grown by PORT_CLEAR
    for (name, face, region) in CONNECTORS:
        sel = connector_solids(pi_shape, region, PCB_BOT)
        if not sel:
            App.Console.PrintWarning("no solids found for %s\n" % name)
            continue
        if face == "+X":
            tool = port_cutter(sel, "X", IX1 - 1.0, OX1 + 1.0,
                               PORT_CLEAR, PORT_ZMAX)
        else:
            tool = port_cutter(sel, "Y", BAY_WALL_IN - 1.0, BAY_WALL_OUT + 1.0,
                               PORT_CLEAR, PORT_ZMAX)
        if tool is None:
            App.Console.PrintWarning("no silhouette for %s\n" % name)
            continue
        cuts.append(tool)

    # --- -X face: microSD access
    cuts.append(xslot(SD_Y0, SD_Y1, SD_Z0, SD_Z1, OX0 - 1.0, IX0 + 1.0))

    # --- floor ventilation
    x = FLOOR_VENT_X0
    while x + FLOOR_VENT_W <= FLOOR_VENT_X1:
        cuts.append(slot_x(x, x + FLOOR_VENT_W, FLOOR_VENT_Y0, FLOOR_VENT_Y1,
                           OZ0 - 1.0, IZ0 + 1.0))
        x += FLOOR_VENT_PITCH

    # --- -X wall ventilation
    y = SIDE_VENT_Y0
    while y + SIDE_VENT_W <= SIDE_VENT_Y1:
        cuts.append(xslot(y, y + SIDE_VENT_W, SIDE_VENT_Z0, SIDE_VENT_Z1,
                          OX0 - 1.0, IX0 + 1.0))
        y += SIDE_VENT_PITCH

    tray = cut_all(tray, cuts)
    return tray.removeSplitter()


# ----------------------------------------------------------------------
# 6. DOCUMENT UPDATE
# ----------------------------------------------------------------------

def put(doc, name, shape, color):
    obj = doc.getObject(name)
    if obj is None:
        obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.Label = name
    try:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Visibility = True
    except Exception:
        pass
    return obj


def update_display_reference(doc):
    """Rebuild REF_Display_MSP3526 to the real two-step outline.

    It used to be a single 98.00 x 55.50 x 5.90 block, which pretends the
    LCD/lens stack runs the whole length of the PCB.  It does not: the stack
    is 84.96 long and centred, and the two bare PCB strips it leaves at each
    end are exactly where the bezel frame and the display posts now sit.
    Keeping the old block would hide a collision that is not there.
    """
    obj = doc.getObject("REF_Display_MSP3526")
    if obj is None:
        return
    pcb = box(DISP_X0, DISP_X1, DISP_Y0, DISP_Y1,
              DISP_PCB_BACK_Z, DISP_PCB_FRONT_Z)
    stack = box(LENS_X0, LENS_X1, LENS_Y0, LENS_Y1,
                DISP_PCB_FRONT_Z, DISP_GLASS_Z)
    obj.Shape = pcb.fuse(stack).removeSplitter()


def main():
    doc = App.getDocument(DOC_NAME)
    update_display_reference(doc)

    bezel_raw, tray_raw = build_bodies()
    bezel = build_bezel(bezel_raw)
    tray = build_tray(tray_raw, doc.getObject("REF_Pi3B").Shape)

    put(doc, "CASE_Bezel", bezel, (0.85, 0.85, 0.88))
    put(doc, "CASE_Tray", tray, (0.25, 0.26, 0.30))

    # retire the previous hand-built shells rather than deleting them
    for old, new in (("Front_Shell", "OLD_Front_Shell"),
                     ("Rear_Cover", "OLD_Rear_Cover")):
        o = doc.getObject(old)
        if o is not None:
            o.Label = new
            try:
                o.ViewObject.Visibility = False
            except Exception:
                pass

    doc.recompute()
    print("bezel volume  %.1f mm3" % bezel.Volume)
    print("tray  volume  %.1f mm3" % tray.Volume)
    print("outer envelope %.2f x %.2f x %.2f mm"
          % (OX1 - OX0, OY1 - OY0, OZ1 - OZ0))
    print("glass top %.2f, case front face %.2f, proud by %.2f mm"
          % (DISP_GLASS_Z, OZ1, DISP_GLASS_Z - OZ1))
    return bezel, tray


if __name__ == "__main__":
    main()
