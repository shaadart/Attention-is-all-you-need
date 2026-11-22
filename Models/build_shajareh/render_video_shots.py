#!/usr/bin/env python3
"""Render all 8 clean 24fps H.264 cinema video shots (.mp4) from Models/Shajareh_Tayyebeh_Strike.blend
directly into video/shajareh/video_shots/ using headless Blender 5.2 EEVEE + AgX + ffmpeg mastering.

Leaves Models/Shajareh_Tayyebeh_Strike.blend completely untouched (Cycles 2.5K master preset intact).
"""
import math
import os
import shutil
import subprocess
import sys
import time
from math import radians as rad
import bpy
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
BLEND = os.path.join(REPO, 'Models', 'Shajareh_Tayyebeh_Strike.blend')
OUT_DIR = os.path.join(REPO, 'video', 'shajareh', 'video_shots')
TMP_ROOT = '/tmp/shj_video_frames'

RES_W, RES_H = 1152, 524  # Crisp 2.20:1 Panavision Cinema HD (even dims for H.264 yuv420p)
FPS = 24


def _setup_eevee_cinema(sc, samples=14, vol_samples=24, motion_blur=True, shutter=0.34):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = RES_W
    sc.render.resolution_y = RES_H
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = 'PNG'
    sc.render.use_motion_blur = motion_blur
    sc.render.motion_blur_shutter = shutter

    ee = sc.eevee
    ee.taa_render_samples = samples
    ee.use_raytracing = False
    ee.shadow_resolution_scale = 0.72
    ee.volumetric_tile_size = '8'
    ee.volumetric_samples = vol_samples
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass


def _enhance_eevee_materials_and_sun():
    """Tune sapphire glass & add physical EEVEE directional sun lamps matching Cycles MULTIPLE_SCATTERING sky
    (EEVEE does not cast crisp directional shadows from world sky discs alone).
    """
    # 1. Crystal-clear sapphire seeker dome in EEVEE so gold Cassegrain optics & red laser eye shine right through!
    m_sap = bpy.data.materials.get('MAT_RKT_SapphireDome')
    if m_sap and m_sap.use_nodes:
        p = next((n for n in m_sap.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p:
            p.inputs['Alpha'].default_value = 0.24
            p.inputs['Roughness'].default_value = 0.02
            p.inputs['Coat Weight'].default_value = 0.85
        try:
            m_sap.surface_render_method = 'BLENDED'
        except Exception:
            pass

    # 2. Match golden-hour sun shadows in MAIN_Shajareh_Sequence (F1..180 warm raking sun -> F181..240 off)
    sc_m = bpy.data.scenes['MAIN_Shajareh_Sequence']
    sun_d = bpy.data.lights.new('LGT_EEVEE_MorningSun', 'SUN')
    sun_d.energy = 3.8
    sun_d.color = (1.0, 0.88, 0.72)
    sun_d.angle = rad(1.1)
    sun_o = bpy.data.objects.new('LGT_EEVEE_MorningSun', sun_d)
    sc_m.collection.objects.link(sun_o)
    # Match sky sun elevation 16.5 deg, azimuth 124 deg
    d_sun = V((math.sin(rad(124.0)) * math.cos(rad(16.5)),
               math.cos(rad(124.0)) * math.cos(rad(16.5)),
               math.sin(rad(16.5)))).normalized()
    sun_o.rotation_mode = 'QUATERNION'
    sun_o.rotation_quaternion = (-d_sun).to_track_quat('-Z', 'Y')
    sun_d.energy = 3.8
    sun_d.keyframe_insert('energy', frame=1)
    sun_d.keyframe_insert('energy', frame=180)
    sun_d.energy = 0.0
    sun_d.keyframe_insert('energy', frame=181)
    sun_d.keyframe_insert('energy', frame=240)
    # Keep world overcast shadow fill crisp in EEVEE
    ov_l = bpy.data.objects.get('LGT_Overcast_SoftKey')
    if ov_l and ov_l.data:
        ov_l.data.angle = rad(14.0)

    # 3. Match dramatic low backlit golden sun in LAUNCH_Rocket_Ignition
    sc_l = bpy.data.scenes['LAUNCH_Rocket_Ignition']
    lsun_d = bpy.data.lights.new('LGT_EEVEE_LaunchSun', 'SUN')
    lsun_d.energy = 2.8
    lsun_d.color = (1.0, 0.80, 0.56)
    lsun_d.angle = rad(1.4)
    lsun_o = bpy.data.objects.new('LGT_EEVEE_LaunchSun', lsun_d)
    sc_l.collection.objects.link(lsun_o)
    d_ls = V((math.sin(rad(212.0)) * math.cos(rad(9.5)),
              math.cos(rad(212.0)) * math.cos(rad(9.5)),
              math.sin(rad(9.5)))).normalized()
    lsun_o.rotation_mode = 'QUATERNION'
    lsun_o.rotation_quaternion = (-d_ls).to_track_quat('-Z', 'Y')


def _animate_cutaway_dolly(sc_ins):
    """Add a smooth 60-frame studio camera glide along the entire 5.40m internal aerospace cutaway."""
    cam = bpy.data.objects['CAM_STU_01_FullInternalCutaway']
    sc_ins.frame_start = 1
    sc_ins.frame_end = 60
    keys = [
        (1,  (-4.2, -2.55, 1.55), (0.0, -2.10, 0.82)),
        (30, (-5.8,  0.00, 2.20), (0.0,  0.00, 0.80)),
        (60, (-4.3,  2.35, 1.60), (0.0,  1.95, 0.82)),
    ]
    cam.rotation_mode = 'QUATERNION'
    for fr, pos, tgt in keys:
        cam.location = V(pos)
        cam.rotation_quaternion = (V(tgt) - V(pos)).normalized().to_track_quat('-Z', 'Y')
        cam.keyframe_insert('location', frame=fr)
        cam.keyframe_insert('rotation_quaternion', frame=fr)
    sc_ins.camera = cam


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


def render_all_videos():
    os.makedirs(OUT_DIR, exist_ok=True)
    if os.path.exists(TMP_ROOT):
        shutil.rmtree(TMP_ROOT)
    os.makedirs(TMP_ROOT, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=BLEND)
    _enhance_eevee_materials_and_sun()

    sc_main = bpy.data.scenes['MAIN_Shajareh_Sequence']
    sc_lch = bpy.data.scenes['LAUNCH_Rocket_Ignition']
    sc_ins = bpy.data.scenes['INSPECT_Rocket_Engineering']
    _animate_cutaway_dolly(sc_ins)

    _setup_eevee_cinema(sc_main, samples=12, vol_samples=24, motion_blur=True, shutter=0.34)
    _setup_eevee_cinema(sc_lch, samples=18, vol_samples=28, motion_blur=True, shutter=0.40)
    _setup_eevee_cinema(sc_ins, samples=16, vol_samples=16, motion_blur=False, shutter=0.0)

    # All 8 clean animated cinema video shots!
    video_jobs = [
        ('01_Launch_Shot1_LowPadBlast.mp4',          sc_lch,  'CAM_LCH_01_LowPadBlast',         18,  72, 'Launch Shot 1 — Low Blast Apron Ignition & Rail Liftoff'),
        ('02_Launch_Shot2_WideDesertLiftoff.mp4',    sc_lch,  'CAM_LCH_02_WideDesertLiftoff',   20,  76, 'Launch Shot 2 — Wide Telephoto Desert Liftoff & Fire Trail'),
        ('03_LockA_CenterSymmetry_FullSequence.mp4', sc_main, 'CAM_01A_LOCK_CenterSymmetry',     1, 240, 'Lock A (Center Symmetry) — Complete 10s Flight & Aftermath Shift'),
        ('04_LockB_ThreeQuarterCheek_Shot.mp4',      sc_main, 'CAM_01B_LOCK_TightThreeQuarter', 145, 225, 'Lock B (3/4 Cheek Lock) — School Approach -> Overcast Aftermath'),
        ('05_LockC_LowBellyChin_Shot.mp4',           sc_main, 'CAM_01C_LOCK_LowHeroicUnderNose',145, 225, 'Lock C (Low Chin Lock) — Monumental Belly View -> Smoking Ruins'),
        ('06_Russo_DorsalDive_Approach.mp4',         sc_main, 'CAM_08_Russo_DorsalDive',        105, 165, 'Russo Brothers Dorsal Pursuit — High-G Rollout & School Dive'),
        ('07_Rocket_HeroProfile_HotFire.mp4',        sc_main, 'CAM_05_Rocket_HeroProfile',       45, 105, 'Hero Rocket Exterior — Roaring Fire, Hot Nozzle, Sparks & Jitter'),
        ('08_Rocket_InternalCutaway_Glide.mp4',      sc_ins,  'CAM_STU_01_FullInternalCutaway',   1,  60, 'Internal Engineering Cutaway — End-to-End 5.4m Studio Glide'),
    ]

    exported = []
    t_all = time.time()
    for (mp4_name, sc, cam_name, f0, f1, desc) in video_jobs:
        t0 = time.time()
        bpy.context.window.scene = sc
        sc.camera = bpy.data.objects[cam_name]
        fdir = os.path.join(TMP_ROOT, mp4_name.replace('.mp4', ''))
        os.makedirs(fdir, exist_ok=True)
        for fr in range(f0, f1 + 1):
            sc.frame_set(fr)
            sc.render.filepath = os.path.join(fdir, f'frame_{fr:04d}.png')
            bpy.ops.render.render(write_still=True)
        out_mp4 = os.path.join(OUT_DIR, mp4_name)
        _encode_mp4(fdir, f0, out_mp4)
        shutil.rmtree(fdir, ignore_errors=True)
        dt = time.time() - t0
        mb = os.path.getsize(out_mp4) / (1024 * 1024)
        dur = (f1 - f0 + 1) / FPS
        exported.append((mp4_name, sc.name, cam_name, f'{f0}..{f1}', f'{dur:.1f}s', f'{mb:.2f} MB', desc))
        print(f'VIDEO_DONE | {mp4_name} | {f1-f0+1}f ({dur:.1f}s) | {mb:.2f} MB | rendered in {dt:.1f}s', flush=True)

    # Concatenate a clean seamless Master Edit Reel (Launch 1 -> Launch 2 -> Hero Fire -> Dorsal Dive -> Lock A Full -> Cutaway)
    reel_order = [
        '01_Launch_Shot1_LowPadBlast.mp4',
        '02_Launch_Shot2_WideDesertLiftoff.mp4',
        '07_Rocket_HeroProfile_HotFire.mp4',
        '06_Russo_DorsalDive_Approach.mp4',
        '03_LockA_CenterSymmetry_FullSequence.mp4',
        '08_Rocket_InternalCutaway_Glide.mp4',
    ]
    concat_txt = os.path.join(TMP_ROOT, 'reel_list.txt')
    with open(concat_txt, 'w') as f:
        for fn in reel_order:
            p = os.path.join(OUT_DIR, fn)
            f.write(f"file '{p}'\n")
    reel_mp4 = os.path.join(OUT_DIR, '00_MASTER_REEL_Edited_Sequence.mp4')
    subprocess.run([
        'ffmpeg', '-y', '-loglevel', 'error',
        '-f', 'concat', '-safe', '0', '-i', concat_txt,
        '-c', 'copy', '-movflags', '+faststart', reel_mp4,
    ], check=True)
    shutil.rmtree(TMP_ROOT, ignore_errors=True)
    reel_mb = os.path.getsize(reel_mp4) / (1024 * 1024)
    print(f'MASTER_REEL_DONE | {reel_mp4} | {reel_mb:.2f} MB | total elapsed {(time.time()-t_all)/60.0:.1f} min', flush=True)

    # Write clean README manifest inside 2/Shajareh_Video_Shots/
    lines = [
        '# Shajareh Tayyebeh — Exported Video Shots (24 fps H.264 MP4)',
        '',
        f'Clean borderless `{RES_W}x{RES_H}` (`2.20:1` Panavision Cinema HD, `24 fps`, H.264 High Profile `-crf 17`) video shots rendered from `Models/Shajareh_Tayyebeh_Strike.blend`.',
        '',
        '- **`00_MASTER_REEL_Edited_Sequence.mp4`** — Complete assembled edit (`Launch 1 -> Launch 2 -> Hero Fire -> Russo Dorsal Dive -> Lock A Full 10s Sequence -> Internal Cutaway`)',
        '',
        '| File | Scene | Camera | Frames | Duration | Size | Description |',
        '|---|---|---|---|---|---|---|',
    ]
    for row in exported:
        lines.append(f'| `{row[0]}` | `{row[1]}` | `{row[2]}` | `{row[3]}` | {row[4]} | {row[5]} | {row[6]} |')
    with open(os.path.join(OUT_DIR, 'README.md'), 'w') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    render_all_videos()
