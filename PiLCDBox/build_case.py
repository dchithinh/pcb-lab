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
                 the glass drops through the opening and finishes flush.
                 The bezel face is 4.30 thick (= the LCD/touch stack) and
                 rests on the display PCB at -6.70, so the module is located
                 in Z by the case itself, not by standoffs.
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

# --- display (MSP3526) ----------------------------------------------
DISP_X0, DISP_X1 = 0.0, 98.0
DISP_Y0, DISP_Y1 = 0.0, 55.5
# Thickness stack, MSP3526 outline drawing (datasheet V1.0, page 7):
#   PCB                            1.60
#   LCD mounting adhesive          0.50
#   LCD module, adhesive excluded  2.50 +/-0.1
#   touch panel adhesive           0.50
#   touch glass, adhesive excluded 0.80
#   total, header not soldered     5.90   -> 4.30 proud of the PCB front
DISP_PCB_FRONT_Z = -6.70        # PCB front face (outside the lens area)
DISP_PCB_BACK_Z = -8.30
DISP_STACK_H = 4.30             # LCD + touch stack standing on the PCB
# viewing area: 74.04 x 49.56, 9.65 from the far end, 2.97 from each side
VA_X0, VA_X1 = 14.31, 88.35
VA_Y0, VA_Y1 = 2.97, 52.53
# touch lens outline (TP LENS OD) 84.96 x 55.50, centred on the 98.00 PCB and
# running the full PCB width.  This, not the viewing area, is what the front
# opening has to clear: the glass passes through it and sits flush.
LENS_X0, LENS_X1 = 6.52, 91.48
LENS_Y0, LENS_Y1 = 0.00, 55.50
# The opening is the lens outline itself: no decorative gap, just enough
# clearance for FDM tolerance so the module drops in without being forced.
# Set it to 0.00 for a nominal fit if your printer runs dimensionally true.
OPEN_GAP = 0.10                 # opening clearance around the glass, per side
OPEN_CHAM = 0.30                # edge break on the outer face
# The touch lens has square corners, so the opening has square corners too.
# Any fillet here would cut back towards the glass corner and leave a visible
# crescent of daylight at each corner of the display; the outer shell keeps
# its RCORN = 4.0 rounding, the window does not.
OPEN_R = 0.00
# 4 x M3 mounting holes, 92.00 x 49.50 pattern, 3.00 in from every edge
DISP_HOLES = [(3.0, 3.0), (95.0, 3.0), (3.0, 52.5), (95.0, 52.5)]
DISP_POST_PILOT = 2.6           # M3 self-tapping, straight into the bezel face
DISP_FACE_MIN = 1.20            # solid front face left above the pilot holes
                                # -> 3.10 mm of thread engagement

# --- bezel thickness (derived from the display stack) ----------------
# The bezel is exactly as thick as the part of the display that stands proud
# of its PCB, so its inner face lands on the display PCB front face.  The
# module is then trapped between that face and its screws: pushed up from
# inside it cannot ride forwards, and the glass finishes dead level with the
# outside of the case.
IZ1 = DISP_PCB_FRONT_Z          # -6.70  (inner face of the bezel)
BEZEL_T = OZ1 - IZ1             # 4.30   front face thickness
assert abs(BEZEL_T - DISP_STACK_H - GLASS_PROUD) < 1e-9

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

# --- recessed I/O bays (both port faces step in to meet the connectors)
# A connector that stops short of the wall turns its opening into a blind
# hole: the plug has to reach down it and the moulded boot fouls the case
# before the contacts are home.  So each port face steps inwards until its
# OUTER surface sits at the connector noses, and the openings are cut
# through that thinner local wall.  The step positions are read from the
# STEP model in build_tray(), never typed in, so they follow the Pi.
PORT_WALL = 1.60                # local wall thickness at the ports
PORT_BAY_PCB_GAP = 0.30         # keep the step clear of the Pi PCB edge
REAR_BAY_X0, REAR_BAY_X1 = 13.0, 73.0      # +Y bay, X span
SIDE_BAY_Y0, SIDE_BAY_Y1 = 0.0, 55.0       # +X bay, Y span
BAY_R = 1.5                     # corner radius of the bay pockets

# --- port openings ----------------------------------------------------
# Every opening is the connector's own projected silhouette, taken from the
# STEP model and grown by PORT_CLEAR all round - not a bounding rectangle.
# Geometry above PORT_ZMAX is ignored: that is only the through-pins poking
# past the PCB, and following them would open a window onto the board edge.
PORT_CLEAR = 0.40
PORT_ZMAX = PCB_BOT             # -20.50, the underside of the PCB
# Each connector in the STEP file is one or two housing solids plus twenty to
# thirty tiny ones: pins, contacts, latches, LED lenses.  Only the housings
# decide the opening; anything below this volume is hardware detail and is
# ignored, otherwise the outline turns into a saw edge.
PORT_BODY_MIN_VOL = 10.0        # mm3
PORT_SAMPLES = 16               # section planes across the overhang
PORT_MIN_AREA = 0.30            # ignore section crumbs smaller than this
# A single section is only allowed to stand for the whole connector when it
# actually fills the connector's envelope.  The stacked USB-A is the case
# that fails: its widest section is one of the two slots, 18% of the
# housing, so following it would cut a letterbox instead of a port.
PORT_OUTLINE_MIN_FILL = 0.60
# A single clean section can still miss a tab that appears further along the
# connector.  Rather than fall back to a ragged union of every section, the
# opening is checked against the real hardware and the clearance opened up
# until nothing fouls - the shape stays smooth, the fit is proven.
PORT_CLEAR_STEPS = (0.00, 0.15, 0.30, 0.50, 0.80)
PORT_FIT_TOL = 1.0e-3           # mm3 of leftover interference tolerated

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


def _filled_faces(wires):
    """Closed section wires -> filled faces, one per connected region.

    Filling matters: a connector housing is sheet metal, so its section is a
    ring.  Used as-is it would cut a ring and leave a plug of plastic in the
    middle of the port - which is exactly what the first version of this
    script did.  Each region is refilled from its outer wire so only the
    outline survives.
    """
    faces = []
    for w in wires:
        if not w.isClosed():
            continue
        try:
            f = Part.Face(w)
        except Exception:
            continue
        if f.Area < PORT_MIN_AREA:
            continue
        faces.append(f)
    if not faces:
        return []
    region = fuse_all(faces).removeSplitter()
    out = []
    for f in region.Faces:
        try:
            out.append(Part.Face(f.OuterWire))
        except Exception:
            out.append(f)
    return out


def grow_face(face, d):
    """Offset a planar face's outer wire outwards by d, or None on failure.

    None matters: a silent fall back to the original wire would hand back a
    zero-clearance opening, and nothing downstream would notice.  The
    micro-USB shell is the one that provokes it -- 28 edges with sub-
    millimetre radii, which the 2D offset refuses.
    """
    base = Part.Face(face.OuterWire)
    for sign in (d, -d):
        try:
            f2 = Part.Face(base.OuterWire.makeOffset2D(sign))
        except Exception:
            continue
        if f2.Area > base.Area * 1.001:
            return f2
    for join in (0, 1, 2):
        try:
            f2 = base.makeOffset2D(d, join=join, fill=False)
            f2 = Part.Face(f2.Wires[0]) if f2.Wires else None
        except Exception:
            continue
        if f2 is not None and f2.Area > base.Area * 1.001:
            return f2
    return None


def board_edge(pi_shape, face):
    """Where the Pi PCB itself ends on the given face."""
    for s in pi_shape.Solids:
        b = s.BoundBox
        if abs(b.ZMin - PCB_BOT) < 0.20 and abs(b.ZLength - 1.50) < 0.30 \
                and b.XLength > 80.0:
            return b.XMax if face == "+X" else b.YMax
    raise ValueError("Pi PCB slab not found in REF_Pi3B")


def _band_box(wall_from, wall_to, face, like):
    """Box covering the wall band, generous in the other two directions."""
    b = like.BoundBox
    if face == "+X":
        return Part.makeBox(wall_to - wall_from, b.YLength + 20,
                            b.ZLength + 20,
                            V(wall_from, b.YMin - 10, b.ZMin - 10))
    return Part.makeBox(b.XLength + 20, wall_to - wall_from, b.ZLength + 20,
                        V(b.XMin - 10, wall_from, b.ZMin - 10))


def port_cutter(solids, face, pi_shape, wall_from, wall_to, clear, zmax):
    """Prism through the wall following the connector's real mouth.

    Only the stretch that actually passes through the wall is examined -
    the overlap of the wall band with the part overhanging the board edge.
    That is the part a plug mates with, and it is the only way the shape
    survives: look at the whole connector and the audio jack's round barrel
    is swallowed by the square body behind it, turning a circle into a
    rectangle.  Looking outside the wall band is just as wrong the other
    way: the Ethernet shield grows solder tabs partway along, and a section
    taken in front of them cuts an opening that then fouls them.

    The widest single section of that stretch becomes the opening, so the
    round jack stays round and the HDMI keeps its tapered, radiused mouth.
    Unioning every section instead leaves a staircase edge, because these
    housings carry dimples, tabs and steps that each section catches
    differently.  Where no single section represents the connector -- the
    stacked USB-A, whose sections are its two separate slots -- the housing
    envelope is used as a rounded rectangle, which is what USB-A is anyway.
    """
    bodies = [s for s in solids if s.Volume >= PORT_BODY_MIN_VOL] or solids
    norm = V(1, 0, 0) if face == "+X" else V(0, 1, 0)
    gv = ((lambda b: (b.XMin, b.XMax)) if face == "+X"
          else (lambda b: (b.YMin, b.YMax)))
    edge = board_edge(pi_shape, face)
    nose = max(gv(s.BoundBox)[1] for s in bodies)
    lo, hi = max(edge, wall_from), min(nose, wall_to)
    if hi - lo < 0.20:                      # connector stops short of the
        lo, hi = edge, nose                 # wall: fall back to the overhang
    if hi - lo < 0.20:
        return None

    t_from, t_to = wall_from - 1.0, wall_to + 1.0

    bbs = [s.BoundBox for s in bodies]
    if face == "+X":
        a0, a1 = min(b.YMin for b in bbs), max(b.YMax for b in bbs)
    else:
        a0, a1 = min(b.XMin for b in bbs), max(b.XMax for b in bbs)
    z0 = min(b.ZMin for b in bbs)
    z1 = min(max(b.ZMax for b in bbs), zmax)

    best = None
    for i in range(PORT_SAMPLES + 1):
        t = lo + (hi - lo) * (i / float(PORT_SAMPLES))
        t = min(max(t, lo + 0.02), hi - 0.02)
        wires = []
        for s in bodies:
            w0, w1 = gv(s.BoundBox)
            if w0 < t < w1:
                try:
                    wires += s.slice(norm, t)
                except Exception:
                    continue
        for f in _filled_faces(wires):
            if best is None or f.Area > best[0]:
                best = (f.Area, t, f)

    envelope = (a1 - a0) * (z1 - z0)
    use_outline = False
    if best is not None and envelope > 0:
        fb = best[2].BoundBox
        side = fb.YLength if face == "+X" else fb.XLength
        use_outline = side * fb.ZLength >= PORT_OUTLINE_MIN_FILL * envelope

    def make(c):
        if use_outline:
            # real outline.  No z-clip here: the section came from the
            # housing itself, so there are no through-pins to chop off, and
            # clipping would flatten the top off the round jack.
            g = grow_face(best[2], c) if c > 0 else Part.Face(best[2].OuterWire)
            if g is not None:
                g = g.copy()
                g.translate(norm * (t_from - best[1]))
                return g.extrude(norm * (t_to - t_from))
            App.Console.PrintWarning(
                "outline offset failed, using the envelope instead\n")
        # envelope fallback: a rounded rectangle, clipped so it cannot open
        # onto the board edge (these envelopes do include the solder legs).
        args = (a0 - c, a1 + c, z0 - c, min(z1 + c, zmax),
                t_from, t_to, PORT_R)
        return xslot(*args) if face == "+X" else yslot(*args)

    # everything the connector has inside the wall band, tabs included
    band = []
    for s in solids:
        b = s.BoundBox
        lo_s, hi_s = gv(b)
        if hi_s > wall_from and lo_s < wall_to:
            band.append(s)

    tool = None
    for extra in PORT_CLEAR_STEPS:
        tool = make(clear + extra)
        left = 0.0
        for s in band:
            try:
                left += s.cut(tool).common(
                    _band_box(wall_from, wall_to, face, s)).Volume
            except Exception:
                left += 1.0
        if left <= PORT_FIT_TOL:
            if extra > 0:
                App.Console.PrintMessage(
                    "   clearance opened to %.2f to clear the hardware\n"
                    % (clear + extra))
            return tool
    App.Console.PrintWarning("port still fouls the connector by %.4f mm3\n"
                             % left)
    return tool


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
                                         OZ1 + 0.001, OPEN_R))
            body = body.cut(Part.makeLoft([f_in.OuterWire, f_out.OuterWire], True))
        except Exception as exc:      # cosmetic only
            App.Console.PrintWarning("opening chamfer skipped: %s\n" % exc)

    bezel = body.common(rrect_solid(OX0, OX1, OY0, OY1, SPLIT, OZ1, RCORN))
    tray = body.common(rrect_solid(OX0, OX1, OY0, OY1, OZ0, SPLIT, RCORN))
    return bezel, tray


# ----------------------------------------------------------------------
# 4. BEZEL (upper part: front face, display, inserts)
# ----------------------------------------------------------------------

def build_bezel(bezel, pi_shape):
    # --- close the case over the stepped port walls -------------------
    # The tray's port walls step inwards to meet the connectors, but the
    # bezel above them did not follow, leaving a slot straight into the
    # case: 6.40 wide on the back, 0.70 on the side, the full height of
    # the bezel cavity.  Each side is closed the way its clearances allow.
    yin, yout = port_bay(pi_shape, "+Y")
    xin, xout = port_bay(pi_shape, "+X")

    # +Y: nothing of the display reaches past Y 55.50, so the rear wall can
    # step all the way in and stack on the tray's port wall.  The recess
    # then runs the full height of the back face.  Its cut is inset by
    # PORT_WALL at each end: the bezel has no floor to hang this wall from,
    # so without the two end walls it comes out as a loose second solid.
    # The tray's cut is inset to match, so the recess walls line up.
    bezel = bezel.fuse(box(REAR_BAY_X0, REAR_BAY_X1, yin, IY1 + 0.01,
                           SPLIT, IZ1))
    bezel = bezel.cut(rrect_solid(REAR_BAY_X0 + PORT_WALL, REAR_BAY_X1 - PORT_WALL,
                                  yout, OY1 + 1.0,
                                  SPLIT - 1.0, IZ1 + 0.01, BAY_R))
    # +X: the display PCB runs out to X 98.00, so the wall cannot step in
    # to 97.20 without hitting it.  Thicken it inwards to the port wall's
    # outer face instead - the gap closes and the outside is unchanged.
    bezel = bezel.fuse(box(xout, IX1 + 0.01, SIDE_BAY_Y0, SIDE_BAY_Y1,
                           SPLIT, IZ1))

    adds, cuts = [], []

    # display screw pilots.  There are no standoffs any more: the bezel face
    # is 4.30 thick and seats straight onto the display PCB, so the screws
    # pull the board flat against it.
    for (hx, hy) in DISP_HOLES:
        cuts.append(zcyl(hx, hy, IZ1 - 0.01,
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

def port_bay(pi_shape, face):
    """Where the local port wall goes: (inner face, outer face).

    The outer face lands on the furthest connector nose, so plugs seat flush.
    The inner face is PORT_WALL behind it, but never closer to the Pi PCB
    than PORT_BAY_PCB_GAP - the step must not bite into the board.
    """
    nose = None
    for (name, f, region) in CONNECTORS:
        if f != face:
            continue
        sel = connector_solids(pi_shape, region, PCB_BOT)
        bodies = [s for s in sel if s.Volume >= PORT_BODY_MIN_VOL] or sel
        for s in bodies:
            b = s.BoundBox
            v = b.XMax if face == "+X" else b.YMax
            nose = v if nose is None else max(nose, v)
    if nose is None:
        raise ValueError("no connectors on face %s" % face)
    edge = board_edge(pi_shape, face)
    inner = min(nose - PORT_WALL, 1e9)
    if inner < edge + PORT_BAY_PCB_GAP:
        inner = edge + PORT_BAY_PCB_GAP
    return inner, nose


def build_tray(tray, pi_shape):
    # --- port walls step in to the connectors, then the face outside them
    # is opened up so a plug and its boot have room
    yin, yout = port_bay(pi_shape, "+Y")
    xin, xout = port_bay(pi_shape, "+X")

    tray = tray.fuse(box(REAR_BAY_X0, REAR_BAY_X1, yin, IY1 + 0.01,
                         IZ0, SPLIT))
    tray = tray.cut(rrect_solid(REAR_BAY_X0 + PORT_WALL, REAR_BAY_X1 - PORT_WALL,
                                yout, OY1 + 1.0,
                                OZ0 - 1.0, SPLIT + 0.01, BAY_R))
    tray = tray.fuse(box(xin, IX1 + 0.01, SIDE_BAY_Y0, SIDE_BAY_Y1,
                         IZ0, SPLIT))
    tray = tray.cut(rrect_solid(xout, OX1 + 1.0,
                                SIDE_BAY_Y0 - 0.01, SIDE_BAY_Y1 + 0.01,
                                OZ0 - 1.0, SPLIT + 0.01, BAY_R))

    adds, cuts = [], []

    # --- tray locating lip (omitted across the I/O bay)
    # the lip root is flush with the wall so it fuses into the tray; the
    # clearance to the bezel is taken off its outer face above the split
    lip_out = rrect_solid(IX0, IX1, IY0, IY1, SPLIT - 0.80, SPLIT + LIP_H, RCAV)
    lip_in = rrect_solid(IX0 + LIP_T, IX1 - LIP_T, IY0 + LIP_T, IY1 - LIP_T,
                         SPLIT - 2.0, SPLIT + LIP_H + 1.0, RCAV)
    lip = lip_out.cut(lip_in)
    lip = lip.cut(box(REAR_BAY_X0 - 1.0, REAR_BAY_X1 + 1.0, yin - 1.0,
                      OY1 + 1.0, SPLIT - 1.0, SPLIT + LIP_H + 1.0))
    lip = lip.cut(box(xin - 1.0, OX1 + 1.0, SIDE_BAY_Y0 - 1.0,
                      SIDE_BAY_Y1 + 1.0, SPLIT - 1.0, SPLIT + LIP_H + 1.0))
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

    # --- port openings: each connector housing, grown by PORT_CLEAR
    for (name, face, region) in CONNECTORS:
        sel = connector_solids(pi_shape, region, PCB_BOT)
        if not sel:
            App.Console.PrintWarning("no solids found for %s\n" % name)
            continue
        if face == "+X":
            tool = port_cutter(sel, face, pi_shape, xin, xout,
                               PORT_CLEAR, PORT_ZMAX)
        else:
            tool = port_cutter(sel, face, pi_shape, yin, yout,
                               PORT_CLEAR, PORT_ZMAX)
        if tool is None:
            App.Console.PrintWarning("no outline for %s\n" % name)
            continue
        b = tool.BoundBox
        App.Console.PrintMessage(
            "%-16s opening %6.2f x %6.2f\n"
            % (name, b.YLength if face == "+X" else b.XLength, b.ZLength))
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
    bezel = build_bezel(bezel_raw, doc.getObject("REF_Pi3B").Shape)
    tray = build_tray(tray_raw, doc.getObject("REF_Pi3B").Shape)

    put(doc, "CASE_Bezel", bezel, (0.85, 0.85, 0.88))
    put(doc, "CASE_Tray", tray, (0.25, 0.26, 0.30))

    # drop the hand-built shells from the pre-script version.  They were kept
    # around (renamed OLD_*) only to compare dimensions while the parametric
    # build was settling; CASE_Bezel + CASE_Tray are the model now.  Both
    # spellings are matched so an already-renamed document cleans up too.
    for old in ("Front_Shell", "Rear_Cover",
                "OLD_Front_Shell", "OLD_Rear_Cover"):
        o = doc.getObject(old)
        if o is None:
            for cand in doc.Objects:
                if cand.Label == old:
                    o = cand
                    break
        if o is not None:
            doc.removeObject(o.Name)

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
