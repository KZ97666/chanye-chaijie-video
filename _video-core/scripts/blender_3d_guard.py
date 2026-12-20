#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/blender_3d_guard.py
Hard mechanical anti-plastic 3D gate for Half-Fat-Cat (feimao-3d / feimao-bef).

Blocks plastic/primitive/neon-strip 3D with exit code 1 BEFORE wasting render time:
  1. [3D_FORBIDDEN_EEVEE]   Forbids BLENDER_EEVEE / BLENDER_EEVEE_NEXT / use_raytracing=False
  2. [3D_MISSING_ORTHO_TEX] Forbids zero-texture primitive builds (requires assets/tex/*.jpg|png or external CAD)
  3. [3D_NEON_STRIP_ABUSE]  Forbids neon edge-strip shaders (teal_fine/cobalt_fine/emerald_fine/gold_fine/PodCollar/Waveguide)
  4. [3D_PRIMITIVE_LOWPOLY] Forbids bare add_box/add_crisp_cyl scenes without Cycles Bevel/AO/instanced micro-hardware
  5. [3D_PIXEL_WASHOUT]     Checks Gate-A PNG renders for gray floor washout / non-black studio edges
  6. [--compare-out PNG]    Builds a side-by-side comparison against the golden benchmark for USER sign-off
"""
import argparse
import ast
import glob
import os
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BENCHMARK_DIR = Path(__file__).resolve().parents[1] / "benchmarks/feimao"
DEFAULT_BENCHMARK = BENCHMARK_DIR / "benchmark_03_haiguang_cycles_3d.jpg"

EEVEE_RE = re.compile(r"\bBLENDER_EEVEE(?:_NEXT)?\b|scene\.eevee\.use_raytracing\s*=\s*False")
LEGACY_STUDIO_LIB_RE = re.compile(r"\bimport\s+blender_studio_lib\b")
CYCLES_PROOF_RE = re.compile(r"feimao_cycles_3d|render\.engine\s*=\s*[\"']CYCLES[\"']|enable_cycles_metal")
NEON_STRIP_RE = re.compile(
    r"\b(?:cobalt_fine|emerald_fine|gold_fine|teal_fine|Waveguide|HeaderLED|PodCollar|GatewayRail|GatewayGlowRing|neon_strip)\b"
)
EXTERNAL_CAD_RE = re.compile(
    r"import_external_asset|import_scene\.gltf|wm\.obj_import|import_scene\.fbx|wm\.stl_import|\.(?:glb|gltf|obj|fbx|stl|blend)\b",
    re.I,
)
PHOTOREAL_DETAIL_RE = re.compile(
    r"feimao_cycles_3d|ShaderNodeBevel|make_photoreal_metal|make_instanced_hardware_kit|add_hose_curve|add_coldplate_module|add_uqd_coupling|add_bolt_ring|_place_inst|place_inst"
)
BARE_PRIMITIVE_RE = re.compile(
    r"\b(?:add_box|add_crisp_cyl|primitive_cube_add|primitive_cylinder_add|primitive_torus_add)\b"
)


def find_blender_scripts(proj: Path):
    candidates = []
    patterns = [
        "assets/blender/*.py",
        "assets/*blender*.py",
        "blender/*.py",
        "scripts/*blender*.py",
        "scripts/shot_3d*.py",
        "scripts/**/*.py", "assets/blender/**/*.py", "blender/**/*.py", "*.py",
    ]
    seen = set()
    for pat in patterns:
        for fp in sorted(proj.glob(pat)):
            if fp.name == "__init__.py" or fp.name.startswith("test_"):
                continue
            if pat in ("scripts/**/*.py","*.py") and not re.search(
                    r"(?m)^\s*(?:from|import)\s+(?:bpy|feimao_cycles_3d|blender_studio_lib|ind_pbr_lib)\b",
                    fp.read_text(errors="ignore")):
                continue
            r = fp.resolve()
            if r not in seen:
                seen.add(r)
                candidates.append(fp)
    return candidates


def find_ortho_textures(proj: Path):
    tex_dirs = [proj / "assets" / "tex", proj / "tex"]
    found = []
    for td in tex_dirs:
        if not td.is_dir():
            continue
        for p in sorted(td.iterdir()):
            if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and p.is_file() and p.stat().st_size > 20 * 1024:
                found.append(p)
    return found


def find_gate_a_images(proj: Path):
    imgs = []
    for pat in [
        "assets/clips/gateA_*.png",
        "assets/clips/preview_*.png",
        "pilot_preview/*.png",
        "gateA/*.png",
    ]:
        for p in sorted(proj.glob(pat)):
            if "_vs_benchmark" not in p.name:
                imgs.append(p)
    return imgs


def audit_image_pixels(img_path: Path):
    """Audit rendered PNG for gray floor washout / non-black studio background."""
    errors = []
    warnings = []
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    h, w, _ = arr.shape
    luma = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]

    # 1) Upper-left & upper-right studio corners should be pure #000000 darkroom
    #    (skip if detailed hardware geometry fills the corner, i.e., high local std >= 10)
    c_h, c_w = max(8, int(h * 0.10)), max(8, int(w * 0.12))
    tl_patch, tr_patch = luma[:c_h, :c_w], luma[:c_h, -c_w:]
    tl_med, tr_med = float(np.median(tl_patch)), float(np.median(tr_patch))
    tl_std, tr_std = float(np.std(tl_patch)), float(np.std(tr_patch))
    if (tl_med > 16.0 and tl_std < 10.0) and (tr_med > 16.0 and tr_std < 10.0):
        errors.append(
            f"[3D_BG_NOT_BLACK] {img_path.name}: flat gray studio background leaked into top corners "
            f"(TL med={tl_med:.1f}/std={tl_std:.1f}, TR med={tr_med:.1f}/std={tr_std:.1f}) — world must be pure #000000"
        )

    # 2) Bottom-corner gray floor washout check (classic EEVEE / bad radial-fade floor bug)
    b_h, b_w = max(8, int(h * 0.12)), max(8, int(w * 0.18))
    bl = luma[-b_h:, :b_w]
    br = luma[-b_h:, -b_w:]
    bl_med, br_med = float(np.median(bl)), float(np.median(br))
    bl_std, br_std = float(np.std(bl)), float(np.std(br))
    # Smooth gray/foggy floor washout has elevated median brightness AND low texture variance
    if (bl_med > 26.0 and bl_std < 28.0) or (br_med > 26.0 and br_std < 28.0):
        errors.append(
            f"[3D_GRAY_FLOOR_WASHOUT] {img_path.name}: bright gray/foggy floor washout at bottom corners "
            f"(BL med={bl_med:.1f}/std={bl_std:.1f}, BR med={br_med:.1f}/std={br_std:.1f}) — "
            "must fade smoothly to pure #000000 using make_obsidian_floor_cycles()"
        )

    # 3) High-saturation neon strip pixel fraction check (HSV)
    mx = np.max(arr, axis=2)
    mn = np.min(arr, axis=2)
    sat = np.where(mx > 1e-3, (mx - mn) / np.maximum(mx, 1e-3), 0.0)
    neon_mask = (mx > 215.0) & (sat > 0.55)
    neon_ratio = float(np.mean(neon_mask))
    if neon_ratio > 0.035:
        warnings.append(
            f"[3D_NEON_OVERBLOOM] {img_path.name}: {neon_ratio * 100:.2f}% high-saturation glowing pixels (>3.5%); "
            "check for plastic neon strips"
        )

    stats = {
        "file": str(img_path),
        "top_corners_luma": (round(tl_med, 1), round(tr_med, 1)),
        "bot_corners_luma": (round(bl_med, 1), round(br_med, 1)),
        "neon_pct": round(neon_ratio * 100.0, 2),
    }
    return errors, warnings, stats


def build_side_by_side(candidate_path: Path, out_path: Path, benchmark_path: Path = DEFAULT_BENCHMARK):
    """Create a 2-up visual comparison (Left: Candidate Gate-A | Right: Golden Benchmark)."""
    cand = Image.open(candidate_path).convert("RGB")
    if benchmark_path.is_file():
        bench = Image.open(benchmark_path).convert("RGB")
    else:
        bench = Image.new("RGB", cand.size, (16, 16, 16))

    tw, th = 960, 540
    cand_r = cand.resize((tw, th), Image.Resampling.LANCZOS)
    bench_r = bench.resize((tw, th), Image.Resampling.LANCZOS)

    header_h = 56
    canvas = Image.new("RGB", (tw * 2 + 12, th + header_h), (8, 10, 14))
    canvas.paste(cand_r, (0, header_h))
    canvas.paste(bench_r, (tw + 12, header_h))

    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
    except Exception:
        font = ImageFont.load_default()
    draw.rectangle([(0, 0), (tw, header_h - 2)], fill=(28, 18, 18))
    draw.rectangle([(tw + 12, 0), (tw * 2 + 12, header_h - 2)], fill=(14, 30, 22))
    draw.text((18, 16), f"CANDIDATE GATE-A: {candidate_path.name}  (USER APPROVAL REQUIRED)", fill=(255, 210, 120), font=font)
    draw.text((tw + 30, 16), f"GOLDEN BENCHMARK: {benchmark_path.name}", fill=(120, 245, 190), font=font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)
    return out_path


def audit_project(proj_dir: str, require_approval: bool = False):
    proj = Path(proj_dir).resolve()
    errors = []
    warnings = []
    scripts = find_blender_scripts(proj)
    if not scripts:
        if require_approval:
            from feimao_review import validate
            errors.extend(validate(proj, True))
        return errors, warnings, {"scripts": 0, "textures": 0}

    uses_cycles_anywhere = False
    uses_external_cad = False

    for sp in scripts:
        txt = sp.read_text(encoding="utf-8", errors="ignore")
        try:
            tree = ast.parse(txt)
            for node in ast.walk(tree):
                if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                    node.value = ast.Constant(None)
            txt = ast.unparse(tree)
        except SyntaxError as exc:
            errors.append(f"[3D_PARSE] {sp.name} {exc}")
            continue
        rel = sp.relative_to(proj)

        if CYCLES_PROOF_RE.search(txt):
            uses_cycles_anywhere = True
        if (re.search(r"(?:import_external_asset|import_scene\.gltf|wm\.obj_import|import_scene\.fbx|wm\.stl_import|libraries\.load)\(", txt)
                and any(p.is_file() and p.suffix.lower() in {".glb",".gltf",".stl",".obj",".fbx",".blend"}
                        for d in (proj/"assets",proj/"cad") for p in d.rglob("*"))):
            uses_external_cad = True

        # Check 1: Forbidden EEVEE / raytracing=False
        eevee_hits = EEVEE_RE.findall(txt)
        if eevee_hits:
            errors.append(
                f"[3D_FORBIDDEN_EEVEE] {rel}: uses EEVEE or use_raytracing=False ({eevee_hits[0]}). "
                "Half-Fat-Cat hardware 3D MUST use `_video-core/scripts/feimao_cycles_3d.py` (Cycles Metal GPU)!"
            )

        # Check 2: Neon strip abuse
        neon_hits = sorted(set(NEON_STRIP_RE.findall(txt)))
        if neon_hits:
            errors.append(
                f"[3D_NEON_STRIP_ABUSE] {rel}: forbidden glowing edge-strip material/geometry {neon_hits}. "
                "Remove neon strips; rely on Cycles CNC bevel catchlights and machined PBR metal contrast."
            )

        # Check 3: Legacy EEVEE studio library without Cycles upgrade
        if LEGACY_STUDIO_LIB_RE.search(txt) and not CYCLES_PROOF_RE.search(txt):
            errors.append(
                f"[3D_LEGACY_EEVEE_LIB] {rel}: imports `blender_studio_lib` (EEVEE default) without Cycles Metal GPU. "
                "Switch to `feimao_cycles_3d.py`."
            )

        # Check 4: Primitive-only low-density check per shot script
        if BARE_PRIMITIVE_RE.search(txt):
            prim_count = len(BARE_PRIMITIVE_RE.findall(txt))
            has_detail_here = bool(PHOTOREAL_DETAIL_RE.search(txt) or re.search(r"import_external_asset\(", txt))
            if prim_count >= 5 and not has_detail_here:
                errors.append(
                    f"[3D_PRIMITIVE_LOWPOLY] {rel}: relies on bare box/cylinder primitives ({prim_count} calls) "
                    "without Cycles Bevel/AO shaders, instanced micro-hardware kit, curved hoses, or external CAD."
                )

    if not uses_cycles_anywhere:
        errors.append(
            "[3D_NO_CYCLES_ENGINE] Project contains Blender 3D scripts but NONE configure CYCLES Metal GPU!"
        )

    # Check 5: Ortho PBR textures or external CAD required
    tex_files = find_ortho_textures(proj)
    if not tex_files and not uses_external_cad:
        errors.append(
            "[3D_MISSING_ORTHO_TEX] Zero 90-deg orthographic PBR textures in `assets/tex/` and no external CAD import! "
            "Verify material sources and rights, then supply calibrated maps or a real CAD asset."
        )

    # Check 6: Pixel audit on any rendered Gate-A images
    gate_imgs = find_gate_a_images(proj)
    img_stats = []
    for img_p in gate_imgs:
        ie, iw, st = audit_image_pixels(img_p)
        errors.extend(ie)
        warnings.extend(iw)
        img_stats.append(st)

    if require_approval:
        if len(gate_imgs)<2:
            errors.append("[3D_NO_GATE_FRAMES] 至少两张不同阶段的原尺寸样帧")
        elif all(p.read_bytes()==gate_imgs[0].read_bytes() for p in gate_imgs[1:]):
            errors.append("[3D_DUPLICATE_PREVIEW] 重复样帧")
        from feimao_review import validate
        errors.extend(validate(proj, True))

    meta = {
        "scripts": len(scripts),
        "textures": len(tex_files),
        "gate_a_images": len(gate_imgs),
        "image_stats": img_stats,
    }
    return errors, warnings, meta


def main():
    ap = argparse.ArgumentParser(description="Hard anti-plastic 3D guard for Half-Fat-Cat projects")
    ap.add_argument("proj", nargs="?", help="Project directory to audit")
    ap.add_argument("--image", help="Single rendered PNG/JPG frame to pixel-audit")
    ap.add_argument("--compare-out", help="Output path for side-by-side comparison against golden benchmark")
    ap.add_argument("--benchmark", default=str(DEFAULT_BENCHMARK), help="Golden benchmark image path")
    ap.add_argument("--require-approval", action="store_true", help="Require gateA.approved marker")
    args = ap.parse_args()

    errors = []
    warnings = []

    if args.image:
        img_p = Path(args.image).resolve()
        ie, iw, st = audit_image_pixels(img_p)
        errors.extend(ie)
        warnings.extend(iw)
        print(f"[3D_PIXEL_STATS] {st}")
        if args.compare_out:
            out_p = build_side_by_side(img_p, Path(args.compare_out).resolve(), Path(args.benchmark))
            print(f"[3D_BENCHMARK_CMP] {out_p}")

    if args.proj:
        pe, pw, meta = audit_project(args.proj, require_approval=args.require_approval)
        errors.extend(pe)
        warnings.extend(pw)
        print(
            f"[3D_GUARD_SUMMARY] scripts={meta['scripts']} | ortho_tex={meta['textures']} | "
            f"gateA_imgs={meta.get('gate_a_images', 0)}"
        )

    for w in warnings:
        print(f"  [WARN] {w}")
    if errors:
        print("FEIMAO 3D ANTI-PLASTIC GUARD FAILED:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    print("[PASS] 3D anti-plastic guard passed.")


if __name__ == "__main__":
    main()
