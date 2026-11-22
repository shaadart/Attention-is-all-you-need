#!/usr/bin/env python3
"""Scientific/Mathematical Audit, Look-Dev Preview & Full 24fps H.264 MP4 Exporter for the Two New Big Shots:
  - 09_BIG_SHOT1_OnboardAftLaunch_6s.mp4            (EPIC_Onboard_AftLaunch, 144 frames = 6.00 s @ 24 fps)
  - 10_BIG_SHOT2_EpicLockedNose_18s_3xWorld.mp4     (EPIC_18s_ExtendedFlight, 432 frames = 18.00 s @ 24 fps)

Leaves Models/Shajareh_Tayyebeh_Strike.blend AND ALL existing exports in
2/Shajareh_Video_Shots/ (00..08.mp4) and 2/Shajareh_Camera_Shots/ 100% intact!
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from math import radians as rad, atan2, degrees
import bpy
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
BLEND = os.path.join(REPO, 'Models', 'Shajareh_Tayyebeh_Strike.blend')
OUT_DIR = os.path.join(REPO, 'video', 'shajareh', 'video_shots')
TMP_ROOT = '/tmp/shj_epic_frames'

RES_W, RES_H = 1280, 582   # Sharp 2.20:1 Panavision Cinema HD (even dims for H.264 yuv420p)
FPS = 24


def _setup_eevee(sc, res=(RES_W, RES_H), samples=14, vol_samples=20, vol_tile='8', shutter=0.34):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = 'PNG'
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = shutter

    ee = sc.eevee
    ee.taa_render_samples = samples
    ee.use_raytracing = False
    ee.shadow_resolution_scale = 0.72
    ee.volumetric_tile_size = vol_tile
    ee.volumetric_samples = vol_samples
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass


def _enhance_eevee_epic_scenes():
    """Tune transparent/emissive materials and add crisp directional sun lamps for headless EEVEE."""
    # Crystal-clear sapphire seeker dome so internal gold Cassegrain optics & crimson laser eye gleam!
    m_sap = bpy.data.materials.get('MAT_RKT_SapphireDome')
    if m_sap and m_sap.node_tree:
        p = next((n for n in m_sap.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p:
            p.inputs['Alpha'].default_value = 0.24
            p.inputs['Roughness'].default_value = 0.02
            p.inputs['Coat Weight'].default_value = 0.85
        try:
            m_sap.surface_render_method = 'BLENDED'
        except Exception:
            pass

    # Smooth zero-stipple alpha blending on supersonic plasma & exhaust flames in EEVEE
    for mname in ('MAT_RKT_BluePlasmaCore', 'MAT_RKT_BluePlasmaHalo', 'MAT_RKT_FireCore',
                  'MAT_RKT_FireOuter', 'MAT_RKT_VaporTrail'):
        mm = bpy.data.materials.get(mname)
        if mm:
            try:
                mm.surface_render_method = 'BLENDED'
            except Exception:
                pass

    def _add_sun(sc, name, elev_deg, az_deg, energy, color, angle_deg):
        if bpy.data.objects.get(name):
            return
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = energy
        ld.color = color
        ld.angle = rad(angle_deg)
        lo = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(lo)
        d = V((math.sin(rad(az_deg)) * math.cos(rad(elev_deg)),
               math.cos(rad(az_deg)) * math.cos(rad(elev_deg)),
               math.sin(rad(elev_deg)))).normalized()
        lo.rotation_mode = 'QUATERNION'
        lo.rotation_quaternion = (-d).to_track_quat('-Z', 'Y')

    # Scene 4 Sun (matches WLD_EPIC1_LaunchSky elev=34, az=132)
    sc4 = bpy.data.scenes['EPIC_Onboard_AftLaunch']
    _add_sun(sc4, 'LGT_EEVEE_Epic1Sun', 34.0, 132.0, 4.4, (1.0, 0.95, 0.86), 0.9)

    # Scene 5 Sun (matches WLD_EPIC2_GoldenCinemaSky elev=15.5, az=118)
    sc5 = bpy.data.scenes['EPIC_18s_ExtendedFlight']
    _add_sun(sc5, 'LGT_EEVEE_Epic2Sun', 15.5, 118.0, 4.0, (1.0, 0.87, 0.70), 1.1)


def run_physics_and_math_audit():
    """Rigorous frame-by-frame 0.25x-proof mathematical & physics verification of Scenes 4 & 5."""
    report = {'passed': True, 'errors': []}
    fps = 24.0
    dt = 1.0 / fps
    g = 9.80665

    # --- 1. AUDIT SCENE 4: EPIC_Onboard_AftLaunch (144 frames) ---
    sc4 = bpy.data.scenes['EPIC_Onboard_AftLaunch']
    bpy.context.window.scene = sc4
    r4 = bpy.data.objects['EPIC1_ROCKET_ROOT']
    c4 = bpy.data.objects['CAM_EPIC_01_OnboardAftLaunch']
    pos4 = []
    cam_drifts4 = []
    ref_rel4 = None
    for fr in range(1, 145):
        sc4.frame_set(fr)
        bpy.context.view_layer.update()
        M_r = r4.matrix_world.copy()
        M_c = c4.matrix_world.copy()
        pos4.append(M_r.translation.copy())
        rel = M_r.inverted() @ M_c
        if ref_rel4 is None:
            ref_rel4 = rel
        else:
            cam_drifts4.append((rel.translation - ref_rel4.translation).length)

    zs4 = [p.z for p in pos4]
    vs4 = [(pos4[i + 1] - pos4[i]).length / dt for i in range(len(pos4) - 1)]
    dz_min = min(zs4[i + 1] - zs4[i] for i in range(len(zs4) - 1))
    s4_audit = {
        'frames': len(pos4),
        'duration_s': round(len(pos4) / fps, 3),
        'z_start_m': round(zs4[0], 3),
        'z_f48_m': round(zs4[47], 2),
        'z_end_m': round(zs4[-1], 2),
        'v_end_mps': round(vs4[-1], 2),
        'min_dz_step_m': round(dz_min, 6),
        'max_cam_lock_drift_m': float(f'{max(cam_drifts4):.2e}'),
    }
    if dz_min < -1e-4 or zs4[-1] < 250.0 or max(cam_drifts4) > 1e-4:
        report['passed'] = False
        report['errors'].append(f'Scene 4 physics check failed: {s4_audit}')
    report['scene4_onboard_launch'] = s4_audit

    # --- 2. AUDIT SCENE 5: EPIC_18s_ExtendedFlight (432 frames) ---
    sc5 = bpy.data.scenes['EPIC_18s_ExtendedFlight']
    bpy.context.window.scene = sc5
    r5 = bpy.data.objects['EPIC2_ROCKET_ROOT']
    c5 = bpy.data.objects['CAM_EPIC_02_LockA_18sMaster']
    can0 = bpy.data.objects['E2_CanardBlade_0']

    pos5, nose5, zbody5, cam_drifts5, can_degs = [], [], [], [], []
    ref_rel5 = None
    for fr in range(1, 433):
        sc5.frame_set(fr)
        bpy.context.view_layer.update()
        M_r = r5.matrix_world.copy()
        M_c = c5.matrix_world.copy()
        pos5.append(M_r.translation.copy())
        nose5.append((M_r.to_3x3() @ V((0.0, -1.0, 0.0))).normalized())
        zbody5.append((M_r.to_3x3() @ V((0.0, 0.0, 1.0))).normalized())
        can_degs.append(degrees(can0.rotation_euler.x))
        rel = M_r.inverted() @ M_c
        if ref_rel5 is None:
            ref_rel5 = rel
        else:
            cam_drifts5.append((rel.translation - ref_rel5.translation).length)

    arc_len = sum((pos5[i + 1] - pos5[i]).length for i in range(len(pos5) - 1))
    vels5 = [(pos5[i + 1] - pos5[i - 1]) / (2.0 * dt) for i in range(1, len(pos5) - 1)]
    accs5 = [(pos5[i + 1] - 2.0 * pos5[i] + pos5[i - 1]) / (dt * dt) for i in range(1, len(pos5) - 1)]
    speeds5 = [v.length for v in vels5]
    dv_steps = [(vels5[i + 1] - vels5[i]).length for i in range(len(vels5) - 1)]

    # Check exact 3D coordinated turn bank & realistic aerodynamic angle of attack at every interior frame!
    bank_errs_deg = []
    aoa_degs = []
    actual_banks = []
    for k in range(len(vels5)):
        i = k + 1
        T_hat = vels5[k].normalized()
        # Angle of attack = angle between nose vector and velocity tangent
        aoa = degrees(math.acos(max(-1.0, min(1.0, nose5[i].dot(T_hat)))))
        aoa_degs.append(aoa)
        # Expected coordinated-turn lift axis from exact f = a - g projected perpendicular to T_hat
        f_spec = accs5[k] - V((0.0, 0.0, -g))
        z_exp = (f_spec - T_hat * f_spec.dot(T_hat)).normalized()
        # Actual dorsal lift axis projected perpendicular to T_hat
        z_act = (zbody5[i] - T_hat * zbody5[i].dot(T_hat)).normalized()
        err = degrees(math.acos(max(-1.0, min(1.0, z_exp.dot(z_act)))))
        bank_errs_deg.append(err)
        up_w = V((0.0, 0.0, 1.0))
        r_h = T_hat.cross(up_w).normalized()
        u_h = r_h.cross(T_hat).normalized()
        actual_banks.append(degrees(atan2(z_act.dot(r_h), z_act.dot(u_h))))

    # Also verify old Scene 1 path length so we confirm exact >= 3x path multiplier!
    sc1 = bpy.data.scenes['MAIN_Shajareh_Sequence']
    bpy.context.window.scene = sc1
    r1 = bpy.data.objects['ROCKET_ROOT']
    pos1 = []
    for fr in range(1, 241, 2):
        sc1.frame_set(fr)
        pos1.append(r1.matrix_world.translation.copy())
    old_len = sum((pos1[i + 1] - pos1[i]).length for i in range(len(pos1) - 1))

    # Check packed images
    n_imgs = len(bpy.data.images)
    n_packed = sum(1 for im in bpy.data.images if im.packed_file is not None)

    s5_audit = {
        'frames': len(pos5),
        'duration_s': round(len(pos5) / fps, 3),
        'old_path_m': round(old_len, 1),
        'new_path_m': round(arc_len, 1),
        'path_multiplier': round(arc_len / max(1.0, old_len), 2),
        'v_min_mps': round(min(speeds5), 2),
        'v_max_mps': round(max(speeds5), 2),
        'max_dv_per_frame_mps': round(max(dv_steps), 3),
        'max_bank_deg': round(max(abs(b) for b in actual_banks), 2),
        'max_coordinated_bank_err_deg': round(max(bank_errs_deg), 3),
        'aoa_range_deg': [round(min(aoa_degs), 2), round(max(aoa_degs), 2)],
        'canard_deflection_range_deg': [round(min(can_degs), 2), round(max(can_degs), 2)],
        'max_cam_lock_drift_m': float(f'{max(cam_drifts5):.2e}'),
        'packed_images': f'{n_packed}/{n_imgs}',
    }
    if (arc_len / max(1.0, old_len) < 3.0 or min(speeds5) < 45.0 or max(bank_errs_deg) > 2.5
            or max(cam_drifts5) > 3e-4 or n_packed != n_imgs):
        report['passed'] = False
        report['errors'].append(f'Scene 5 physics check failed: {s5_audit}')
    report['scene5_18s_flight'] = s5_audit

    print('PHYSICS_MATH_AUDIT:', json.dumps(report, indent=2), flush=True)
    if not report['passed']:
        raise RuntimeError(f'Physics audit failed: {report["errors"]}')
    return report


def render_lookdev_preview():
    """Render a fast 9-panel EEVEE look-dev contact sheet & measure exact per-frame render speed!"""
    from PIL import Image, ImageDraw, ImageFont

    sc4 = bpy.data.scenes['EPIC_Onboard_AftLaunch']
    sc5 = bpy.data.scenes['EPIC_18s_ExtendedFlight']
    _setup_eevee(sc4, res=(RES_W, RES_H), samples=14, vol_samples=48, vol_tile='4', shutter=0.34)
    _setup_eevee(sc5, res=(RES_W, RES_H), samples=12, vol_samples=32, vol_tile='8', shutter=0.34)

    jobs = [
        (sc4, 'CAM_EPIC_01_OnboardAftLaunch', 18,  '/tmp/epic_prev_01_s4_f018.png', 'SHOT 1 (F018 / 0.7s) — PAD IGNITION & BLUE PLASMA'),
        (sc4, 'CAM_EPIC_01_OnboardAftLaunch', 48,  '/tmp/epic_prev_02_s4_f048.png', 'SHOT 1 (F048 / 2.0s) — REF 1 HERO ALTITUDE (35m)'),
        (sc4, 'CAM_EPIC_01_OnboardAftLaunch', 120, '/tmp/epic_prev_03_s4_f120.png', 'SHOT 1 (F120 / 5.0s) — HIGH ASCENT OVER 55/45 VALLEY'),
        (sc5, 'CAM_EPIC_02_LockA_18sMaster',  95,  '/tmp/epic_prev_04_s5_f035.png', 'SHOT 2 (F095 / 4.0s) — COASTAL RIVER, BRIDGE & SKYLINE'),
        (sc5, 'CAM_EPIC_02_LockA_18sMaster',  175, '/tmp/epic_prev_05_s5_f145.png', 'SHOT 2 (F175 / 7.3s) — BANK OVER FOUNTAIN & MODERN CITY'),
        (sc5, 'CAM_EPIC_02_LockA_18sMaster',  248, '/tmp/epic_prev_06_s5_f235.png', 'SHOT 2 (F248 / 10.3s) — FOOTBALL PITCH & TERRACOTTA VILLAS'),
        (sc5, 'CAM_EPIC_02_LockA_18sMaster',  340, '/tmp/epic_prev_07_s5_f340.png', 'SHOT 2 (F340 / 14.2s) — SHAJAREH SCHOOL & MURAL GATE'),
        (sc5, 'CAM_EPIC_02_LockA_18sMaster',  378, '/tmp/epic_prev_08_s5_f378.png', 'SHOT 2 (F378 / 15.8s) — BOULEVARD & MOVING TRAFFIC'),
        (sc5, 'CAM_EPIC_02_LockA_18sMaster',  418, '/tmp/epic_prev_09_s5_f418.png', 'SHOT 2 (F418 / 17.4s) — SMOKING AFTERMATH FINALE'),
    ]

    for sc, cam_name, fr, out_p, label in jobs:
        bpy.context.window.scene = sc
        sc.camera = bpy.data.objects[cam_name]
        sc.frame_set(fr)
        t0 = time.time()
        sc.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print(f'PREV_RENDER | {os.path.basename(out_p)} | {time.time() - t0:.2f}s', flush=True)

    # Assemble crisp 3x3 contact sheet
    cw, ch, pad, bar_h = 640, 291, 14, 28
    sheet = Image.new('RGB', (3 * cw + 4 * pad, 3 * (ch + bar_h) + 4 * pad), (10, 12, 16))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf', 13)
    except Exception:
        font = ImageFont.load_default()
    for idx, (_, _, _, img_p, label) in enumerate(jobs):
        r, c = divmod(idx, 3)
        x0 = pad + c * (cw + pad)
        y0 = pad + r * (ch + bar_h + pad)
        im = Image.open(img_p).convert('RGB').resize((cw, ch), Image.Resampling.LANCZOS)
        sheet.paste(im, (x0, y0))
        dr.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + bar_h], fill=(18, 22, 28))
        dr.text((x0 + 8, y0 + ch + 6), label, fill=(230, 234, 240), font=font)
    sheet_path = '/tmp/epic_preview_sheet.png'
    sheet.save(sheet_path)
    print('PREVIEW_SHEET_SAVED:', sheet_path, flush=True)


def _encode_mp4(frame_dir, start_frame, out_mp4):
    pattern = os.path.join(frame_dir, 'frame_%04d.png')
    cmd = [
        'ffmpeg', '-y', '-loglevel', 'error',
        '-framerate', str(FPS),
        '-start_number', str(start_frame),
        '-i', pattern,
        '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1',
        '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium',
        '-movflags', '+faststart',
        out_mp4,
    ]
    subprocess.run(cmd, check=True)


def render_epic_videos(only=None):
    """Render both new full-length cinema video masters directly into 2/Shajareh_Video_Shots/
    without overwriting any existing files (00..08.mp4 stay 100% untouched!).
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(TMP_ROOT, exist_ok=True)

    sc4 = bpy.data.scenes['EPIC_Onboard_AftLaunch']
    sc5 = bpy.data.scenes['EPIC_18s_ExtendedFlight']
    _setup_eevee(sc4, res=(RES_W, RES_H), samples=14, vol_samples=48, vol_tile='4', shutter=0.34)
    _setup_eevee(sc5, res=(RES_W, RES_H), samples=12, vol_samples=32, vol_tile='8', shutter=0.34)

    jobs = [
        ('shot1', '09_BIG_SHOT1_OnboardAftLaunch_6s.mp4', sc4, 'CAM_EPIC_01_OnboardAftLaunch', 1, 144,
         'Big Shot 1 (Ref 1 Camera) — Onboard Aft Launch, Blue-White Plasma & RK4 Gravity-Turn Ascent'),
        ('shot2', '10_BIG_SHOT2_EpicLockedNose_18s_3xWorld.mp4', sc5, 'CAM_EPIC_02_LockA_18sMaster', 1, 432,
         'Big Shot 2 (Ref 2 Lock A, 18s, 3.2x Path) — 0.25x-Proof Flight Over 55/45 Populated World & Aftermath'),
    ]

    done_rows = []
    t_all = time.time()
    for (tag, mp4_name, sc, cam_name, f0, f1, desc) in jobs:
        if only and tag != only:
            continue
        t0 = time.time()
        bpy.context.window.scene = sc
        sc.camera = bpy.data.objects[cam_name]
        fdir = os.path.join(TMP_ROOT, tag)
        if os.path.exists(fdir):
            shutil.rmtree(fdir)
        os.makedirs(fdir, exist_ok=True)
        n_tot = f1 - f0 + 1
        for fr in range(f0, f1 + 1):
            sc.frame_set(fr)
            sc.render.filepath = os.path.join(fdir, f'frame_{fr:04d}.png')
            bpy.ops.render.render(write_still=True)
            if fr % 24 == 0 or fr == f1:
                el = time.time() - t0
                print(f'PROGRESS | {mp4_name} | {fr - f0 + 1}/{n_tot} frames ({el:.1f}s)', flush=True)
        out_mp4 = os.path.join(OUT_DIR, mp4_name)
        _encode_mp4(fdir, f0, out_mp4)
        shutil.rmtree(fdir, ignore_errors=True)
        dt_s = time.time() - t0
        mb = os.path.getsize(out_mp4) / (1024 * 1024)
        dur = n_tot / FPS
        done_rows.append((mp4_name, sc.name, cam_name, f'{f0}..{f1}', f'{dur:.1f}s', f'{mb:.2f} MB', desc))
        print(f'EPIC_VIDEO_DONE | {mp4_name} | {n_tot}f ({dur:.1f}s) | {mb:.2f} MB | rendered in {dt_s/60.0:.1f} min', flush=True)

    # Append new rows cleanly to 2/Shajareh_Video_Shots/README.md without deleting rows 00..08!
    readme_p = os.path.join(OUT_DIR, 'README.md')
    if os.path.exists(readme_p) and done_rows:
        with open(readme_p, 'r') as f:
            existing = f.read().splitlines()
        new_names = {r[0] for r in done_rows}
        filtered = [ln for ln in existing if not any(f'`{nm}`' in ln for nm in new_names)]
        for row in done_rows:
            filtered.append(f'| `{row[0]}` | `{row[1]}` | `{row[2]}` | `{row[3]}` | {row[4]} | {row[5]} | {row[6]} |')
        with open(readme_p, 'w') as f:
            f.write('\n'.join(filtered) + '\n')

    shutil.rmtree(TMP_ROOT, ignore_errors=True)
    print(f'ALL_EPIC_VIDEOS_COMPLETE | total elapsed {(time.time() - t_all)/60.0:.1f} min', flush=True)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--audit', action='store_true')
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--render-videos', action='store_true')
    ap.add_argument('--only', type=str, default=None, choices=('shot1', 'shot2'))
    args = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=BLEND)
    _enhance_eevee_epic_scenes()

    if args.audit:
        run_physics_and_math_audit()
    if args.preview:
        render_lookdev_preview()
    if args.render_videos:
        render_epic_videos(only=args.only)


if __name__ == '__main__':
    main()
