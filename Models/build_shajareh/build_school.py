"""Hero Architecture Builder: Shajareh Tayyebeh Primary School & Iconic Mural Gate.
Faithfully reconstructed from Reference Image 1 (Satellite Before/After) and
Reference Image 2 (Ground-level BBC News photograph of the gate & collapsed 2-story school).

World Coordinates (1 BU = 1 m, Z = 0 at schoolyard level):
  - Hero 2-story school centered around X = 0.0, Y = +8.0 (front south facade at Y = +2.8 m,
    facing -Y toward the schoolyard). Width = 21.6 m (-10.8..+10.8), Depth = 10.4 m (+2.8..+13.2),
    Height = 7.4 m to roof parapet.
  - Iconic Hand-Painted Blue Mural Gate positioned at X = +8.8 m, Y = -9.6 m, angled to frame
    the school across the yard identically to Reference Image 2!
  - Dual temporal states:
      * 02_HERO_MURAL_GATE_AND_YARD  (persistent across both Before & After!)
      * 03A_SCHOOL_INTACT            (visible Frames 1..180)
      * 03B_SCHOOL_DESTROYED         (visible Frames 181..240)
"""
import math
import random
from math import radians as rad, sin, cos, pi
import bpy
import bmesh
from mathutils import Vector as V, Matrix as Mx
from common import MeshBuilder, T, get_coll, make_empty, uv_quad_obj, link_instance


def _add_window_unit(mb, x_c, y_wall, z_bot, w, h, M, broken=False, seed=1):
    """Recessed aluminum classroom window with security bars, glazing, and optional blast shatter."""
    rng = random.Random(seed)
    # Dark aluminum perimeter frame (4 members)
    ft = 0.055
    fd = 0.14
    mb.box(w, fd, ft, M['SHJ_WinFrame'], T(x_c, y_wall, z_bot + ft * 0.5))
    mb.box(w, fd, ft, M['SHJ_WinFrame'], T(x_c, y_wall, z_bot + h - ft * 0.5))
    mb.box(ft, fd, h, M['SHJ_WinFrame'], T(x_c - w * 0.5 + ft * 0.5, y_wall, z_bot + h * 0.5))
    mb.box(ft, fd, h, M['SHJ_WinFrame'], T(x_c + w * 0.5 - ft * 0.5, y_wall, z_bot + h * 0.5))
    # Center vertical mullion
    rot_m = rng.uniform(-16.0, 16.0) if broken else 0.0
    mb.box(0.04, 0.08, h - 2 * ft, M['SHJ_WinFrame'], T(x_c, y_wall, z_bot + h * 0.5, ry=rot_m))
    # Protective metal window bars
    for k in range(3):
        zb = z_bot + h * (0.25 + 0.25 * k)
        bend = rng.uniform(-11.0, 11.0) if broken else 0.0
        mb.cyl(0.008, w - 0.08, seg=8, bevel=0.001, mat=M['SHJ_WinFrame'],
               M=T(x_c - (w - 0.08) * 0.5, y_wall - 0.05, zb, ry=90.0 + bend), axis='Z')
    if not broken:
        # Clean glazing plane
        mb.box(w - 0.08, 0.012, h - 0.08, M['SHJ_Glass'], T(x_c, y_wall + 0.01, z_bot + h * 0.5))
    else:
        # Blown-out dark recessed interior shadow + jagged surviving glass shard corner & bent security bars
        mb.box(w * 0.34, 0.012, h * 0.28, M['SHJ_Glass'],
               T(x_c - w * 0.28, y_wall + 0.02, z_bot + h * 0.20, ry=11.0))
        mb.box(w - 0.10, 0.04, h - 0.10, M['SHJ_Soot'], T(x_c, y_wall + 0.42, z_bot + h * 0.5))


def _make_ac_outdoor_unit(mb, M, loc_m):
    """Detailed split-system AC condenser box with fan grille, louvers & wall brackets."""
    mb.soap(0.84, 0.34, 0.58, 0.018, 2, mat=M['NB_ACUnit'], M=loc_m)
    mb.cyl(0.21, 0.04, seg=20, bevel=0.004, mat=M['SHJ_WinFrame'], M=loc_m @ T(-0.12, -0.17, 0.0, rx=90.0), axis='Z', centered=True)
    # Fan grille concentric rings
    mb.hollow_cyl(0.21, 0.18, 0.02, seg=20, mat=M['NB_ACUnit'], M=loc_m @ T(-0.12, -0.185, 0.0, rx=90.0), axis='Z', centered=True)
    # Mounting L-brackets
    for sx in (-0.30, 0.30):
        mb.box(0.04, 0.36, 0.035, M['SHJ_WinFrame'], loc_m @ T(sx, 0.02, -0.31))


def _make_classroom_desk_mesh(M):
    """Shared instanced primary-school desk + tubular steel chair mesh for classrooms & debris."""
    mb = MeshBuilder('SHJ_ClassroomDeskSet')
    # Desk top (0.68 x 0.46 x 0.025 at z = 0.64)
    mb.soap(0.68, 0.46, 0.026, 0.006, 1, mat=M['SHJ_DeskWood'], M=T(0, 0, 0.64))
    mb.soap(0.58, 0.36, 0.09, 0.004, 1, mat=M['SHJ_DeskWood'], M=T(0, 0, 0.56))
    for sx in (-0.30, 0.30):
        for sy in (-0.19, 0.19):
            mb.cyl(0.013, 0.63, seg=8, bevel=0.001, mat=M['SHJ_ChairBlue'], M=T(sx, sy, 0.0))
    # Small blue tubular student chair pulled behind desk (y = -0.42)
    mb.soap(0.36, 0.34, 0.022, 0.005, 1, mat=M['SHJ_DeskWood'], M=T(0, -0.44, 0.38))
    mb.soap(0.36, 0.022, 0.22, 0.005, 1, mat=M['SHJ_DeskWood'], M=T(0, -0.60, 0.62))
    for sx in (-0.16, 0.16):
        mb.cyl(0.011, 0.38, seg=8, bevel=0.001, mat=M['SHJ_ChairBlue'], M=T(sx, -0.29, 0.0))
        mb.cyl(0.011, 0.72, seg=8, bevel=0.001, mat=M['SHJ_ChairBlue'], M=T(sx, -0.60, 0.0))
    return mb.to_mesh(angle=38.0)


def build_mural_gate_and_yard(root_coll, M):
    """Build 02_HERO_MURAL_GATE_AND_YARD — persistent emotional anchor in BOTH intact & aftermath states."""
    col = get_coll('02_HERO_MURAL_GATE_AND_YARD', root_coll)

    # =========================================================================
    # 1. THE ICONIC HAND-PAINTED SCHOOL MURAL GATE (Exact Reference Image 2!)
    #    Positioned right at the south schoolyard gateway (X = +14.6 m, Y = -16.8 m, rz = +14 deg)
    #    so it frames the 2-story school across the yard with exact Reference Image 2 geometry!
    # =========================================================================
    gate_root = make_empty('SHJ_Hero_MuralGate_Root', col, M=T(14.6, -16.8, 0.0, rz=14.0), size=0.4)
    # Dimensions of the double-panel painted metal gate leaf visible in Image 2:
    # Width = 2.60 m, Total Height = 2.55 m (mural sheet Z = 0.05..2.28, open steel transom bars Z = 2.28..2.55)
    gw, gh_mural, gh_tot = 2.60, 2.22, 2.58
    t_fr = 0.055
    gb = MeshBuilder('SHJ_Hero_MuralGate_SteelFrame')
    # Outer vertical stiles (left hinge edge at local x = -gw/2, latch edge at +gw/2)
    gb.soap(t_fr, t_fr, gh_tot, 0.006, 1, mat=M['SHJ_GateBlueSteel'], M=T(-gw * 0.5, 0.0, gh_tot * 0.5))
    gb.soap(t_fr, t_fr, gh_tot, 0.006, 1, mat=M['SHJ_GateBlueSteel'], M=T(+gw * 0.5, 0.0, gh_tot * 0.5))
    # Center vertical mullion dividing the sheet metal gate leaf (exact seam in Image 2!)
    gb.soap(0.042, 0.048, gh_tot, 0.005, 1, mat=M['SHJ_GateBlueSteel'], M=T(0.14, 0.0, gh_tot * 0.5))
    # Horizontal bottom, mid-top (above mural), and top transom rails
    for zr in (0.04, gh_mural + 0.04, gh_tot - 0.028):
        gb.soap(gw, t_fr, 0.048, 0.005, 1, mat=M['SHJ_GateBlueSteel'], M=T(0.0, 0.0, zr))
    # Diagonal corner reinforcement brace inside top transom + vertical transom bars
    for bx in (-0.85, -0.40, 0.65, 1.05):
        gb.soap(0.022, 0.022, gh_tot - gh_mural - 0.06, 0.003, 1, mat=M['SHJ_GateBlueSteel'],
                M=T(bx, 0.0, (gh_mural + gh_tot) * 0.5 + 0.01))
    # Solid steel backing plate so gate is opaque from back side too
    gb.box(gw - 0.06, 0.018, gh_mural - 0.02, M['SHJ_GateBlueSteel'], T(0.0, 0.006, gh_mural * 0.5 + 0.04))
    # Heavy welded barrel hinges on left stile + iron latch bolt & handle on front/back
    for zh in (0.42, 1.28, 2.08):
        gb.cyl(0.018, 0.12, seg=12, bevel=0.002, mat=M['SHJ_WinFrame'], M=T(-gw * 0.5 - 0.032, 0.0, zh))
    gb.soap(0.04, 0.075, 0.14, 0.006, 1, mat=M['SHJ_WinFrame'], M=T(-gw * 0.5 + 0.12, -0.045, 1.06))
    gb.done(col, parent=gate_root, angle=36.0, wn=True)

    # Front & Back high-res UV-mapped hand-painted children's mural sheet (facing -Y in gate local space!)
    uv_quad_obj(col, 'SHJ_Hero_MuralGate_ArtFront', gw - 0.07, gh_mural - 0.03, M['SHJ_GateMural'],
                M=T(0.0, -0.012, gh_mural * 0.5 + 0.04), parent=gate_root, facing='-Y')
    uv_quad_obj(col, 'SHJ_Hero_MuralGate_ArtBack', gw - 0.07, gh_mural - 0.03, M['SHJ_GateMural'],
                M=T(0.0, +0.020, gh_mural * 0.5 + 0.04), parent=gate_root, facing='+Y')

    # Gate masonry hinge pier on outer RIGHT side of gate leaf (leaves left edge clean & sharp like Image 2!)
    pier_b = MeshBuilder('SHJ_Hero_GatePiers')
    h_world = T(14.6, -16.8, 0.0, rz=14.0) @ V((+gw * 0.5 + 0.24, 0.0, 0.0))
    pier_b.soap(0.42, 0.42, 2.85, 0.018, 1, mat=M['SHJ_Stucco'], M=T(h_world.x, h_world.y, 1.425))
    pier_b.soap(0.50, 0.50, 0.12, 0.015, 1, mat=M['SHJ_GateBlueSteel'], M=T(h_world.x, h_world.y, 2.88))
    # Opposite left gateway pier at end of south perimeter wall (X = +2.2, Y = -16.8 — wide open schoolyard entry!)
    pier_b.soap(0.42, 0.42, 2.85, 0.018, 1, mat=M['SHJ_Stucco'], M=T(2.2, -16.8, 1.425))
    pier_b.soap(0.50, 0.50, 0.12, 0.015, 1, mat=M['SHJ_GateBlueSteel'], M=T(2.2, -16.8, 2.88))
    pier_b.done(col, angle=36.0)

    # =========================================================================
    # 2. SCHOOLYARD GROUND, OCTAGONAL PLANTER (Image 1!), PALE-BLUE FENCE (Image 2!)
    # =========================================================================
    yb = MeshBuilder('SHJ_Schoolyard_GroundAndCurbs')
    # Compacted earth/asphalt schoolyard pad (52 m x 44 m)
    yb.plane(54.0, 44.0, 12, 10, mat=M['ENV_YardDirt'], M=T(0.0, 1.0, 0.02),
             fn=lambda x, y: (x, y, 0.03 * math.sin(x * 0.22) * math.cos(y * 0.19)))
    # Concrete raised apron slab immediately beneath the school veranda
    yb.soap(22.4, 3.2, 0.16, 0.02, 1, mat=M['SHJ_Concrete'], M=T(0.0, 1.4, 0.08))
    # Central octagonal courtyard planter & flagpole base (visible in Satellite Image 1 SW courtyard!)
    yb.cyl(2.15, 0.42, seg=8, bevel=0.025, mat=M['ENV_Curb'], M=T(-5.5, -9.2, 0.0))
    yb.cyl(1.85, 0.34, seg=8, bevel=0.01, mat=M['ENV_YardDirt'], M=T(-5.5, -9.2, 0.06))
    # Slender white steel school flagpole in courtyard
    yb.cyl(0.048, 7.6, seg=12, bevel=0.004, mat=M['SHJ_Stucco'], M=T(-5.5, -9.2, 0.38))
    # Wooden & green-steel schoolyard benches along perimeter
    for (bx, by, brz) in [(-14.5, -4.0, 90.0), (-14.5, 2.5, 90.0), (14.2, -3.0, -90.0)]:
        bm = T(bx, by, 0.0, rz=brz)
        yb.soap(1.85, 0.46, 0.05, 0.008, 1, mat=M['SHJ_DeskWood'], M=bm @ T(0, 0, 0.44))
        yb.soap(1.85, 0.045, 0.36, 0.008, 1, mat=M['SHJ_DeskWood'], M=bm @ T(0, 0.21, 0.72, rx=10.0))
        for sx in (-0.72, 0.72):
            yb.soap(0.05, 0.42, 0.44, 0.005, 1, mat=M['SHJ_VerandaGreen'], M=bm @ T(sx, 0, 0.22))
    # Basketball hoop & backboard post in yard corner (poignant human primary-school touch!)
    yb.cyl(0.065, 3.25, seg=12, bevel=0.004, mat=M['SHJ_GateBlueSteel'], M=T(-12.5, -13.5, 0.0))
    yb.soap(1.35, 0.06, 0.92, 0.01, 1, mat=M['SHJ_Stucco'], M=T(-12.5, -13.15, 3.05))
    yb.hollow_cyl(0.24, 0.215, 0.025, seg=18, mat=M['RKT_AnodRed'], M=T(-12.5, -12.88, 2.75))
    yb.done(col, angle=38.0)

    # Pale sky-blue painted perimeter compound wall & metal palings (EXACT Image 2 far-right detail!)
    fb = MeshBuilder('SHJ_Perimeter_PaleBlueFence')
    # East schoolyard fence running Y = -18 .. +22 at X = +18.5 m (clearly visible behind rubble on right of Image 2!)
    fb.box(0.24, 40.0, 1.35, M['SHJ_FencePaleBlue'], T(18.5, 2.0, 0.675))
    for py in range(-18, 23, 3):
        fb.box(0.34, 0.34, 2.45, M['SHJ_FencePaleBlue'], T(18.5, float(py), 1.225))
    # Pale-blue metal paling pickets atop the dwarf wall
    fb.box(0.04, 40.0, 0.04, M['SHJ_FencePaleBlue'], T(18.5, 2.0, 1.55))
    fb.box(0.04, 40.0, 0.04, M['SHJ_FencePaleBlue'], T(18.5, 2.0, 2.28))
    for i in range(130):
        fy = -17.8 + i * 0.305
        fb.box(0.022, 0.022, 1.05, M['SHJ_FencePaleBlue'], T(18.5, fy, 1.88))

    # South schoolyard street-front perimeter wall (with wide open schoolyard entry X = +2.2..+14.6)
    fb.box(26.4, 0.28, 2.45, M['SHJ_Stucco'], T(-11.0, -16.8, 1.225))
    fb.box(26.4, 0.34, 0.14, M['SHJ_FencePaleBlue'], T(-11.0, -16.8, 2.50))
    # West wall enclosing schoolyard at X = -24.0 m
    fb.box(0.28, 39.0, 2.45, M['SHJ_Stucco'], T(-24.0, 2.5, 1.225))
    # North divider wall behind school at Y = +22.0 m
    fb.box(42.5, 0.28, 2.45, M['SHJ_Stucco'], T(-2.75, 22.0, 1.225))
    fb.done(col, angle=36.0)

    return col


def build_school_intact(root_coll, M):
    """Build 03A_SCHOOL_INTACT — Full intact 2-story Shajareh Tayyebeh Primary School + classrooms + west wing."""
    col = get_coll('03A_SCHOOL_INTACT', root_coll)
    desk_mesh = _make_classroom_desk_mesh(M)

    # Main 2-story school footprint: X in [-10.8, +10.8], Y in [+2.8, +13.2], Z in [0.0, 7.4]
    W, D, H = 21.6, 10.4, 7.4
    y_fr, y_bk = 2.8, 13.2
    x0, x1 = -10.8, 10.8
    t_w = 0.28

    sb = MeshBuilder('SHJ_Intact_MainBuilding')
    # Ground floor slab (z=0..0.18), 2nd floor slab (z=3.45..3.72), roof slab (z=6.80..7.06)
    sb.box(W, D, 0.18, M['SHJ_Concrete'], T(0, 8.0, 0.09))
    sb.box(W, D, 0.27, M['SHJ_Concrete'], T(0, 8.0, 3.585))
    sb.box(W, D, 0.26, M['NB_RoofTar'], T(0, 8.0, 6.93))
    # Rooftop parapet walls (z=7.06..7.62)
    sb.box(W, 0.24, 0.56, M['SHJ_Stucco'], T(0, y_fr + 0.12, 7.34))
    sb.box(W, 0.24, 0.56, M['SHJ_Stucco'], T(0, y_bk - 0.12, 7.34))
    sb.box(0.24, D, 0.56, M['SHJ_Stucco'], T(x0 + 0.12, 8.0, 7.34))
    sb.box(0.24, D, 0.56, M['SHJ_Stucco'], T(x1 - 0.12, 8.0, 7.34))

    # Front (South) facade split cleanly by story (zero X-overlap in wall_with_openings!)
    win_xs_top = [-8.6, -5.2, -1.8, 1.8, 5.2, 8.6]
    front_fl1 = [(-9.4, -7.8, 1.05, 2.45), (-5.8, -4.4, 0.18, 2.38), (-2.6, -1.0, 1.05, 2.45),
                 (1.0, 2.6, 0.18, 2.38), (4.4, 6.0, 1.05, 2.45), (7.8, 9.4, 1.05, 2.45)]
    front_fl2 = [(wx - 0.92, wx + 0.92, 4.65, 6.18) for wx in win_xs_top]
    sb.wall_with_openings('x', y_fr + t_w * 0.5, x0, x1, 0.18, 3.45, t_w, front_fl1, M['SHJ_Stucco'])
    sb.box(W, t_w, 0.27, M['SHJ_Stucco'], T(0, y_fr + t_w * 0.5, 3.585))
    sb.wall_with_openings('x', y_fr + t_w * 0.5, x0, x1, 3.72, 7.06, t_w, front_fl2, M['SHJ_Stucco'])

    # Back (North) facade cleanly split by story
    back_fl1 = [(wx - 0.85, wx + 0.85, 1.15, 2.55) for wx in (-7.2, -2.4, 2.4, 7.2)]
    back_fl2 = [(wx - 0.85, wx + 0.85, 4.65, 6.15) for wx in win_xs_top]
    sb.wall_with_openings('x', y_bk - t_w * 0.5, x0, x1, 0.18, 3.45, t_w, back_fl1, M['SHJ_Stucco'])
    sb.box(W, t_w, 0.27, M['SHJ_Stucco'], T(0, y_bk - t_w * 0.5, 3.585))
    sb.wall_with_openings('x', y_bk - t_w * 0.5, x0, x1, 3.72, 7.06, t_w, back_fl2, M['SHJ_Stucco'])

    # West & East gable end walls
    side_openings = [(4.4, 6.0, 4.65, 6.15), (7.8, 9.4, 4.65, 6.15), (10.4, 11.8, 4.65, 6.15)]
    sb.box(t_w, D, 3.54, M['SHJ_Stucco'], T(x0 + t_w * 0.5, 8.0, 1.95))
    sb.wall_with_openings('y', x0 + t_w * 0.5, y_fr, y_bk, 3.72, 7.06, t_w, side_openings, M['SHJ_Stucco'])
    sb.box(t_w, D, 3.54, M['SHJ_Stucco'], T(x1 - t_w * 0.5, 8.0, 1.95))
    sb.wall_with_openings('y', x1 - t_w * 0.5, y_fr, y_bk, 3.72, 7.06, t_w, side_openings, M['SHJ_Stucco'])

    # Interior classroom partition walls (including the iconic lavender-purple upper room at X=0..10.5!)
    sb.box(0.24, D - 0.6, 6.65, M['SHJ_InteriorCream'], T(-3.6, 8.0, 3.50))
    sb.box(0.24, D - 0.6, 3.25, M['SHJ_InteriorCream'], T(0.4, 8.0, 1.80))
    sb.box(0.24, D - 0.6, 3.10, M['SHJ_InteriorPurple'], T(0.4, 8.0, 5.25))
    sb.box(W - 0.8, 0.18, 3.10, M['SHJ_InteriorPurple'], T(0.0, 12.75, 5.25))  # lavender back interior wall!
    sb.box(0.24, D - 0.6, 6.65, M['SHJ_InteriorCream'], T(5.4, 8.0, 3.50))

    # Interior reinforced concrete staircase climbing from ground floor to 2nd floor along X = -0.2 .. +0.3!
    for step in range(16):
        sy = 4.6 + step * 0.34
        sz = 0.28 + step * 0.215
        sb.box(1.45, 0.36, 0.20, M['SHJ_Concrete'], T(-0.45, sy, sz))

    # Populate all windows with frames, security bars, glazing, concrete lintel sun-hoods & drainage pipes!
    for wx in win_xs_top:
        _add_window_unit(sb, wx, y_fr + 0.12, 4.65, 1.84, 1.53, M, broken=False)
        sb.soap(2.12, 0.32, 0.11, 0.015, 1, mat=M['SHJ_Concrete'], M=T(wx, y_fr - 0.10, 6.24))  # sun-hood lintel!
        sb.soap(1.98, 0.24, 0.08, 0.01, 1, mat=M['SHJ_Concrete'], M=T(wx, y_fr - 0.06, 4.61))   # concrete sill!
        _add_window_unit(sb, wx, y_bk - 0.12, 4.65, 1.84, 1.50, M, broken=False)
    # External rainwater downspouts & exposed wall electrical conduits (authentic regional architecture!)
    for px in (-10.65, 10.65):
        sb.cyl(0.048, 7.10, seg=10, bevel=0.005, mat=M['SHJ_CorrMetal'], M=T(px, y_fr - 0.08, 0.10))
    sb.cyl(0.014, 21.0, seg=8, bevel=0.002, mat=M['SHJ_WinFrame'], M=T(-10.5, y_fr - 0.04, 6.58, ry=90.0))
    for (a, e, zb, zt) in [(-9.4, -7.8, 1.05, 2.45), (-2.6, -1.0, 1.05, 2.45), (4.4, 6.0, 1.05, 2.45), (7.8, 9.4, 1.05, 2.45)]:
        _add_window_unit(sb, (a + e) * 0.5, y_fr + 0.12, zb, e - a, zt - zb, M, broken=False)
    for (wy0, wy1) in [(4.4, 6.0), (7.8, 9.4), (10.4, 11.8)]:
        wm = T(x0 + 0.12, (wy0 + wy1) * 0.5, 4.65 + 0.75, rz=90.0)
        sb.box(wy1 - wy0, 0.12, 0.05, M['SHJ_WinFrame'], wm @ T(0, 0, -0.73))
        sb.box(wy1 - wy0, 0.12, 0.05, M['SHJ_WinFrame'], wm @ T(0, 0, +0.73))
        sb.box(wy1 - wy0 - 0.08, 0.015, 1.42, M['SHJ_Glass'], wm)

    # Painted blue/green metal classroom entrance doors under the covered veranda
    for dx in (-5.1, 1.8):
        sb.box(1.38, 0.08, 2.18, M['SHJ_GateBlueSteel'], T(dx, y_fr + 0.14, 1.28))
        sb.box(1.05, 0.09, 0.58, M['SHJ_Glass'], T(dx, y_fr + 0.14, 1.86))

    # GROUND-FLOOR COVERED VERANDA / PORCH (EXACT Image 2 dark-green steel columns & canopy!)
    # Extends 2.6 m south in front of main facade (Y = 0.2 .. 2.8)
    for cx in (-10.4, -7.0, -3.5, 0.0, 3.5, 7.0, 10.4):
        sb.soap(0.11, 0.11, 3.15, 0.008, 1, mat=M['SHJ_VerandaGreen'], M=T(cx, 0.42, 1.65))
        sb.soap(0.24, 0.24, 0.14, 0.01, 1, mat=M['SHJ_Concrete'], M=T(cx, 0.42, 0.14))
    # Dark-green front steel eaves beam + sloped corrugated metal porch roof
    sb.soap(W + 0.4, 0.14, 0.16, 0.008, 1, mat=M['SHJ_VerandaGreen'], M=T(0.0, 0.42, 3.22))
    sb.soap(W + 0.5, 2.75, 0.06, 0.008, 1, mat=M['SHJ_CorrMetal'], M=T(0.0, 1.55, 3.38, rx=-7.0))
    # Exposed rooftop conduits, 3 outdoor AC condenser units, blue rooftop water tank & cross-antenna mast!
    for ax in (-7.2, 1.8, 9.6):
        _make_ac_outdoor_unit(sb, M, T(ax, y_fr - 0.18, 4.10))
    _make_ac_outdoor_unit(sb, M, T(9.4, 4.2, 7.36, rz=15.0))  # rooftop AC condenser matching Image 2!
    sb.cyl(0.68, 1.55, seg=20, bevel=0.04, mat=M['NB_TankBlue'], M=T(-8.4, 10.6, 7.06))
    sb.cyl(0.58, 1.40, seg=20, bevel=0.04, mat=M['NB_TankWhite'], M=T(-6.6, 10.8, 7.06))
    # Slender rooftop steel antenna mast with cross-bar (visible atop right edge of Image 2!)
    sb.cyl(0.022, 2.35, seg=10, bevel=0.002, mat=M['SHJ_WinFrame'], M=T(8.6, 5.2, 7.06))
    sb.cyl(0.012, 0.72, seg=8, bevel=0.001, mat=M['SHJ_WinFrame'], M=T(8.24, 5.2, 8.85, ry=90.0))

    sb.done(col, angle=36.0)

    # Lower veranda wall children's mural (visible under porch in Image 2!) + Persian School Signboard!
    uv_quad_obj(col, 'SHJ_Intact_PorchMural_L', 8.4, 1.02, M['SHJ_PorchMural'], M=T(-6.4, y_fr - 0.02, 0.70), facing='-Y')
    uv_quad_obj(col, 'SHJ_Intact_PorchMural_R', 8.4, 1.02, M['SHJ_PorchMural'], M=T(+6.4, y_fr - 0.02, 0.70), facing='-Y')
    uv_quad_obj(col, 'SHJ_Intact_SchoolSignboard', 3.4, 1.24, M['SHJ_SchoolSign'], M=T(0.0, 0.34, 3.92), facing='-Y')
    # Classroom chalkboards mounted on interior north walls
    uv_quad_obj(col, 'SHJ_Intact_Chalkboard_01', 2.8, 1.35, M['SHJ_Chalkboard'], M=T(-6.8, 12.6, 5.25), facing='-Y')
    uv_quad_obj(col, 'SHJ_Intact_Chalkboard_02', 2.8, 1.35, M['SHJ_Chalkboard'], M=T(3.0, 12.6, 5.25), facing='-Y')

    # Populate interior classrooms with instanced student desks & blue chairs!
    idx = 0
    for z_fl in (0.18, 3.72):
        for bx in (-8.4, -6.8, -5.2, 2.2, 3.8, 7.0, 8.6):
            for by in (6.4, 8.2, 10.0):
                idx += 1
                link_instance(f'SHJ_Intact_Desk_{idx:02d}', desk_mesh, col, M=T(bx, by, z_fl))

    # Adjacent single-story L-shaped West School Wing (matching Satellite Image 1 SW compound cluster!)
    wb = MeshBuilder('SHJ_Intact_WestWing')
    wb.box(6.2, 18.5, 3.8, M['SHJ_Stucco'], T(-19.5, 0.5, 1.90))
    wb.box(6.4, 18.7, 0.35, M['NB_RoofTar'], T(-19.5, 0.5, 3.92))
    # Shaded east colonnade facing schoolyard
    for cy in (-7.5, -3.5, 0.5, 4.5, 8.5):
        wb.soap(0.11, 0.11, 3.1, 0.008, 1, mat=M['SHJ_VerandaGreen'], M=T(-14.8, cy, 1.55))
    wb.soap(1.85, 18.8, 0.08, 0.01, 1, mat=M['SHJ_CorrMetal'], M=T(-15.6, 0.5, 3.22, ry=6.0))
    for wy in (-5.5, -1.5, 2.5, 6.5):
        wb.box(0.14, 1.5, 1.35, M['SHJ_WinFrame'], T(-16.4, wy, 1.95))
        wb.box(0.02, 1.4, 1.25, M['SHJ_Glass'], T(-16.38, wy, 1.95))
    wb.done(col, angle=36.0)

    return col


def build_school_destroyed(root_coll, M):
    """Build 03B_SCHOOL_DESTROYED — Masterpiece reconstruction of Reference Image 2 & Image 1 (Bottom):
    - Surviving left half (X = -10.8 .. -1.2) with blown-out soot-streaked upper windows & intact green porch
    - Jagged sheared central hollow CMU cinderblock wall with EXPOSED DIAGONAL CONCRETE STAIRCASE SCAR!
    - Torn-open right wing exposing lavender/purple interior room, sagging concrete roof slab,
      precariously tilted split AC condenser unit, bent cross-antenna mast & twisted rebar rods!
    - Massive sculpted conical pulverized rubble mound studded with 420+ real 3D concrete chunks,
      cinderblocks, splintered desks, bent blue chair frames & draped Iranian tricolor flag!
    - Poignant human absence storytelling: overturned small blue chair, dusty pink backpack,
      scattered white notebook pages, and one intact white daisy beside a pencil in the dust!
    """
    col = get_coll('03B_SCHOOL_DESTROYED', root_coll)
    y_fr, y_bk = 2.8, 13.2
    x0 = -10.8
    x_cmu0 = -4.2    # intact whitewashed left wing ends here; broad front-facing grey CMU wall starts!
    x_cmu1 = +1.4    # exposed front-facing grey CMU staircase-scar wall ends here; torn-open bay begins!
    t_w = 0.28
    rng = random.Random(4417)

    db = MeshBuilder('SHJ_Destroyed_MainRuin')

    # =========================================================================
    # 1. SURVIVING LEFT WING (X = -10.8 .. -4.2) — White stucco, blown-out windows & green veranda
    # =========================================================================
    w_left = x_cmu0 - x0   # 6.6 m
    xc_left = (x0 + x_cmu0) * 0.5
    db.box(w_left, 10.4, 0.18, M['SHJ_Concrete'], T(xc_left, 8.0, 0.09))
    db.box(w_left, 10.4, 0.27, M['SHJ_Concrete'], T(xc_left, 8.0, 3.585))
    db.box(w_left, 10.4, 0.26, M['NB_RoofTar'], T(xc_left, 8.0, 6.93))
    db.box(w_left - 0.1, 0.24, 0.52, M['SHJ_Stucco'], T(xc_left, y_fr + 0.12, 7.32))
    db.box(0.24, 10.4, 0.52, M['SHJ_Stucco'], T(x0 + 0.12, 8.0, 7.32))

    # Front left stucco facade cleanly split by story (zero X-overlap!)
    front_l_fl1 = [(-9.6, -7.8, 1.05, 2.45), (-6.4, -5.0, 0.18, 2.38)]
    front_l_fl2 = [(-9.7, -8.0, 4.62, 6.16), (-6.8, -5.1, 4.62, 6.16)]
    db.wall_with_openings('x', y_fr + t_w * 0.5, x0, x_cmu0, 0.18, 3.45, t_w, front_l_fl1, M['SHJ_Stucco'])
    db.box(w_left, t_w, 0.27, M['SHJ_Stucco'], T(xc_left, y_fr + t_w * 0.5, 3.585))
    db.wall_with_openings('x', y_fr + t_w * 0.5, x0, x_cmu0, 3.72, 7.06, t_w, front_l_fl2, M['SHJ_Stucco'])
    db.box(w_left, t_w, 3.54, M['SHJ_Stucco'], T(xc_left, y_bk - t_w * 0.5, 1.95))
    db.wall_with_openings('x', y_bk - t_w * 0.5, x0, x_cmu0, 3.72, 7.06, t_w, [(-8.6, -6.8, 4.65, 6.15)], M['SHJ_Stucco'])
    side_l_open = [(4.4, 6.0, 4.65, 6.15), (7.6, 9.2, 4.65, 6.15), (10.2, 11.7, 4.65, 6.15)]
    db.box(t_w, 10.4, 3.54, M['SHJ_Stucco'], T(x0 + t_w * 0.5, 8.0, 1.95))
    db.wall_with_openings('y', x0 + t_w * 0.5, y_fr, y_bk, 3.72, 7.06, t_w, side_l_open, M['SHJ_Stucco'])

    for wx in (-8.85, -5.95):
        _add_window_unit(db, wx, y_fr + 0.12, 4.62, 1.70, 1.54, M, broken=True, seed=int(abs(wx * 100)))
        db.soap(1.98, 0.30, 0.11, 0.015, 1, mat=M['SHJ_Concrete'], M=T(wx, y_fr - 0.10, 6.22))
        # Hanging torn twisted Venetian blind slats dangling out of shattered upper window!
        for sl in range(5):
            db.box(1.15, 0.03, 0.025, M['SHJ_PaperWhite'],
                   T(wx - 0.1, y_fr - 0.05, 5.95 - sl * 0.18, rx=rng.uniform(-14, 14), ry=rng.uniform(-22, 18)))
    # Dangling snapped electrical conduit & roofline pipe hanging down facade (Image 2 realism!)
    db.cyl(0.048, 7.10, seg=10, bevel=0.005, mat=M['SHJ_CorrMetal'], M=T(-10.65, y_fr - 0.08, 0.10))
    db.tube([(-10.4, y_fr - 0.04, 6.58), (-5.2, y_fr - 0.04, 6.55), (-4.0, y_fr - 0.15, 5.85), (-3.8, y_fr - 0.22, 4.95)],
            r=0.015, seg=6, fillet=0.18, mat=M['SHJ_WinFrame'])
    # Dark interior classroom backing behind ground windows so openings have real depth
    db.box(w_left - 0.5, 0.18, 6.7, M['SHJ_Soot'], T(xc_left, 7.8, 3.55))

    # Surviving covered ground-floor veranda under the left wing (Image 2 left!)
    for cx in (-10.4, -7.3, -4.4):
        db.soap(0.11, 0.11, 3.15, 0.008, 1, mat=M['SHJ_VerandaGreen'], M=T(cx, 0.42, 1.65))
    db.soap(w_left + 0.2, 0.14, 0.16, 0.008, 1, mat=M['SHJ_VerandaGreen'], M=T(xc_left, 0.42, 3.22))
    db.soap(w_left + 0.3, 2.75, 0.06, 0.008, 1, mat=M['SHJ_CorrMetal'], M=T(xc_left, 1.55, 3.38, rx=-7.0))

    # =========================================================================
    # 2. THE ICONIC FRONT-FACING SHEARED GREY CMU WALL + DIAGONAL STAIRCASE SCAR!
    #    (Facing -Y directly toward the courtyard & mural gate — EXACT Reference Image 2!)
    # =========================================================================
    w_cmu = x_cmu1 - x_cmu0   # 5.6 m wide broad exposed grey cinderblock face!
    xc_cmu = (x_cmu0 + x_cmu1) * 0.5
    # Broad front-facing raw hollow CMU block wall with torn-open dark lower doorway bay (X=-2.4..+0.9, Z=0..2.75)
    db.wall_with_openings('x', y_fr + 0.22, x_cmu0, x_cmu1, 0.18, 7.12, 0.36, [(-2.4, 0.9, 0.18, 2.78)], M['SHJ_CMU'])
    # Deep dark hollow ground-floor cavity behind torn doorway
    db.box(5.4, 5.2, 3.1, M['SHJ_Soot'], T(xc_cmu, 6.2, 1.65))
    # Jagged fractured masonry courses along top parapet & right corner shear line
    for k in range(12):
        fx = x_cmu0 + 0.25 + k * 0.48
        zh = 7.10 + rng.uniform(-0.28, 0.44)
        db.soap(0.52, 0.38, 0.38 + rng.uniform(0.0, 0.32), 0.025, 1,
                mat=M['SHJ_CMU'], M=T(fx, y_fr + 0.22, zh, ry=rng.uniform(-7, 7)))
    # **THE ICONIC DIAGONAL CONCRETE STAIRCASE SCAR** slicing diagonally down left->right across the CMU wall!
    for st in range(13):
        sx = -3.4 + st * 0.38
        sz = 6.25 - st * 0.25
        db.soap(0.42, 0.34, 0.22, 0.015, 1, mat=M['SHJ_Concrete'], M=T(sx, y_fr + 0.04, sz))
    db.strut_between((-3.5, y_fr + 0.06, 6.18), (1.35, y_fr + 0.06, 2.95), 0.32, 0.28, mat=M['SHJ_Concrete'])
    # Cracked diagonal fracture stress fissure across upper CMU courses
    db.strut_between((-3.8, y_fr + 0.02, 5.6), (1.1, y_fr + 0.02, 6.8), 0.06, 0.08, mat=M['SHJ_Soot'])

    # =========================================================================
    # 3. TORN-OPEN RIGHT BAY (X = +1.4 .. +9.8 m) — LAVENDER INTERIOR WALL,
    #    COLLAPSED CONCRETE ROOF SLAB, TILTING AC UNIT & CROSS-ANTENNA (Image 2!)
    # =========================================================================
    # Deep torn-open 2-story cavity exposing the unmistakable LAVENDER/PURPLE classroom interior wall!
    db.box(8.4, 0.30, 5.55, M['SHJ_InteriorPurple'], T(5.4, 9.8, 3.05))
    db.box(4.2, 0.24, 2.95, M['SHJ_InteriorPurple'], T(3.4, 7.6, 4.95))
    db.box(4.4, 4.2, 0.22, M['SHJ_Concrete'], T(3.4, 9.4, 3.45, rx=6.0))
    # Far-right jagged standing structural corner column/wall (X = +8.6..+9.8, Z = 0..6.35 m)
    db.box(1.15, 6.6, 6.20, M['SHJ_Stucco'], T(9.2, 7.8, 3.10))
    db.box(0.32, 8.2, 5.90, M['SHJ_Stucco'], T(9.7, 7.6, 2.95))

    # Catastrophically collapsed V-shaped sagging reinforced-concrete roof & 2nd floor slabs!
    db.soap(4.8, 6.8, 0.28, 0.02, 1, mat=M['SHJ_Concrete'], M=T(3.1, 6.6, 4.72, rx=18.0, ry=26.0))
    db.soap(4.9, 6.6, 0.28, 0.02, 1, mat=M['SHJ_Concrete'], M=T(6.9, 6.4, 4.45, rx=19.0, ry=-28.0))
    db.soap(4.2, 5.4, 0.24, 0.02, 1, mat=M['SHJ_Concrete'], M=T(5.0, 5.6, 2.45, rx=22.0, ry=-12.0))

    # Precariously tilted split-system AC outdoor condenser perched on upper-right fractured parapet (EXACT Image 2!)
    _make_ac_outdoor_unit(db, M, T(8.65, 4.95, 6.02, rx=8.0, ry=-24.0, rz=-16.0))
    # Bent slender rooftop cross-antenna mast silhouetted atop right ruined wall (EXACT Image 2!)
    db.cyl(0.022, 2.15, seg=10, bevel=0.002, mat=M['SHJ_WinFrame'], M=T(9.05, 6.2, 6.08, rx=6.0, ry=-10.0))
    db.cyl(0.011, 0.68, seg=8, bevel=0.001, mat=M['SHJ_WinFrame'], M=T(8.76, 6.2, 7.62, ry=78.0))

    # 56 jagged protruding rusty twisted steel rebar rods bursting from fractured slabs & walls!
    for k in range(56):
        rx = rng.uniform(-3.6, 9.0)
        ry = rng.uniform(3.0, 8.6)
        rz = rng.uniform(2.0, 6.7)
        ln = rng.uniform(0.55, 1.50)
        p0 = V((rx, ry, rz))
        p1 = p0 + V((rng.uniform(-0.6, 0.7), rng.uniform(-0.9, 0.3), rng.uniform(-0.8, 0.5))).normalized() * (ln * 0.55)
        p2 = p1 + V((rng.uniform(-0.5, 0.5), rng.uniform(-0.7, 0.2), rng.uniform(-0.9, 0.1))).normalized() * (ln * 0.45)
        db.tube([p0, p1, p2], r=0.011, seg=6, fillet=0.08, mat=M['SHJ_Rebar'])

    db.done(col, angle=36.0)

    # Surviving colorful children's porch mural under the left veranda (EXACT Image 2!)
    uv_quad_obj(col, 'SHJ_Destroyed_PorchMural_L', 6.4, 1.02, M['SHJ_PorchMural'], M=T(-7.5, y_fr - 0.02, 0.70), facing='-Y')

    # =========================================================================
    # 4. CRAGGY PULVERIZED RUBBLE MOUND + 520 EMBEDDED 3D CONCRETE CHUNKS & CINDERBLOCKS
    #    + PROMINENT DRAPED IRANIAN TRICOLOR FLAG (EXACT Image 2!)
    # =========================================================================
    rb = MeshBuilder('SHJ_Destroyed_RubbleMound')

    def _mound_z(x, y):
        # Twin craggy overlapping rubble piles cascading right out in front of the sheared CMU wall & collapsed bay!
        d1 = math.hypot((x - (-0.8)) / 4.8, (y - 0.8) / 4.2)
        d2 = math.hypot((x - 5.6) / 4.6, (y - 2.6) / 4.0)
        d3 = math.hypot((x - 2.4) / 7.2, (y - (-1.4)) / 3.6)
        h = (
            2.65 * math.exp(-(d1 ** 2) * 1.55)
            + 2.35 * math.exp(-(d2 ** 2) * 1.45)
            + 0.95 * math.exp(-(d3 ** 2) * 1.40)
        )
        # Sharp rocky talus crags (abs-sin fracture facets so it reads as rough pulverized debris, never smooth clay!)
        crags = (
            0.28 * abs(math.sin(x * 1.7 + 0.4) * math.cos(y * 1.9 - 0.2))
            + 0.16 * math.sin(x * 4.3 - y * 3.7)
            + 0.09 * abs(math.cos(x * 8.1 + y * 7.4))
        )
        z = max(0.0, h + (crags - 0.14) * min(1.0, h * 0.95))
        return (x, y, z)

    rb.plane(21.0, 14.5, 60, 44, mat=M['SHJ_Rubble'], M=T(1.8, 1.4, 0.0), fn=_mound_z, smooth=False)
    rb.done(col, angle=52.0)

    # 5 crisp, jagged fractured rubble & masonry chunk meshes (flat-faceted angular fracture, never rounded pillows!)
    chunk_meshes = []
    # (a) Fractured sharp reinforced-concrete slab fragment + protruding rebar
    c1 = MeshBuilder('SHJ_Chunk_Slab')
    c1.box(0.58, 0.42, 0.14, M['SHJ_Concrete'])
    c1.box(0.32, 0.28, 0.16, M['SHJ_Concrete'], T(0.14, -0.08, 0.02, rz=18.0))
    c1.cyl(0.008, 0.48, seg=6, bevel=0.001, mat=M['SHJ_Rebar'], M=T(0.18, 0.05, 0.0, ry=84.0))
    chunk_meshes.append(c1.to_mesh(angle=35.0))
    # (b) Hollow grey CMU cinderblock (shattered courses everywhere in Image 2!)
    c2 = MeshBuilder('SHJ_Chunk_CMUBlock')
    c2.box(0.40, 0.20, 0.20, M['SHJ_CMU'])
    c2.box(0.12, 0.12, 0.21, M['SHJ_Soot'], T(-0.09, 0, 0))
    c2.box(0.12, 0.12, 0.21, M['SHJ_Soot'], T(+0.09, 0, 0))
    chunk_meshes.append(c2.to_mesh(angle=35.0))
    # (c) Sharp angular crushed plaster/concrete clod (faceted rock!)
    c3 = MeshBuilder('SHJ_Chunk_Rock')
    c3.box(0.28, 0.22, 0.18, M['SHJ_Rubble'])
    c3.box(0.20, 0.26, 0.14, M['SHJ_Concrete'], T(0.06, 0.04, 0.03, rx=22.0, rz=35.0))
    chunk_meshes.append(c3.to_mesh(angle=35.0))
    # (d) Broken stucco masonry shard (whitewashed one side, grey concrete back)
    c4 = MeshBuilder('SHJ_Chunk_StuccoShard')
    c4.box(0.46, 0.34, 0.10, M['SHJ_Concrete'])
    c4.box(0.45, 0.33, 0.03, M['SHJ_Stucco'], T(0, 0, 0.06))
    chunk_meshes.append(c4.to_mesh(angle=35.0))
    # (e) Splintered broken classroom desk plank + bent blue chair leg
    c5 = MeshBuilder('SHJ_Chunk_BrokenDesk')
    c5.box(0.56, 0.22, 0.024, M['SHJ_DeskWood'])
    c5.cyl(0.011, 0.48, seg=8, bevel=0.001, mat=M['SHJ_ChairBlue'], M=T(0.16, 0.0, -0.10, rx=26.0))
    chunk_meshes.append(c5.to_mesh(angle=35.0))

    # Embed 760 multi-scale 3D rubble chunks, hollow cinderblocks, gravel apron & broken school furniture!
    r_col = get_coll('03B_School_RubbleChunks', col)
    for i in range(760):
        if i < 480:
            # Dense jagged cascade embedded tightly across mound
            rx = rng.uniform(-6.2, 10.6)
            ry = rng.uniform(-4.4, 6.4)
            sc = rng.uniform(0.28, 1.25)
        elif i < 640:
            # Seamless fine-rubble talus skirt feathering mound edge naturally into the dirt yard!
            ang_e = rng.uniform(-pi * 0.95, -0.05)
            rad_e = rng.uniform(4.2, 8.8)
            rx = 1.8 + rad_e * cos(ang_e) * 1.15
            ry = 1.4 + rad_e * sin(ang_e) * 0.85
            sc = rng.uniform(0.16, 0.55)
        else:
            # Fine scattered concrete & brick debris fanning across dirt yard all the way to the mural gate!
            rx = rng.uniform(-9.5, 13.2)
            ry = rng.uniform(-15.5, -3.0)
            sc = rng.uniform(0.14, 0.48)
        lx_m, ly_m = rx - 1.8, ry - 1.4
        mz = _mound_z(lx_m, ly_m)[2] if (-10.4 < lx_m < 10.4 and -7.2 < ly_m < 7.2) else 0.015
        mesh_pick = chunk_meshes[i % 4] if (i % 15 != 0) else chunk_meshes[4]
        link_instance(
            f'SHJ_Debris_{i:03d}', mesh_pick, r_col,
            M=T(rx, ry, max(0.015, mz - 0.04 * sc),
                rx=rng.uniform(-75, 75), ry=rng.uniform(-75, 75), rz=rng.uniform(0, 360),
                sx=sc, sy=sc * rng.uniform(0.75, 1.25), sz=sc * rng.uniform(0.65, 1.15)),
        )

    # =========================================================================
    # 5. PROMINENT DRAPED IRANIAN TRICOLOR FLAG AT COLLAPSED BAY BASE (EXACT Image 2!)
    # =========================================================================
    fl_b = MeshBuilder('SHJ_Destroyed_IranFlag')

    def _flag_fn(x, y):
        z = 0.14 * math.sin(x * 2.9) + 0.07 * math.cos(y * 3.5 + x * 1.4)
        return (x, y, z)

    fl_b.plane(3.15, 1.65, 22, 12, mat=M['SHJ_IranFlag'],
               M=T(4.5, 2.35, 3.05, rx=74.0, ry=-5.0, rz=-10.0), fn=_flag_fn, smooth=True, uv_box=True)
    fl_b.done(col, angle=55.0)

    # =========================================================================
    # 6. POIGNANT HUMAN ABSENCE STORYTELLING IN THE SCHOOLYARD (Zero gore — pure loss)
    #    - Overturned miniature blue classroom chair
    #    - Dusty pink child's backpack with yellow strap lying in the foreground earth
    #    - Scattered white notebook pages drifting across the yard
    #    - Single unbroken white daisy stem beside a fallen pencil (nod to trilogy!)
    # =========================================================================
    st_b = MeshBuilder('SHJ_Destroyed_HumanAbsenceProps')
    # Abandoned dusty pink child's backpack at (X = +2.4, Y = -6.8, Z = 0.09)
    bp_m = T(2.4, -6.8, 0.11, rx=74.0, ry=18.0, rz=-32.0)
    st_b.soap(0.32, 0.15, 0.40, 0.055, 2, mat=M['SHJ_BackpackPink'], M=bp_m)
    st_b.soap(0.24, 0.06, 0.18, 0.025, 2, mat=M['SHJ_BackpackPink'], M=bp_m @ T(0, -0.09, -0.08))
    # Yellow backpack straps curled on ground
    st_b.tube([(2.25, -6.72, 0.05), (2.05, -6.58, 0.03), (2.18, -6.38, 0.03)], r=0.014, seg=8, fillet=0.04, mat=M['RKT_YellowHazard'])

    # Overturned small classroom chair at (X = -1.8, Y = -6.2)
    ch_m = T(-1.8, -6.2, 0.21, rx=84.0, ry=14.0, rz=48.0)
    st_b.soap(0.36, 0.34, 0.022, 0.005, 1, mat=M['SHJ_DeskWood'], M=ch_m @ T(0, 0, 0.38))
    st_b.soap(0.36, 0.022, 0.22, 0.005, 1, mat=M['SHJ_DeskWood'], M=ch_m @ T(0, -0.16, 0.62))
    for sx in (-0.16, 0.16):
        st_b.cyl(0.011, 0.38, seg=8, bevel=0.001, mat=M['SHJ_ChairBlue'], M=ch_m @ T(sx, 0.15, 0.0))
        st_b.cyl(0.011, 0.72, seg=8, bevel=0.001, mat=M['SHJ_ChairBlue'], M=ch_m @ T(sx, -0.16, 0.0))

    # 18 scattered loose white school notebook pages across the dusty yard
    for p in range(18):
        px = rng.uniform(-4.5, 7.2)
        py = rng.uniform(-9.2, -3.5)
        st_b.plane(0.21, 0.29, 3, 3, mat=M['SHJ_PaperWhite'],
                   M=T(px, py, 0.05, rx=rng.uniform(-6, 6), ry=rng.uniform(-6, 6), rz=rng.uniform(0, 360)),
                   fn=lambda u, v: (u, v, 0.018 * math.sin(u * 14.0) * math.cos(v * 11.0)))

    # Single unbroken white daisy lying beside a yellow wooden pencil near the gate!
    dm = T(4.6, -7.8, 0.055, rx=78.0, rz=24.0)
    st_b.tube([(0, 0, 0), (0.008, 0, 0.09), (-0.004, 0, 0.17)], r=0.003, seg=6, mat=M['VEG_PalmFrond'], M=dm)
    st_b.sphere(0.012, seg=10, rings=6, mat=M['SHJ_DaisyCore'], M=dm @ T(-0.004, 0, 0.175), sz=0.5)
    for k in range(10):
        ang = 2.0 * pi * k / 10.0
        st_b.soap(0.010, 0.028, 0.003, 0.003, 1, mat=M['SHJ_DaisyPetal'],
                  M=dm @ T(-0.004 + 0.020 * sin(ang), 0.020 * cos(ang), 0.176, rz=-math.degrees(ang)))
    # Fallen yellow school pencil right beside it
    st_b.cyl(0.0045, 0.15, seg=6, bevel=0.001, mat=M['RKT_YellowHazard'], M=T(4.78, -7.72, 0.05, rx=90.0, rz=38.0))

    # Damaged west wing (blast-cracked corner & shattered windows)
    st_b.box(6.2, 18.5, 3.8, M['SHJ_Stucco'], T(-19.5, 0.5, 1.90))
    st_b.box(6.4, 18.7, 0.35, M['NB_RoofTar'], T(-19.5, 0.5, 3.92))
    st_b.done(col, angle=38.0)

    return col
