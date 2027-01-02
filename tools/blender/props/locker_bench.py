# V2 Pro Locker Room Center Island Bench & Hydration Table (replaces simple locker_bench.py).
# Sculpted tufted dark-leather cushions, brushed-steel architectural frame, recessed ice/hydration
# tray with sports bottles, folded towels & matchball display ring. Home red; variant away blue.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Architectural matte-steel island base with glowing team LED plinth --------------------
box("steel_dark", (152.0, 32.0, 3.0), (0.0, 0.0, 1.5), bevel=0.45, name="island_plinth")
box("strip_home", (146.0, 32.6, 1.0), (0.0, 0.0, 3.4), bevel=0.15, name="island_led_base")
# Sculpted brushed-steel trapezoid end-legs & center support
for lx in (-64.0, 0.0, 64.0):
    box("steel_dark", (6.5, 28.0, 13.5), (lx, 0.0, 10.2), bevel=0.45, name=f"island_leg_{lx:.0f}")
    box("steel_brushed", (7.2, 29.0, 1.2), (lx, 0.0, 16.2), bevel=0.2, name=f"island_collar_{lx:.0f}")
# Continuous perimeter apron beam
box("steel_dark", (158.0, 34.0, 3.6), (0.0, 0.0, 17.2), bevel=0.5, name="island_frame")
box("team_paint", (154.0, 34.6, 1.2), (0.0, 0.0, 17.2), bevel=0.2, name="island_stripe")

# ---- 2. Segmented tufted dark-leather seat cushions flanking a recessed center hydration bay ---
for sx in (-48.0, 48.0):
    # Two plush cushion pads per side (4 total pads)
    for dx in (-14.5, 14.5):
        box("leather_dark", (27.5, 31.0, 4.4), (sx + dx, 0.0, 20.8), bevel=1.35, segments=2, name=f"pad_{sx:.0f}_{dx:.0f}")

# ---- 3. Recessed brushed-steel center ice & drinks hydration bay -------------------------------
box("steel_brushed", (34.0, 31.0, 3.8), (0.0, 0.0, 20.2), bevel=0.45, name="cooler_rim")
box("ice", (28.0, 24.0, 1.4), (0.0, 0.0, 21.8), bevel=0.2, name="cooler_ice")
# 6 chilled sports squeeze bottles nestled in the ice bay
for bi in range(3):
    for bj in range(2):
        bx = (bi - 1) * 7.2
        by = (bj - 0.5) * 9.0
        bmat = "water_blue" if (bi + bj) % 2 == 0 else "bottle_red"
        cyl(bmat, 1.85, 8.8, (bx, by, 25.4), verts=14, name=f"iso_bot_{bi}_{bj}")
        cyl("jersey_trim", 1.55, 1.5, (bx, by, 30.2), verts=12, name=f"iso_cap_{bi}_{bj}")

# ---- 4. Matchball on stainless cradle ring (left) & folded towel stack (right) ----------------
ring_pts = [(-54.0 + 5.2 * math.cos(a), 5.2 * math.sin(a), 23.6) for a in [i * 2 * math.pi / 20 for i in range(20)]]
tube("steel_brushed", ring_pts, 0.55, closed=True, resolution=4, bevel_res=2, name="ball_ring")
sphere("ball_white", 7.6, (-54.0, 0.0, 29.8), segments=18, rings=10, name="locker_ball")
# Accent panels on ball
for dx, dy, dz in [(0, -1, 0.2), (0.7, -0.5, 0.5), (-0.7, -0.5, 0.5), (0, 0.2, 0.98)]:
    v = Vector((dx, dy, dz)).normalized()
    p = Vector((-54.0, 0.0, 29.8)) + v * 7.45
    ob = cyl("team_paint", 2.2, 0.5, tuple(p), verts=5, name="ball_pan")
    ob.rotation_euler = v.to_track_quat("Z", "Y").to_euler()

for ti in range(2):
    box("towel", (20.0, 14.0, 2.2), (52.0, 1.0, 24.1 + ti * 2.3), bevel=0.7, name=f"bench_towel_{ti}")

collision((160.0, 35.0, 24.0), (0.0, 0.0, 12.0))

PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.74, 0.76, 0.79),
    leather_dark=(0.08, 0.09, 0.12),
    team_paint=(0.72, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    strip_home=(0.95, 0.15, 0.16),
    strip_away=(0.16, 0.48, 0.98),
    ice=(0.78, 0.90, 0.97),
    water_blue=(0.24, 0.56, 0.90),
    bottle_red=(0.76, 0.08, 0.09),
    jersey_trim=(0.95, 0.95, 0.93),
    ball_white=(0.95, 0.95, 0.93),
    towel=(0.94, 0.94, 0.91),
)

export(variants={"away": {"team_paint": "team_paint_away", "strip_home": "strip_away"}})
