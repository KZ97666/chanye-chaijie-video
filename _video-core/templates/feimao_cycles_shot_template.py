"""feimao_cycles_shot_template.py — Half-Fat-Cat Golden Reference Cycles Metal GPU 3D Shot Template.

BEFORE WRITING ANY GEOMETRY — COMPLETE STEP 0 (REAL HARDWARE REFERENCE SHEET):
  1. Target Product / Exact Model: <e.g., Huawei Ascend 950 SuperNode / Sugon scaleX192 / NVIDIA NVL72>
  2. Verified Real-World Structure (from search_web / teardown photos / launch keynote):
     - Chassis & proportions: <e.g., 21-inch ORv3 double-wide rack, W=1.76m, D=1.22m, H=2.34m>
     - Functional zones:      <e.g., top/bottom HVDC power shelves, middle OSFP optical switch, 16 compute sleds>
     - Iconic hardware parts: <e.g., CNC copper cold-plates, Staubli blue/red UQD couplings, braided EPDM hoses>
     - Surface materials:     <e.g., matte black anodized aluminum, brushed titanium, burnished copper, chrome rails>
  3. 90-deg Orthographic PBR Textures (verified maps in `assets/tex/`):
     - panel.jpg    (90-deg flat ortho front rack / bezel texture, zero perspective distortion)
     - pcb.jpg       (90-deg top-down dark ENIG gold-traced server PCB, zero text)
  4. Voiceover / Foley Sync Anchors (from `assets/audio/timeline.json`, native 1:1 30fps, ZERO minterpolate!):
     - f001..009: hold handle in context before extraction.
     - f010..096: physical guide rail stroke with a zero-overshoot stop.
     - f097..108: read the endpoint. Cut to the next physical event.

HOW TO RUN:
  # Step 1 (Gate A Preview + Auto Guard + Side-by-Side Benchmark Comparison for USER sign-off):
  /Users/leo/Applications/Blender-4.5.17.app/Contents/MacOS/Blender --background \
    --python <proj>/assets/blender/shot_3d_01.py -- --mode preview --samples 28

  # Step 2: --mode pilot, then review the three motion samples.
  # Step 3: --mode video only with a valid version-bound review (FEIMAO-SIX.md).
  /Users/leo/Applications/Blender-4.5.17.app/Contents/MacOS/Blender --background \
    --python <proj>/assets/blender/shot_3d_01.py -- --mode video --samples 28
"""
import argparse
import math
import os
import sys

CORE_SCRIPTS = os.environ.get("FEIMAO_CORE_SCRIPTS",os.path.expanduser("~/.gemini/config/skills/_video-core/scripts"))
if CORE_SCRIPTS not in sys.path:
    sys.path.insert(0, CORE_SCRIPTS)

import feimao_cycles_3d as F

# Native 1:1 30fps duration matching exact voiceover segment (e.g., 3.6s = 108 frames).
# NEVER render short clips and slow down with ffmpeg minterpolate!
FPS = 30
FRAMES = 108
SHOT_NAME = "3d01_hero"


def build_scene(tex_dir, samples=28, width=1920, height=1080):
    # 1. Hard-locked Cycles Metal GPU + OIDN + Bevel/AO metal shaders + zero neon strips
    scene, M = F.init_cycles_hardware_scene(
        frames=FRAMES,
        tex_dir=tex_dir,
        fps=FPS,
        samples=samples,
        width=width,
        height=height,
        exposure=-0.65,
        require_tex=True,
    )
    F.add_leica_studio_lights(scale=1.25)

    # Pure #000000 radial-fading dark obsidian studio floor (zero gray horizon seam)
    F.add_plane("StudioFloor", 4.0, 4.0, (0, 0, 0), M["floor"])

    # Load 90-deg orthographic PBR textures with verified provenance
    # Name by function. Never pick the first and last image in a directory.
    tex_files=[os.path.join(tex_dir,k+".jpg") for k in ("panel","pcb")]
    M["tex_panel"] = F.make_textured_pbr_cycles(
        "Tex_FrontPanel", tex_files[0],
        metallic=0.82, rough_lo=0.18, rough_hi=0.48, bump_str=0.48, coat=0.20,
        emit_str=0.03, tint=(0.56, 0.60, 0.65),
    )
    M["tex_pcb"] = F.make_textured_pbr_cycles(
        "Tex_PCBDeck", tex_files[-1],
        metallic=0.58, rough_lo=0.16, rough_hi=0.56, bump_str=0.52, coat=0.38,
        emit_str=0.02, tint=(0.64, 0.68, 0.70), uv_scale=(1.4, 1.6),
    )

    # 2. Four-Layer Industrial Hardware Assembly:
    #    Layer 1: Chamfered main chassis frame -> Layer 2: Recessed ortho-textured panels
    #    Layer 3: Functional cooling/power modules (cold-plates, braided hoses, UQD couplings)
    #    Layer 4: Instanced micro-fasteners (hex bolts, Torx screws, VRM chokes/capacitors, cam levers)
    kit = F.make_instanced_hardware_kit(M)
    root = F.add_empty("HeroChassis", (0, 0, 0))

    # Replace this demo sled-chassis block with your Step-0 verified target hardware architecture!
    W, D, H = 1.20, 1.10, 1.60
    F.add_box("ChassisBase", (W + 0.08, D + 0.06, 0.10), (0, 0, 0.05), M["steel_dark"], root, bevel=0.008)
    for sx in (-W * 0.46, W * 0.46):
        F.add_box(f"Pillar_{sx:.2f}", (0.07, D, H - 0.14), (sx, 0, 0.10 + (H - 0.14) * 0.5), M["steel_frame"], root, bevel=0.006)
        for bi in range(6):
            F.place_inst(f"Bolt_{sx:.2f}_{bi}", kit["hex_bolt"], (sx + (0.038 if sx > 0 else -0.038), -D * 0.42, 0.24 + bi * 0.23), root, (0, math.radians(90), 0))
    F.add_box("CrownRoof", (W + 0.04, D + 0.04, 0.09), (0, 0, H - 0.04), M["steel_frame"], root, bevel=0.006)

    # A test fixture, never a product model. Leave all plumbing on the sled.
    F.add_box("RearWall", (1.05,0.024,1.42), (0,.538,.81), M["steel_dark"], root, bevel=.004)
    for side in (-1,1):
        F.add_box("RailSpine", (.10,1.04,1.42), (.46*side,0,.81), M["steel_dark"], root, bevel=.004)
        F.add_box("RailSupport", (.05,1.02,.04), (.395*side,0,.866), M["steel_frame"],root,bevel=.003)
        F.add_box("RailLiner", (.032,1.02,.003), (.384*side,0,.8875), M["chrome"],root,bevel=.001)
        for z in (.19,.33,.47,.61,.75,1.13,1.27,1.41):
            F.place_inst("RailFix",kit["hex_bolt"], (.46*side,-.52,z),root,(math.pi/2,0,0))
    for z in (.21,.36,.51,.66,1.19,1.34):
        F.add_box("Neighbour",(.798,.93,.125),(0,0,z),M["steel_dark"],root,bevel=.003)
        F.add_uv_front_panel("VentedFace", .78,.113,(0,-.466,z),M["tex_panel"],root)

    # Extractable Hero Compute Sled with 4 high-density CNC copper cold-plate + VRM modules
    sled = F.add_empty("HeroSled", (0, 0, 0.92), root)
    F.add_box("SledPan", (0.76, D - 0.14, 0.022), (0, 0, -0.02), M["steel_dark"], sled, bevel=0.003)
    F.add_plane("SledPCB", 0.72, D - 0.18, (0, 0, -0.007), M["tex_pcb"], sled)
    F.add_uv_front_panel("SledFace", 0.72, 0.13, (0, -D * 0.44, 0.04), M["tex_panel"], sled)
    for sx in (-0.36, 0.36):
        F.place_inst(f"CamLever_{sx:.2f}", kit["cam_lever"], (sx, -D * 0.46, 0.04), sled)
        F.place_inst(f"Tab_{sx:.2f}", kit["tab_blue"], (sx, -D * 0.48, 0.06), sled)
    for ci in range(2):
        for cj in range(2):
            F.add_coldplate_module(f"CP_{ci}_{cj}", M, kit, (-0.16 + ci * 0.32, -0.18 + cj * 0.34, -0.006), sled)

    # Two branches per side. The entire closed demonstration loop moves with the tray.
    for sign in (-1,1):
        for dy in (-.18,.16):
            for port in (-1,1):
                y=dy+port*.064
                sx=.16*sign
                for r,z,depth,mat in ((.015,.041,.016,"chrome"),(.011,.052,.006,"copper")):
                    F.add_crisp_cyl("Socket",r,depth,(sx,y,z),M[mat],sled,verts=32,bevel=.001)
                target=(.29*sign,dy+port*.074,.062)
                F.add_hose_curve("Branch",[(sx,y,.055),(sx,y,.106),(.23*sign,y,.106),target],.008,M["epdm_braid"],sled)
                F.add_crisp_cyl("Seat",.014,.018,(target[0],target[1],.053),M["chrome"],sled,verts=32)
            F.add_box("Header",(.046,.206,.050),(.29*sign,dy,.019),M["copper"],sled,bevel=.004)
    # 3. Smooth Overlapping Mechanical Animation (Physical Damped Lock-In, ZERO LINEAR!)
    F.key_loc(sled, 1, (0, 0, 0.92), "BEZIER")
    F.key_damped_slide(sled, 10, 96, (0, 0, 0.92), (0, -0.58, 0.92), settle_frames=8, overshoot=0)
    F.key_loc(sled, FRAMES, (0, -0.58, 0.92), "BEZIER")

    # 4. Cinematic 3-Beat Camera Progression: Low-Angle Wide -> Mid Orbit -> Tight Macro Glide
    #    Camera follows the physical stroke. End on the settled contact.
    cam, tgt = F.setup_camera(lens=44.0, dof_fstop=4.0)
    F.key_loc(cam, 1,      ( 1.65, -3.30, 1.24), "BEZIER")
    F.key_loc(tgt, 1,      ( 0.00,  0.00, 0.85), "BEZIER")

    F.key_loc(cam, 46,    ( 0.55, -2.80, 1.38), "BEZIER")
    F.key_loc(tgt, 46,    ( 0.00, -0.18, 0.90), "BEZIER")

    F.key_loc(cam, 84,    (0.10, -1.95, 1.58), "BEZIER")
    F.key_loc(tgt, 84,    (-0.04, -0.52, 0.94), "BEZIER")

    F.key_loc(cam, FRAMES, (-0.12, -1.75, 1.65), "BEZIER")
    F.key_loc(tgt, FRAMES, ( 0.02, -0.50, 0.94), "BEZIER")

    return scene


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(description="Feimao Cycles Metal GPU Hero 3D Shot")
    ap.add_argument("--mode", choices=["preview", "pilot", "video"], default="preview")
    ap.add_argument("--samples", type=int, default=28)
    args = ap.parse_args(argv)

    proj = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
    tex_dir = os.path.join(proj, "assets", "tex")
    out_dir = os.path.join(proj, "assets", "clips")

    w, h = 1920, 1080
    scene = build_scene(tex_dir, samples=args.samples, width=w, height=h)
    F.render_with_gate(
        scene,
        out_dir=out_dir,
        shot_name=SHOT_NAME,
        preview_frames=[10, 54, 96],
        mode=args.mode,
        proj_root=proj,
    )


if __name__ == "__main__":
    main()
