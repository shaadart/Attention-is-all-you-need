"""Build Track 1 ('Training Data') cinematic Blender file from Models/Attention_Trilogy_Master.blend.

Usage:
    blender -b Models/Attention_Trilogy_Master.blend -P _video/track1/build_track1_blend.py

Produces:
    _video/track1/dataset/_slides_4x3/t1_slide_atlas.jpg   (gitignored archival 8x9 slide atlas)
    _video/track1/dataset/_slides_4x3/slide_meta.json      (gitignored per-slide RGB/luma/event manifest)
    _video/track1/Track1_Training_Data.blend               (self-contained Track 1 scene + T0/T1 library)
"""
import csv
import json
import math
import os
import xml.etree.ElementTree as ET

import bpy
import numpy as np
from mathutils import Euler, Matrix as Mx, Vector as V
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATASET_DIR = os.path.join(REPO, '_video', 'track1', 'dataset')
SLIDES_DIR = os.path.join(DATASET_DIR, '_slides_4x3')
ATLAS_PATH = os.path.join(SLIDES_DIR, 't1_slide_atlas.jpg')
META_PATH = os.path.join(SLIDES_DIR, 'slide_meta.json')
OUT_BLEND = os.path.join(REPO, '_video', 'track1', 'Track1_Training_Data.blend')
ARDOUR_PATH = os.path.join(REPO, '1', 'Training_Data_v4', 'Training_Data_v4_phase6.ardour')
WAV_PATH = os.path.join(REPO, '1', 'Training_Data_v4', 'export', 'T1_phase6_preview_your_mix_plus_inner.wav')
FONT_PATH = os.path.join(REPO, 'Fonts', 'dist', 'AIAYN-Monitor16.ttf')
FALLBACK_FONT = '/usr/share/fonts/liberation/LiberationMono-Bold.ttf'

FPS = 24
FRAME_END = 4020  # 167.450 s @ 24 fps
COLS, ROWS = 8, 9
CELL_W, CELL_H = 512, 384


# ---------------------------------------------------------------------------
# 1. Exact Ardour TempoMap -> bar/quarter -> second -> 24fps frame
# ---------------------------------------------------------------------------
def load_ardour_timing():
    sclk, ppq = 282240000.0, 1920.0
    root = ET.parse(ARDOUR_PATH).getroot()
    tempos = []
    for el in root.find('TempoMap').iter('Tempo'):
        qp = el.attrib['quarters'].split(':')
        q = float(qp[0]) + (float(qp[1]) / ppq if len(qp) > 1 else 0.0)
        tempos.append((q, float(el.attrib['npm']), float(el.attrib['sclock']) / sclk))
    tempos.sort()

    def q_to_sec(q):
        idx = 0
        for i, (tq, _, _) in enumerate(tempos):
            if tq <= q + 1e-9:
                idx = i
        tq, bpm, tsec = tempos[idx]
        return tsec + (q - tq) * 60.0 / bpm

    meters = []
    for el in root.find('TempoMap').iter('Meter'):
        qp = el.attrib['quarters'].split(':')
        q = float(qp[0]) + (float(qp[1]) / ppq if len(qp) > 1 else 0.0)
        meters.append((q, int(el.attrib['divisions-per-bar']), int(el.attrib['note-value'])))
    meters.sort()

    bar_q = {}
    q, bar = 0.0, 1
    while q < 353.0 - 1e-6:
        m = meters[0]
        for mm in meters:
            if mm[0] <= q + 1e-9:
                m = mm
        bar_q[bar] = q
        q += m[1] * 4.0 / m[2]
        bar += 1

    def sec_to_fr(s):
        return max(1, min(FRAME_END, round(s * FPS) + 1))

    def bar_fr(b, beat_off=0.0):
        return sec_to_fr(q_to_sec(bar_q[b] + beat_off))

    return q_to_sec, sec_to_fr, bar_fr


# ---------------------------------------------------------------------------
# 2. Archival 4:3 Slide Atlas (70 visually-verified storytelling + documentary slides)
# ---------------------------------------------------------------------------
# Explicit 70-slide chronological narrative arc: every single frame tells a complete
# human story in 1 second on a 4:3 classroom projector (zero tourist landscapes, zero
# watermarks, surgical historical documentary graphic frames at emotional turns).
STORY_SLIDES = [
    # --- Cut 1: Wind-up + Verse 1 + Question (slots 1..13, CAM_01_Tableau_Wide) ---
    ('001', '01_order_'),    # 01. 416 BC Melos: Thucydides parchment ("the strong do what they can")
    ('004', '01_before_'),   # 02. 1492 Taino: women preparing cassava bread (ordinary life)
    ('006', '01_before_'),   # 03. 1626 Kalinago: family outside their hut (Brunias painting)
    ('007', '01_scale_'),    # 04. 1636 Pequot: concentric woodcut of encircled village (targeting diagram)
    ('004', '05_graphic_'),  # 05. 1492 Taino: burning at the stake with priest holding crucifix (Las Casas)
    ('010', '07_order_'),    # 06. 1770 Cape San: Cuvier racial classification grid (humans sorted as data)
    ('011', '06_object_'),   # 07. 1825 Tasmania: Fanny Cochrane Smith singing into wax-cylinder machine
    ('013', '03_graphic_'),  # 08. 1845 Algeria: fires lit at Dahra cave mouth (enfumades)
    ('016', '02_graphic_'),  # 09. 1889 Queensland: "Dispersal" — official word paired with cliff killing
    ('017', '03_face_'),     # 10. 1846 California: Old Yuki woman raising hand in silent mourning (Curtis)
    ('018', '04_face_'),     # 11. 1882 Native American: Tom Torlino before & after Carlisle boarding school
    ('018', '07_object_'),   # 12. 1870s Native American: mountain of bison skulls (engineered starvation)
    ('018', '08_graphic_'),  # 13. 1890 Wounded Knee: Chief Spotted Elk (Big Foot) frozen in the snow

    # --- Cut 2: Chorus 1 (slots 14..21, CAM_02_Portrait_Front34 face reflection) ---
    ('018', '09_graphic_'),  # 14. 1891 Wounded Knee: soldiers lined up along trench mass grave
    ('019', '04_scale_'),    # 15. 1864 Circassian: expelled mountaineers camped beside ruins
    ('020', '04_object_'),   # 16. 1910 Putumayo: enslaved boys bent under 75kg rubber baskets
    ('021', '04_graphic_'),  # 17. 1886 Selk'nam: Julius Popper's men posing with rifles over fallen man
    ('022', '02_face_'),     # 18. 1904 Congo: Nsala staring at his 5-year-old daughter's remains
    ('022', '04_graphic_'),  # 19. 1900 Congo: three young boys holding up amputated wrists
    ('023', '04_place_'),    # 20. 1891 Hazara: two blue-veiled women passing empty Bamiyan Buddha niche
    ('024', '02_face_'),     # 21. 1904 Herero & Nama: chained prisoners staring straight into camera

    # --- Cut 3: The Feed Deluge (slots 22..54, 33 rapid icons on CAM_03_Screen_Axis!) ---
    ('024', '04_scale_'),    # 22. 1907 Herero & Nama: prisoners packed in open railcars
    ('025', '01_scale_'),    # 23. 1914 Greek: women in black watching expulsion boats leave shore
    ('025', '06_graphic_'),  # 24. 1922 Greek: Great Fire of Smyrna engulfing the harbor
    ('026', '04_face_'),     # 25. 1918 Sayfo: Assyrian mother carrying child in flight, looking back
    ('027', '04_scale_'),    # 26. 1915 Armenian: column of men marched down quiet street under rifles
    ('027', '06_graphic_'),  # 27. 1915 Armenian: mother kneeling beside her dead child in barren field
    ('028', '01_before_'),   # 28. 1929 Libya: Omar Mukhtar teaching young boys in a classroom
    ('030', '04_order_'),    # 29. 1933 Holodomor: activists digging hidden family grain from earth
    ('030', '02_graphic_'),  # 30. 1933 Holodomor: starved body on Kharkiv sidewalk as passerby walks past
    ('030', '07_scale_'),    # 31. 1933 Holodomor: desperate families clinging to train roof
    ('033', '01_face_'),     # 32. 1938 Dersim: lost children huddled on rocky hillside
    ('034', '07_object_'),   # 33. 1937 Nanjing: small cluster of coat buttons from mass grave
    ('035', '01_face_'),     # 34. 1943 Poland: Czeslawa Kwoka (14) 3-angle Auschwitz biometric mugshot
    ('036', '02_face_'),     # 35. 1944 Romani: Settela Steinbach peering out deportation train slit
    ('036', '05_order_'),    # 36. 1938 Romani: scientist measuring woman's skull with metal calipers
    ('037', '03_face_'),     # 37. 1942 Leningrad: grandmother pulling starving man on snow sled
    ('037', '05_object_'),   # 38. 1942 Leningrad: Tanya Savicheva's child diary beside her portrait
    ('038', '03_face_'),     # 39. 1943 Holocaust: Warsaw Ghetto boy with raised hands (Stroop Report)
    ('038', '07_graphic_'),  # 40. 1941 Holocaust: "The Last Jew in Vinnitsa" (pistol at pit edge)
    ('038', '05_scale_'),    # 41. 1944 Holocaust: selection ramp at Auschwitz-Birkenau
    ('038', '08_graphic_'),  # 42. 1944 Holocaust: clandestine Sonderkommando photo in birch grove
    ('038', '09_graphic_'),  # 43. 1945 Holocaust: Bergen-Belsen mass grave at liberation
    ('038', '10_object_'),   # 44. 1945 Holocaust: corridor of 800,000 shoes at Majdanek
    ('038', '12_order_'),    # 45. 1944 Holocaust: Baer, Mengele & Hoess laughing on bridge (SOLO PEAK F6!)
    ('038', '14_place_'),    # 46. 1944 Holocaust: RAF aerial photo of Auschwitz (machine vision overhead)
    ('038', '15_after_'),    # 47. 1945 Holocaust: child survivors standing behind barbed wire
    ('039', '02_face_'),     # 48. 1942 NDH Croatia: tiny children separated from mothers at Stara Gradiska
    ('040', '06_object_'),   # 49. 1943 Yugoslavia: empty wooden baby cradle held up in courtroom
    ('041', '02_face_'),     # 50. 1944 Soviet deportations: Ingush parents mourning in frozen exile
    ('042', '03_face_'),     # 51. 1943 Bengal: father, tiny son & skeletal cow foraging in dirt
    ('044', '02_order_'),    # 52. 1983 Sri Lanka: armed soldiers casually on break after Black July riots
    ('046', '02_face_'),     # 53. 1962-96 Guatemala: families carrying coffins along misty mountain ridge
    ('048', '01_face_'),     # 54. 1968 Biafra: lone starved child sitting on wooden bench

    # --- Cut 4 Crack reboot (55) + Cut 5 Gold Stars 2/4 clinical march (56..63) ---
    ('051', '03_order_'),    # 55. 1975 East Timor: Ford, Kissinger & Suharto smiling over coffee
    ('052', '01_face_'),     # 56. 1978 Cambodia: mother & baby facing S-21 intake camera
    ('052', '02_scale_'),    # 57. 1978 Cambodia: grid wall of numbered S-21 portraits (dataset wall)
    ('053', '04_face_'),     # 58. 1982 Sabra & Shatila: lone medic digging through collapsed ruins
    ('055', '01_graphic_'),  # 59. 1988 Halabja: Omer Khawar dead in street still shielding his baby
    ('055', '04_object_'),   # 60. 1988 Anfal: mud-caked tiny green child sandals beside flowers
    ('056', '04_graphic_'),  # 61. 1988 Isaaq: blindfolded bound prisoner facing empty hillside
    ('057', '02_face_'),     # 62. 1992 Bosnia: lone man running through snow across sniper alley
    ('057', '04_place_'),    # 63. 1995 Bosnia: 1984 Olympic stadium turned into white forest of graves

    # --- Cut 6 Chorus 2 Bells Climax (64..65 — held long on 85mm eye reflection) ---
    ('059', '05_place_'),    # 64. 1994 Rwanda: church sanctuary altar draped in victims' clothes
    ('059', '02_scale_'),    # 65. 1994 Rwanda: endless color river of refugees carrying everything they own

    # --- Cut 7 The Prediction "now I know" (66..70 -> 71 blank, LONG HELD ON CAM_03_Screen_Axis!) ---
    ('066', '04_order_'),    # 66. 2020 Uyghur: leaked Karakax detention spreadsheet (humans -> rows)
    ('067', '07_object_'),   # 67. 2022 Tigray: destroyed children's playground swings (foreshadows Track 2!)
    ('069', '09_graphic_'),  # 68. 2023 Gaza: young man sitting in quiet grief beside white shrouds
    ('069', '04_face_'),     # 69. 2024 Gaza: tiny girl in red walking alone down grey ruins
    ('070', '02_face_'),     # 70. 2025 Sudan: young girl in Daba Nayra camp staring straight into lens
]


def build_slide_atlas():
    os.makedirs(SLIDES_DIR, exist_ok=True)
    idx_rows = {r['id']: r for r in csv.DictReader(open(os.path.join(DATASET_DIR, 'index.csv')))}
    img_rows = list(csv.DictReader(open(os.path.join(DATASET_DIR, 'images.csv'))))
    by_id = {}
    for r in img_rows:
        by_id.setdefault(r['file'].split('/')[0].split('_')[0], []).append(r)

    picked = []
    for eid, pref in STORY_SLIDES:
        ev = idx_rows[eid]
        matches = [c for c in by_id.get(eid, []) if os.path.basename(c['file']).startswith(pref)]
        assert matches, f'Story pick not found: {eid}/{pref}'
        rec = matches[0]
        fp = os.path.join(DATASET_DIR, 'entries', rec['file'])
        assert os.path.exists(fp) and os.path.getsize(fp) > 2000, f'Missing file: {fp}'
        picked.append((ev, rec, fp))

    assert len(picked) == 70, f'Expected 70 slides, got {len(picked)}'

    font_file = FONT_PATH if os.path.exists(FONT_PATH) else FALLBACK_FONT
    font = ImageFont.truetype(font_file, 13)

    # Precompute soft radial slide-projector vignette
    yy, xx = np.mgrid[0:CELL_H, 0:CELL_W].astype(np.float32)
    rx = (xx - CELL_W * 0.5) / (CELL_W * 0.52)
    ry = (yy - (CELL_H - 18) * 0.5) / ((CELL_H - 18) * 0.52)
    vig = np.clip(1.0 - 0.24 * (rx * rx + ry * ry), 0.62, 1.0)

    atlas = Image.new('RGB', (COLS * CELL_W, ROWS * CELL_H), (5, 6, 8))
    meta = []

    def place_cell(slot, cell_img, info):
        col, row = slot % COLS, slot // COLS
        atlas.paste(cell_img, (col * CELL_W, row * CELL_H))
        arr = np.asarray(cell_img, dtype=np.float32) / 255.0
        # Sample inner image area for authentic screen-bounce RGB and luminance
        inner = arr[16:CELL_H - 34, 18:CELL_W - 18]
        rgb = inner.mean(axis=(0, 1)).tolist()
        luma = float(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])
        meta.append({
            'slot': slot,
            'rgb': [round(x, 4) for x in rgb],
            'luma': round(luma, 4),
            **info,
        })

    # Slot 0: projector OFF (near-black cloth)
    place_cell(0, Image.new('RGB', (CELL_W, CELL_H), (4, 5, 7)), {'kind': 'off', 'label': 'OFF'})

    # Slots 1..70: chronological archival slides
    mx, my_top, my_bot = 16, 14, 34
    vw, vh = CELL_W - 2 * mx, CELL_H - my_top - my_bot
    for slot_idx, (ev, rec, fp) in enumerate(picked, start=1):
        with Image.open(fp) as src:
            im = src.convert('RGB')
            sw, sh = im.size
            # Fit cleanly inside 4:3 gate without cropping faces; slight fill up to 1.18x for near-4:3 shots
            scale_fit = min(vw / sw, vh / sh)
            scale_fill = max(vw / sw, vh / sh)
            scale = scale_fill if (scale_fill / scale_fit) <= 1.20 else scale_fit
            nw, nh = max(1, round(sw * scale)), max(1, round(sh * scale))
            im = im.resize((nw, nh), Image.Resampling.LANCZOS)
            if nw > vw or nh > vh:
                left = max(0, (nw - vw) // 2)
                # Bias vertical crop slightly upward so portraits keep eyes/heads intact
                top = max(0, int((nh - vh) * 0.25))
                im = im.crop((left, top, left + min(vw, nw), top + min(vh, nh)))

            # Subtle archival silver-halide / vintage slide film grade
            im = ImageEnhance.Color(im).enhance(0.68)
            im = ImageEnhance.Contrast(im).enhance(1.12)
            im = ImageEnhance.Brightness(im).enhance(0.95)

            cell = Image.new('RGB', (CELL_W, CELL_H), (11, 11, 13))
            px = mx + (vw - im.width) // 2
            py = my_top + (vh - im.height) // 2
            cell.paste(im, (px, py))

            # Apply warm projector bulb & lens vignette across slide gate
            arr = np.asarray(cell, dtype=np.float32)
            arr[..., 0] *= 1.03 * vig
            arr[..., 1] *= 1.00 * vig
            arr[..., 2] *= 0.94 * vig
            cell = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

            # Subtle cardboard slide-mount metadata stamp in bottom border
            draw = ImageDraw.Draw(cell)
            draw.rectangle([mx - 1, my_top - 1, mx + vw, my_top + vh], outline=(28, 28, 30), width=1)
            label = f'{ev["year_label"]}  ·  {ev["place"]}'.upper()
            if len(label) > 54:
                label = label[:51] + '...'
            bbox = draw.textbbox((0, 0), label, font=font)
            tw = bbox[2] - bbox[0]
            draw.text(((CELL_W - tw) // 2, CELL_H - 24), label, fill=(138, 134, 124), font=font)

            place_cell(slot_idx, cell, {
                'kind': 'event',
                'id': ev['id'],
                'year': ev['year_label'],
                'place': ev['place'],
                'name': ev['name'],
                'role': rec['role'],
                'file': rec['file'],
            })

    # Slot 71: illuminated blank warm-white projector slide gate
    blank = np.zeros((CELL_H, CELL_W, 3), dtype=np.float32)
    blank[my_top:my_top + vh, mx:mx + vw, 0] = 232.0
    blank[my_top:my_top + vh, mx:mx + vw, 1] = 226.0
    blank[my_top:my_top + vh, mx:mx + vw, 2] = 212.0
    rng = np.random.default_rng(4417)
    grain = rng.normal(0.0, 2.2, (CELL_H, CELL_W, 1)).astype(np.float32)
    blank = np.clip((blank + grain) * vig[..., None], 8, 255).astype(np.uint8)
    blank_img = Image.fromarray(blank).filter(ImageFilter.GaussianBlur(radius=0.4))
    place_cell(71, blank_img, {'kind': 'blank', 'label': 'BLANK GATE'})

    atlas.save(ATLAS_PATH, quality=92, subsampling=0)
    with open(META_PATH, 'w') as f:
        json.dump(meta, f, indent=1)
    print(f'ATLAS written: {ATLAS_PATH} ({atlas.size}, 72 slots)')
    return meta


# ---------------------------------------------------------------------------
# 3. Blender 5.2 animation & shader helpers
# ---------------------------------------------------------------------------
def iter_fcurves(idblock):
    ad = getattr(idblock, 'animation_data', None)
    if not ad or not ad.action:
        return
    act = ad.action
    if hasattr(act, 'layers'):
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        yield fc
    elif hasattr(act, 'fcurves'):
        for fc in act.fcurves:
            yield fc


def set_interp(idblock, interp='BEZIER', data_path_sub=None):
    for fc in iter_fcurves(idblock):
        if data_path_sub and data_path_sub not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def key_val(node_output, frame, val):
    node_output.default_value = float(val)
    node_output.keyframe_insert('default_value', frame=frame)


def look_at_mx(pos, target, roll_deg=0.0):
    d = (V(target) - V(pos)).normalized()
    q = d.to_track_quat('-Z', 'Y')
    return Mx.Translation(pos) @ q.to_matrix().to_4x4() @ Mx.Rotation(math.radians(roll_deg), 4, 'Z')


def move_to_coll(obj, dst_coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    dst_coll.objects.link(obj)


def collect_hierarchy(root_obj):
    out = [root_obj]
    for ch in root_obj.children:
        out.extend(collect_hierarchy(ch))
    return out


# ---------------------------------------------------------------------------
# 4. Main Track 1 scene assembly
# ---------------------------------------------------------------------------
def main():
    meta = build_slide_atlas()
    q_to_sec, sec_to_fr, bar_fr = load_ardour_timing()

    # Keep T1_Classroom + ASSETS (T0_Shared & T1_TrackI_Classroom only); drop T2 & T3
    for sname in ('T2_OpsRoom', 'T3_Aftermath'):
        if sname in bpy.data.scenes:
            bpy.data.scenes.remove(bpy.data.scenes[sname])
    for cname in ('T2_TrackII_OpsRoom', 'T3_TrackIII_Aftermath'):
        c = bpy.data.collections.get(cname)
        if c:
            for o in list(c.all_objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c)
    if 'ASSETS' in bpy.data.scenes:
        bpy.data.scenes['ASSETS'].name = 'ASSETS_T0_T1_Library'
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    sc = bpy.data.scenes['T1_Classroom']
    bpy.context.window.scene = sc
    sc.frame_start = 1
    sc.frame_end = FRAME_END
    sc.render.fps = FPS
    sc.render.resolution_x = 3840
    sc.render.resolution_y = 2880
    sc.render.resolution_percentage = 50  # 1920x1440 master 4:3; switch to 100% for UHD
    sc.sync_mode = 'AUDIO_SYNC'
    sc.use_audio_scrub = True
    sc.timeline_markers.clear()

    stage_root = bpy.data.collections['T1_Classroom_STAGE']
    cam_coll = bpy.data.collections['T1_Classroom_Cameras']
    lgt_coll = bpy.data.collections['T1_Classroom_Lights']

    # Preserve reference cameras & unused Bible props cleanly in hidden sub-collections
    ref_cam_coll = bpy.data.collections.new('T1_Classroom_RefCameras')
    stage_root.children.link(ref_cam_coll)
    for o in list(cam_coll.objects):
        move_to_coll(o, ref_cam_coll)

    unused_coll = bpy.data.collections.new('T1_Classroom_BibleUnused')
    stage_root.children.link(unused_coll)
    unused_roots = ['T0_CHR_HumanHand.001', 'T0_PRP_Flower.001']
    unused_singles = [o.name for o in sc.collection.all_objects if o.name.startswith('T1_UI_SlideLabel_')]
    for nm in unused_roots:
        if nm in bpy.data.objects:
            for ob in collect_hierarchy(bpy.data.objects[nm]):
                move_to_coll(ob, unused_coll)
                ob.hide_viewport = True
                ob.hide_render = True
    for nm in unused_singles:
        ob = bpy.data.objects[nm]
        move_to_coll(ob, unused_coll)
        ob.hide_viewport = True
        ob.hide_render = True

    # Keep fluorescents imported and properly positioned, but OFF (no Bible comedy flash)
    fluoro_pos = ((-1.5, -1.9), (-1.5, 1.9), (1.5, -1.9), (1.5, 1.9))
    for i, (fx, fy) in enumerate(fluoro_pos, start=1):
        fl = bpy.data.objects.get(f'T1_LGT_Fluorescent_{i}')
        if fl:
            fl.matrix_basis = look_at_mx((fx, fy, 2.9), (fx, fy, 0.0))
            fl.hide_viewport = True
            fl.hide_render = True
            move_to_coll(fl, unused_coll)
    for o in sc.collection.all_objects:
        if o.name.startswith('Classroom_Tubes'):
            o['on'] = 0.0

    # Lower open desk lids directly behind robot & in profile sightline so silhouettes stay crisp
    for dname, deg in (('Desk_Rig.007', 4.0), ('Desk_Rig.011', 3.0)):
        dr = bpy.data.objects.get(dname)
        if dr:
            dr.pose.bones['lid'].rotation_euler = (math.radians(deg), 0.0, 0.0)

    # -----------------------------------------------------------------------
    # 5. Wire archival 8x9 slide atlas onto Screen.001 (clean 0..1 UVs)
    # -----------------------------------------------------------------------
    scr = bpy.data.objects['Screen.001']
    scr.data = scr.data.copy()
    scr.data.name = 'Screen_Projected_Mesh'
    # Assign exact upright [0..1] UVs to the 4 white cloth polygons (X in [-0.86..+0.86], Z in [1.16..2.42])
    uv_layer = scr.data.uv_layers[0]
    white_mat_idx = next(i for i, m in enumerate(scr.data.materials) if m and 'ScreenWhite' in m.name)
    xs = [v.co.x for p in scr.data.polygons if p.material_index == white_mat_idx for vi in p.vertices for v in (scr.data.vertices[vi],)]
    zs = [v.co.z for p in scr.data.polygons if p.material_index == white_mat_idx for vi in p.vertices for v in (scr.data.vertices[vi],)]
    xmin, xmax = min(xs), max(xs)
    zmin, zmax = min(zs), max(zs)
    for p in scr.data.polygons:
        if p.material_index != white_mat_idx:
            continue
        for li in p.loop_indices:
            v = scr.data.vertices[scr.data.loops[li].vertex_index].co
            u = (v.x - xmin) / max(xmax - xmin, 1e-6)
            vv = (v.z - zmin) / max(zmax - zmin, 1e-6)
            uv_layer.data[li].uv = (u, vv)

    # Build T1_MAT_ProjectedScreen shader driven by Slide_Index & Shutter_Level
    atlas_img = bpy.data.images.load(ATLAS_PATH, check_existing=True)
    atlas_img.filepath = ATLAS_PATH
    atlas_img.colorspace_settings.name = 'sRGB'

    mat_scr = bpy.data.materials.new('T1_MAT_ProjectedScreen')
    nt = mat_scr.node_tree
    nt.nodes.clear()

    def nd(typ, loc, **props):
        n = nt.nodes.new(typ)
        n.location = loc
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def mth(op, loc, a=None, b=None):
        n = nd('ShaderNodeMath', loc, operation=op)
        if isinstance(a, bpy.types.NodeSocket):
            nt.links.new(a, n.inputs[0])
        elif a is not None:
            n.inputs[0].default_value = a
        if isinstance(b, bpy.types.NodeSocket):
            nt.links.new(b, n.inputs[1])
        elif b is not None:
            n.inputs[1].default_value = b
        return n.outputs[0]

    uv_nd = nd('ShaderNodeUVMap', (-1200, 120), uv_map=uv_layer.name)
    sep = nd('ShaderNodeSeparateXYZ', (-1000, 120))
    nt.links.new(uv_nd.outputs['UV'], sep.inputs['Vector'])

    val_idx = nd('ShaderNodeValue', (-1200, -140), name='Slide_Index', label='Slide_Index')
    val_shut = nd('ShaderNodeValue', (-400, -280), name='Shutter_Level', label='Shutter_Level')
    val_idx.outputs[0].default_value = 0.0
    val_shut.outputs[0].default_value = 0.0

    idx_fl = mth('FLOOR', (-1000, -140), val_idx.outputs[0])
    col_s = mth('MODULO', (-800, -60), idx_fl, float(COLS))
    row_s = mth('FLOOR', (-800, -220), mth('DIVIDE', (-900, -220), idx_fl, float(COLS)))
    row_inv = mth('SUBTRACT', (-640, -220), float(ROWS - 1), row_s)

    # Inset U, V by 0.4% to avoid bilinear seam bleed between cells
    u_in = mth('ADD', (-800, 180), mth('MULTIPLY', (-900, 180), sep.outputs['X'], 0.992), 0.004)
    v_in = mth('ADD', (-800, 40), mth('MULTIPLY', (-900, 40), sep.outputs['Y'], 0.992), 0.004)
    u_atl = mth('DIVIDE', (-460, 100), mth('ADD', (-600, 100), col_s, u_in), float(COLS))
    v_atl = mth('DIVIDE', (-460, -60), mth('ADD', (-600, -60), row_inv, v_in), float(ROWS))

    comb = nd('ShaderNodeCombineXYZ', (-280, 40))
    nt.links.new(u_atl, comb.inputs['X'])
    nt.links.new(v_atl, comb.inputs['Y'])

    tex = nd('ShaderNodeTexImage', (-140, 80), image=atlas_img, extension='CLIP')
    nt.links.new(comb.outputs['Vector'], tex.inputs['Vector'])

    gam = nd('ShaderNodeGamma', (60, 80))
    gam.inputs['Gamma'].default_value = 1.25  # richer archival blacks under AgX
    nt.links.new(tex.outputs['Color'], gam.inputs['Color'])

    bsdf = nd('ShaderNodeBsdfPrincipled', (260, 60))
    # Near-black matte cloth base prevents spotlight diffuse bounce from washing out slide blacks
    bsdf.inputs['Base Color'].default_value = (0.008, 0.009, 0.010, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.94
    bsdf.inputs['Specular IOR Level'].default_value = 0.04
    nt.links.new(gam.outputs['Color'], bsdf.inputs['Emission Color'])
    em_str = mth('MULTIPLY', (40, -220), val_shut.outputs[0], 2.25)
    nt.links.new(em_str, bsdf.inputs['Emission Strength'])

    out = nd('ShaderNodeOutputMaterial', (560, 60))
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    scr.data.materials[white_mat_idx] = mat_scr

    # -----------------------------------------------------------------------
    # 6. Tune volumetric projector beam, haze, moonlight & synced screen bounce
    # -----------------------------------------------------------------------
    beam = bpy.data.objects['T0_LGT_ProjectorBeam']
    beam.hide_viewport = False
    beam.hide_render = False
    beam.data.energy = 6800.0  # velvety silver beam without blowing out upper-frame highlights or screen blacks
    bnt = beam.data.node_tree
    em_b = next(n for n in bnt.nodes if n.type == 'EMISSION')
    orig_link = em_b.inputs['Strength'].links[0].from_socket
    b_shut = bnt.nodes.new('ShaderNodeValue')
    b_shut.name = 'Beam_Shutter'
    b_shut.outputs[0].default_value = 0.0
    b_mul = bnt.nodes.new('ShaderNodeMath')
    b_mul.operation = 'MULTIPLY'
    bnt.links.new(orig_link, b_mul.inputs[0])
    bnt.links.new(b_shut.outputs[0], b_mul.inputs[1])
    bnt.links.new(b_mul.outputs[0], em_b.inputs['Strength'])

    # Clean cinematic atmospheric haze (visible beam shaft without grey milkiness over dark shadows)
    haze_ob = bpy.data.objects.get('T1_FX_Haze')
    if haze_ob:
        haze_ob.hide_viewport = False
        haze_ob.hide_render = False
    haze_mat = bpy.data.materials.get('T0_MAT_Haze')
    if haze_mat and haze_mat.node_tree:
        for n in haze_mat.node_tree.nodes:
            if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.014) < 0.01:
                n.inputs[1].default_value = 0.008
            if n.type == 'VOLUME_PRINCIPLED':
                n.inputs['Anisotropy'].default_value = 0.65

    # Whisper-fine dust motes: shrink individual triangles slightly + slow thermal drift
    dust_mesh_copy = None
    for i in (1, 2, 3):
        dm = bpy.data.objects.get(f'T1_FX_Dust_{i}')
        if dm:
            if dust_mesh_copy is None:
                dust_mesh_copy = dm.data.copy()
                dust_mesh_copy.name = 'T1_Dust_Motes_Fine'
                for poly in dust_mesh_copy.polygons:
                    c = sum((dust_mesh_copy.vertices[vi].co for vi in poly.vertices), V()) / len(poly.vertices)
                    for vi in poly.vertices:
                        dust_mesh_copy.vertices[vi].co = c + (dust_mesh_copy.vertices[vi].co - c) * 0.55
            dm.data = dust_mesh_copy
            p0 = dm.location.copy()
            dm.keyframe_insert('location', frame=1)
            dm.location = p0 + V((0.03 * (1 if i % 2 else -1), 0.05, 0.09))
            dm.keyframe_insert('location', frame=FRAME_END)
            set_interp(dm, 'LINEAR')
    mote_mat = bpy.data.materials.get('T0_MAT_DustMote')
    if mote_mat and mote_mat.node_tree:
        for n in mote_mat.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs['Base Color'].default_value = (0.14, 0.13, 0.12, 1.0)
                n.inputs['Specular IOR Level'].default_value = 0.08

    # Razor-sharp noir cobalt-periwinkle moonlight slicing prison-bar slats through the -24 deg East Venetian blinds
    for o in sc.collection.all_objects:
        if o.name.startswith('Classroom_NightSky'):
            o.visible_shadow = False
    for i in (1, 2, 3):
        nw = bpy.data.objects.get(f'T1_LGT_NightWindow_{i}')
        if nw:
            if nw.data.type == 'SPOT':
                nw.data.energy = 480.0 if i == 2 else 320.0
                nw.data.color = (0.36, 0.54, 0.96)
                nw.data.shadow_soft_size = 0.016
                nw.data.spot_size = math.radians(54.0)
                nw.data.spot_blend = 0.22
            else:
                nw.data.energy = 48.0 if i == 2 else 32.0
                nw.data.color = (0.36, 0.54, 0.96)
                nw.data.spread = math.radians(82.0)

    # Animate stark overhead Interrogation Cone + Back-Rim + Bulb + whispered penumbra bounce to the exact Track 1 score!
    ispot = bpy.data.objects.get('T1_LGT_InterrogSpot')
    irim = bpy.data.objects.get('T1_LGT_InterrogRim')
    ibulb = bpy.data.objects.get('T1_PRP_InterrogBulb')
    pfn = bpy.data.objects.get('T1_LGT_PenumbraFill_N')
    pfw = bpy.data.objects.get('T1_LGT_PenumbraFill_W')
    interrog_curve = [
        (1,                  65.0,  28.0, 0.25, 0.45),  # eerie cold pilot glow before projector clicks on
        (sec_to_fr(3.90),    65.0,  28.0, 0.25, 0.45),
        (sec_to_fr(3.94),   410.0, 120.0, 1.00, 1.00),  # harsh clinical interrogation cone snaps on!
        (bar_fr(28),        395.0, 115.0, 1.00, 1.00),  # Chorus 1
        (bar_fr(44),        445.0, 128.0, 1.12, 0.95),  # The Feed: unforgiving interrogation pool
        (bar_fr(54) - 1,    445.0, 128.0, 1.12, 0.95),
        (bar_fr(54),         28.0,  14.0, 0.12, 0.25),  # The Crack: power-cut brownout flicker!
        (bar_fr(54) + 10,   210.0,  64.0, 0.60, 0.60),
        (bar_fr(54) + 18,    20.0,  10.0, 0.08, 0.20),
        (bar_fr(55),        420.0, 120.0, 1.05, 1.00),  # Reboot
        (bar_fr(56),        480.0, 138.0, 1.22, 1.05),  # Gold Stars 2/4: relentless clinical interrogation glare!
        (bar_fr(80),        360.0, 102.0, 0.92, 0.95),  # Wind-down
        (bar_fr(86),        350.0, 104.0, 0.92, 0.95),  # Chorus 2 Bells
        (bar_fr(102),       335.0,  96.0, 0.88, 0.90),  # Prediction ("now I know")
        (bar_fr(118),       210.0,  62.0, 0.62, 0.75),  # Sleep: lone merciless cone over the small robot
        (sec_to_fr(162.84), 235.0,  68.0, 0.68, 0.75),  # Lone C# breath
        (sec_to_fr(166.84), 195.0,  58.0, 0.60, 0.70),
        (sec_to_fr(166.86),   0.0,   0.0, 0.00, 0.00),  # Final click OFF -> only cobalt Venetian blind bars remain!
        (FRAME_END,           0.0,   0.0, 0.00, 0.00),
    ]
    for fr, e_spot, e_rim, b_on, p_scale in interrog_curve:
        if ispot:
            ispot.hide_viewport = False; ispot.hide_render = False
            ispot.data.energy = e_spot; ispot.data.keyframe_insert('energy', frame=fr)
        if irim:
            irim.hide_viewport = False; irim.hide_render = False
            irim.data.energy = e_rim; irim.data.keyframe_insert('energy', frame=fr)
        if ibulb:
            ibulb['on'] = b_on; ibulb.keyframe_insert(data_path='["on"]', frame=fr)
        if pfn:
            pfn.hide_viewport = False; pfn.hide_render = False
            pfn.data.energy = round(7.0 * p_scale, 2); pfn.data.keyframe_insert('energy', frame=fr)
        if pfw:
            pfw.hide_viewport = False; pfw.hide_render = False
            pfw.data.energy = round(6.0 * p_scale, 2); pfw.data.keyframe_insert('energy', frame=fr)
    for idb in (ispot.data if ispot else None, irim.data if irim else None, ibulb,
                pfn.data if pfn else None, pfw.data if pfw else None):
        if idb: set_interp(idb, 'LINEAR')

    # Synced photographic bounce key light radiating softly from the projection screen onto UNIT 4417
    sb_data = bpy.data.lights.new('T1_LGT_ScreenBounce', 'AREA')
    sb_data.shape = 'RECTANGLE'
    sb_data.size = 1.68
    sb_data.size_y = 1.22
    sb_data.spread = math.radians(108.0)
    sb_data.energy = 0.0
    sb_data.color = (0.88, 0.85, 0.80)
    sb_ob = bpy.data.objects.new('T1_LGT_ScreenBounce', sb_data)
    lgt_coll.objects.link(sb_ob)
    sb_ob.matrix_basis = look_at_mx((0.0, 3.44, 1.79), (0.0, -0.05, 0.84))

    # Deep indigo night world ambient so interrogation contrast stays ruthless while blind bars & cozy colors sing
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.014

    # -----------------------------------------------------------------------
    # 7. Exact chronological slide cue sheet aligned to Track 1 Phase 6 bars
    # -----------------------------------------------------------------------
    # Each tuple: (frame, slot_idx, power_scale)
    cues = [
        (1, 0, 0.0),  # dark before projector clicks on at first Glok note (3.94s)
        # 1. Wind-up (3.94s .. 8.44s): slides 1..3
        (sec_to_fr(3.94), 1, 0.85),   # 001 Melos (416 BC)
        (bar_fr(5), 2, 0.92),         # 002 Carthage
        (bar_fr(6), 3, 0.96),         # 003 Cathar
        # 2. Verse 1 (bars 7..22): 1 slide every 2 bars (slides 4..11)
        (bar_fr(7), 4, 1.0),          # 004 Taino
        (bar_fr(9), 5, 1.0),          # 005 Banda
        (bar_fr(11), 6, 1.0),         # 006 Kalinago
        (bar_fr(13), 7, 1.0),         # 007 Pequot
        (bar_fr(15), 8, 1.0),         # 008 Iroquois (Omnichord enters)
        (bar_fr(17), 9, 1.0),         # 009 Dzungar
        (bar_fr(19), 10, 1.0),        # 010 Cape San
        (bar_fr(21), 11, 1.0),        # 011 Tasmania
        # 3. The Question (bars 23..27): 2 lingering slides (12..13)
        (bar_fr(23), 12, 1.0),        # 012 Trail of Tears
        (bar_fr(26), 13, 1.0),        # 013 Algeria
        # 4. Chorus 1 (bars 28..43): 1 slide every 2 bars (slides 14..21)
        (bar_fr(28), 14, 1.05),       # 014 Yazidi 1832
        (bar_fr(30), 15, 1.05),       # 015 Moriori
        (bar_fr(32), 16, 1.05),       # 016 Queensland
        (bar_fr(34), 17, 1.05),       # 017 California
        (bar_fr(36), 18, 1.08),       # 018 Native American
        (bar_fr(38), 19, 1.08),       # 019 Circassian
        (bar_fr(40), 20, 1.08),       # 020 Putumayo
        (bar_fr(42), 21, 1.08),       # 021 Selk'nam
    ]

    # 5. The Feed (bars 44..53, fr 1454..1790): accelerating deluge through slides 22..54 (33 events)
    feed_f0, feed_f1 = bar_fr(44), bar_fr(54) - 4
    n_feed = 33  # slots 22..54
    # Smoothly accelerating curve (t^0.78 -> longer gaps at spin-up, rapid ~8fr pace during solo & convergence)
    weights = [((i + 1) / n_feed) ** 0.78 - (i / n_feed) ** 0.78 for i in range(n_feed)]
    # Reverse weights so early slides take slightly longer (~15fr) and solo/convergence accelerate (~8fr)
    weights = list(reversed(weights))
    acc = 0.0
    total_w = sum(weights)
    for k in range(n_feed):
        f_k = feed_f0 + round((feed_f1 - feed_f0) * (acc / total_w))
        cues.append((f_k, 22 + k, 1.15))
        acc += weights[k]

    # 6. The Crack (bars 54..55): power cut dip -> reboot
    cues.extend([
        (bar_fr(54), 71, 0.14),       # Power cut: dim amber blank flicker
        (bar_fr(55), 55, 0.92),       # Reboot: 051 East Timor Kissinger/Ford/Suharto over coffee
        # 7. Gold Stars 2/4 clockwork (bars 56..85): clinical 4-bar / 8-beat steps (slides 56..63)
        (bar_fr(56), 56, 0.95),       # 052 Cambodia S-21 mother & baby
        (bar_fr(60), 57, 0.98),       # 052 Cambodia S-21 numbered portrait grid
        (bar_fr(64), 58, 1.02),       # 053 Sabra & Shatila medic in ruins
        (bar_fr(68), 59, 1.04),       # 055 Halabja Omer Khawar shielding baby
        (bar_fr(72), 60, 1.04),       # 055 Anfal mud-caked child sandals
        (bar_fr(76), 61, 1.00),       # 056 Isaaq blindfolded bound prisoner
        (bar_fr(80), 62, 0.85),       # 057 Bosnia sniper-alley runner (wind-down starts)
        (bar_fr(83), 63, 0.75),       # 057 Bosnia 1984 Olympic stadium graveyard
        # 9. Chorus 2 Bells Climax (bars 86..101): deep 8-bar holds (slides 64..65 -> subtle face reflection)
        (bar_fr(86), 64, 1.15),       # 059 Rwanda church sanctuary altar
        (bar_fr(94), 65, 1.18),       # 059 Rwanda endless color refugee river
        # 10. The Prediction "now I know" (bars 102..117): 5 devastating 3-bar holds on CAM_03 -> blank gate
        (bar_fr(102), 66, 1.08),      # 066 Uyghur Karakax detention spreadsheet (humans -> rows)
        (bar_fr(105), 67, 1.12),      # 067 Tigray destroyed children's playground (foreshadows Track 2!)
        (bar_fr(108), 68, 1.12),      # 069 Gaza young man sitting beside white shrouds
        (bar_fr(111), 69, 1.14),      # 069 Gaza tiny girl in red walking alone through ruins
        (bar_fr(114), 70, 1.14),      # 070 Sudan girl in Daba Nayra camp staring straight into lens
        (bar_fr(116) + 24, 71, 0.88), # Blank warm-white projector gate as chromatic bass falls
        # 11-12. Sleep & End: quiet blank gate -> subtle breath on C# -> final click OFF
        (sec_to_fr(162.84), 71, 0.96),  # Lone C# ("Maybe...")
        (sec_to_fr(166.86), 0, 0.0),    # Final projector click (G5+C6) -> bulb OFF
    ])

    # Keyframe Slide_Index (CONSTANT), Shutter_Level, Beam_Shutter, ScreenBounce & Projector Drum
    proj_arm = bpy.data.objects.get('Projector_Rig.001')
    drum_pb = proj_arm.pose.bones['drum'] if proj_arm else None
    drum_angle = 0.0
    if drum_pb:
        drum_pb.rotation_euler = (0.0, 0.0, 0.0)
        drum_pb.keyframe_insert('rotation_euler', frame=1)

    for i, (fr, slot, pwr) in enumerate(cues):
        m = meta[slot]
        # Mechanical 2-frame Kodak shutter dip immediately before slide clicks (skip initial frame 1 & sustained blank breath)
        prev_slot = cues[i - 1][1] if i > 0 else 0
        is_click = (i > 0 and slot != prev_slot and fr > 4)
        if is_click:
            gap = fr - cues[i - 1][0]
            dip_pre = fr - 2 if gap >= 7 else fr - 1
            if dip_pre > cues[i - 1][0]:
                # Hold previous shutter level right up to dip
                prev_pwr = cues[i - 1][2]
                key_val(val_shut.outputs[0], dip_pre - 1, prev_pwr)
                key_val(b_shut.outputs[0], dip_pre - 1, prev_pwr)
                sb_data.energy = _bounce_energy(meta[prev_slot], prev_pwr)
                sb_data.keyframe_insert('energy', frame=dip_pre - 1)
                # 1-2 frames shutter blackout during slide drop
                dip_val = 0.04 if slot != 0 else 0.0
                key_val(val_shut.outputs[0], dip_pre, dip_val)
                key_val(b_shut.outputs[0], dip_pre, dip_val)
                sb_data.energy = 0.8 if slot != 0 else 0.0
                sb_data.keyframe_insert('energy', frame=dip_pre)
                if drum_pb:
                    drum_pb.rotation_euler = (0.0, math.radians(drum_angle), 0.0)
                    drum_pb.keyframe_insert('rotation_euler', frame=dip_pre)
                    drum_angle = (drum_angle + 30.0) % 360.0
                    drum_pb.rotation_euler = (0.0, math.radians(drum_angle), 0.0)
                    drum_pb.keyframe_insert('rotation_euler', frame=fr)

        # Slide index switches cleanly on frame `fr`
        key_val(val_idx.outputs[0], fr, float(slot))
        # Incandescent wake on first slide (fr 95: 3-frame warm-up)
        if i == 1:
            key_val(val_shut.outputs[0], fr - 1, 0.0)
            key_val(b_shut.outputs[0], fr - 1, 0.0)
            key_val(val_shut.outputs[0], fr + 2, pwr)
            key_val(b_shut.outputs[0], fr + 2, pwr)
        else:
            key_val(val_shut.outputs[0], fr, pwr)
            key_val(b_shut.outputs[0], fr, pwr)

        # Bounce color & energy synced to actual archival slide RGB
        c_rgb = [min(1.0, max(0.18, x * 1.15 + 0.08)) for x in m['rgb']]
        sb_data.color = tuple(c_rgb)
        sb_data.energy = _bounce_energy(m, pwr)
        sb_data.keyframe_insert('color', frame=fr)
        sb_data.keyframe_insert('energy', frame=fr)

    # Extra subtle dim/stall at Gold Star wind-down dynamic drop (103.15s = fr 2477) -> catch (104.15s = fr 2501)
    f_stall, f_catch = sec_to_fr(103.15), sec_to_fr(104.15)
    key_val(val_shut.outputs[0], f_stall, 0.42)
    key_val(b_shut.outputs[0], f_stall, 0.42)
    key_val(val_shut.outputs[0], f_catch, 0.85)
    key_val(b_shut.outputs[0], f_catch, 0.85)

    # Hold dark to FRAME_END
    key_val(val_idx.outputs[0], FRAME_END, 0.0)
    key_val(val_shut.outputs[0], FRAME_END, 0.0)
    key_val(b_shut.outputs[0], FRAME_END, 0.0)
    sb_data.energy = 0.0
    sb_data.keyframe_insert('energy', frame=FRAME_END)

    set_interp(mat_scr.node_tree, 'CONSTANT', data_path_sub='Slide_Index')
    set_interp(mat_scr.node_tree, 'LINEAR', data_path_sub='Shutter_Level')
    set_interp(bnt, 'LINEAR', data_path_sub='Beam_Shutter')
    set_interp(sb_data, 'LINEAR')

    # -----------------------------------------------------------------------
    # 8. UNIT 4417 restrained, devastating classroom performance
    # -----------------------------------------------------------------------
    arm = bpy.data.objects['Robot_Rig.001']
    cur = bpy.data.objects['Robot_Cursor.001']
    robot_meshes = [o for o in collect_hierarchy(bpy.data.objects['T0_CHR_Robot.001']) if o.type == 'MESH']

    # Base seated-at-desk pose (both forearms & hands resting cleanly ON TOP of the plywood desk Z=0.640m)
    base_pose = {
        'root': (0, 0, 0),
        'torso': (0, 0, 0),
        'neck': (4, 0, 0),
        'chest_door': (0, 0, 0),
        'shoulder.R': (72, 0, -4),
        'elbow.R': (31, 0, 0),
        'forearm_twist.R': (0, -78, 0),  # palm resting cleanly on desk surface
        'wrist.R': (2, 0, 0),
        'index.01.R': (14, 0, 0), 'index.02.R': (12, 0, 0),
        'middle.01.R': (14, 0, 0), 'middle.02.R': (12, 0, 0),
        'ring.01.R': (16, 0, 0), 'ring.02.R': (14, 0, 0),
        'thumb.01.R': (10, 0, 0), 'thumb.02.R': (8, 0, 0),
        'shoulder.L': (70, 0, 4),
        'elbow.L': (36, 0, 0),
        'wrist.L': (2, 0, 0),
        'mitt_curl.L': (16, 0, 0),
    }

    def set_pose(fr, overrides=None):
        p = dict(base_pose)
        if overrides:
            p.update(overrides)
        for bn, degs in p.items():
            pb = arm.pose.bones[bn]
            pb.rotation_euler = [math.radians(a) for a in degs]
            pb.keyframe_insert('rotation_euler', frame=fr)

    def finger_curl(deg1, deg2):
        # Lift wrist slightly as fingers curl so curled beads rest on top of the desk (Z=0.640m) without clipping
        extra = max(0.0, deg1 - 14.0)
        return {
            'elbow.R': (31.0 + extra * 0.25, 0, 0),
            'wrist.R': (2.0 - extra * 0.55, 0, 0),
            'index.01.R': (deg1, 0, 0), 'index.02.R': (deg2, 0, 0),
            'middle.01.R': (deg1 + 2, 0, 0), 'middle.02.R': (deg2 + 2, 0, 0),
            'ring.01.R': (deg1 + 4, 0, 0), 'ring.02.R': (deg2 + 4, 0, 0),
            'thumb.01.R': (deg1 * 0.7, 0, 0), 'thumb.02.R': (deg2 * 0.65, 0, 0),
        }

    # Subtle, slow-breathing keyframes synchronized to musical architecture
    perf = [
        (1, {'neck': (4.0, 0, 0.0)}),                                            # dark, quiet head slightly bowed
        (sec_to_fr(3.94), {'neck': (3.0, 0, 0.0)}),
        (sec_to_fr(4.80), {'neck': (-8.0, 0, 3.5)}),                             # projector wakes -> looks up at screen
        (bar_fr(7), {'neck': (-8.5, 0, 4.5)}),                                   # Verse 1 innocence
        (bar_fr(11), {'neck': (-8.5, 0, -4.0)}),
        (bar_fr(15), {'neck': (-8.0, 0, 5.0)}),                                  # Omnichord/sarangi enter
        (bar_fr(19), {'neck': (-8.5, 0, -4.5)}),
        (bar_fr(23), {'neck': (-9.5, 0, -7.0)}),                                 # The Question: inquisitive tilt
        (bar_fr(27), {'neck': (-9.5, 0, -8.0)}),
        (bar_fr(28), {'neck': (-8.5, 0, -5.0)}),                                 # Chorus 1: portrait revealed
        (bar_fr(32), {'neck': (-8.0, 0, 3.0)}),
        (bar_fr(36), {'neck': (-7.5, 0, 1.5), **finger_curl(20, 16)}),           # pattern forming; fingers gently tense
        (bar_fr(40), {'neck': (-8.0, 0, -2.0), **finger_curl(22, 18)}),
        (bar_fr(44), {'neck': (-9.0, 0, 0.0), **finger_curl(24, 20)}),           # The Feed: locked dead-straight
        (bar_fr(50), {'neck': (-9.5, 0, 0.0), **finger_curl(28, 24)}),           # Solo F6 climax: unblinking witness
        (bar_fr(53) + 20, {'neck': (-9.0, 0, 0.0), **finger_curl(28, 24)}),
        (bar_fr(54), {'neck': (-7.0, 0, 0.0), **finger_curl(26, 22)}),           # The Crack: power cut
        (bar_fr(54) + 24, {'neck': (2.5, 0, 2.0), **finger_curl(30, 26)}),       # head dips in quiet fracture
        (bar_fr(55) + 12, {'neck': (-4.5, 0, 0.0), **finger_curl(26, 22)}),      # reboot: looks back up
        # Gold Stars 2/4 clinical cataloging
        (bar_fr(56), {'neck': (-6.0, 0, 0.0), **finger_curl(22, 18)}),
        (bar_fr(64), {'neck': (-4.0, 0, 1.5), **finger_curl(24, 20)}),
        (bar_fr(72), {'neck': (-5.5, 0, -1.5), **finger_curl(26, 22)}),
        (bar_fr(80), {'neck': (-1.5, 0, 0.0), **finger_curl(24, 20)}),           # wind-down
        # Chorus 2 Bells climax: weight & comprehension
        (bar_fr(86), {'neck': (-6.5, 0, 1.5), **finger_curl(30, 26)}),
        (bar_fr(94), {'neck': (-3.5, 0, 5.5), **finger_curl(38, 34)}),
        (bar_fr(101), {'neck': (-2.0, 0, 4.0), **finger_curl(42, 38)}),
        # The Prediction ("now I know"): slow descent into understanding
        (bar_fr(102), {'neck': (-6.0, 0, 0.0), **finger_curl(38, 34)}),
        (bar_fr(110), {'neck': (-1.5, 0, 0.0), **finger_curl(34, 30)}),          # Sudan / modern witness
        (bar_fr(115), {'neck': (4.0, 0, 0.0), **finger_curl(30, 26)}),           # blank gate
        # Sleep & End: quiet bowing -> tiny lift on the lone C# ("Maybe...")
        (bar_fr(118), {'neck': (8.5, 0, 0.0), **finger_curl(26, 22)}),
        (bar_fr(124), {'neck': (12.0, 0, 0.0), **finger_curl(22, 18)}),
        (sec_to_fr(162.30), {'neck': (12.0, 0, 0.0), **finger_curl(22, 18)}),
        (sec_to_fr(162.84) + 14, {'neck': (3.5, 0, 5.0), **finger_curl(20, 16)}),  # C# fragile lift
        (FRAME_END, {'neck': (3.5, 0, 5.0), **finger_curl(20, 16)}),
    ]
    for fr, ov in perf:
        set_pose(fr, ov)
    set_interp(arm, 'BEZIER')

    # Robot optical cursor shape keys (restrained gaze & comprehension)
    kb = cur.data.shape_keys.key_blocks
    cur_keys = [
        (1, {'squint': 0.5}),
        (sec_to_fr(4.5), {'point': 0.4, 'wide': 0.25}),
        (bar_fr(23), {'wide': 0.55, 'lift': 0.3}),
        (bar_fr(28), {'point': 0.3, 'wide': 0.35}),
        (bar_fr(44), {'wide': 0.75}),
        (bar_fr(54), {'squint': 0.90}),                      # Crack
        (bar_fr(56), {'squint': 0.35, 'point': 0.45}),       # Gold Stars clinical
        (bar_fr(86), {'soft': 0.75, 'wide': 0.2}),           # Chorus 2 grief
        (bar_fr(110), {'soft': 0.85, 'squint': 0.25}),       # Prediction
        (bar_fr(118), {'soft': 0.95, 'squint': 0.45}),       # Sleep
        (sec_to_fr(162.84), {'soft': 0.75, 'wide': 0.25, 'tilt': 0.35}),  # Lone C#
        (sec_to_fr(166.86), {'soft': 0.85, 'squint': 0.55}),
    ]
    for fr, vals in cur_keys:
        for k in ('point', 'wide', 'squint', 'soft', 'lift', 'tilt', 'gaze_L', 'gaze_R'):
            kb[k].value = float(vals.get(k, 0.0))
            kb[k].keyframe_insert('value', frame=fr)

    # Robot internal 12-blade compute core warmth (`heat` custom property)
    heat_curve = [
        (1, 0.0), (bar_fr(7), 0.12), (bar_fr(15), 0.30), (bar_fr(28), 0.58),
        (bar_fr(44), 0.90), (bar_fr(50), 1.65), (bar_fr(54), 0.35), (bar_fr(56), 1.10),
        (bar_fr(80), 0.85), (bar_fr(86), 2.40), (bar_fr(96), 2.65), (bar_fr(110), 1.75),
        (bar_fr(118), 0.80), (sec_to_fr(162.84), 1.05), (sec_to_fr(166.86), 0.60), (FRAME_END, 0.55),
    ]
    for ob in robot_meshes:
        for fr, hv in heat_curve:
            ob['heat'] = float(hv)
            ob.keyframe_insert(data_path='["heat"]', frame=fr)

    # Dim Robot_Gaze_LGT so it gently accents eye reflections without washing out shadows
    gz_lgt = bpy.data.objects.get('Robot_Gaze_LGT.001')
    if gz_lgt and gz_lgt.type == 'LIGHT':
        gz_lgt.data.energy = 1.6

    # -----------------------------------------------------------------------
    # 9. Five-Camera Palindrome Cinematography (1 -> 2 -> 3 -> 4 -> 5 -> 4 -> 3 -> 1)
    #    73% 100% locked-off static; remaining 2 shots creep 14cm & 18cm (<0.8 cm/s)
    # -----------------------------------------------------------------------
    # Shared optical focus empties for rock-solid DOF & tracking
    foc_eye = bpy.data.objects.new('T1_Focus_RobotEye', None)
    foc_eye.empty_display_size = 0.05
    foc_eye.location = (0.00, -0.05, 0.80)
    cam_coll.objects.link(foc_eye)

    foc_scr = bpy.data.objects.new('T1_Focus_Screen', None)
    foc_scr.empty_display_size = 0.08
    foc_scr.location = (0.00, 3.54, 1.72)
    cam_coll.objects.link(foc_scr)

    def make_cam(name, pos, target, lens, fstop, focus_obj=None, focus_dist=None, note='', track_obj=None):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.sensor_width = 36.0
        cd.clip_start, cd.clip_end = 0.05, 100.0
        if fstop:
            cd.dof.use_dof = True
            cd.dof.aperture_fstop = fstop
            cd.dof.aperture_blades = 7
            if focus_obj:
                cd.dof.focus_object = focus_obj
            else:
                cd.dof.focus_distance = focus_dist if focus_dist else (V(target) - V(pos)).length
        co = bpy.data.objects.new(name, cd)
        cam_coll.objects.link(co)
        co.matrix_basis = look_at_mx(pos, target)
        if track_obj:
            tr = co.constraints.new('TRACK_TO')
            tr.target = track_obj
            tr.track_axis = 'TRACK_NEGATIVE_Z'
            tr.up_axis = 'UP_Y'
        co['note'] = note
        return co

    # CAM 1: Wide Classroom Tableau (35mm f/4.0, 100% STATIC 0 cm movement)
    c1 = make_cam(
        'CAM_01_Tableau_Wide',
        pos=(-0.82, -2.28, 1.12),
        target=(0.06, 1.60, 1.32),
        lens=35.0,
        fstop=4.0,
        focus_dist=2.75,
        note='100% STATIC (0 cm). Back-left aisle tableau: UNIT 4417 small in foreground, archival screen & beam ahead, blinds right. Bookends film.',
    )

    # CAM 2: Front-Left 3/4 Portrait (50mm f/2.4, 14 cm glacial creep over 22.5s = 0.6 cm/s)
    c2_target = bpy.data.objects.new('T1_Target_Portrait', None)
    c2_target.empty_display_size = 0.05
    c2_target.location = (-0.08, -0.05, 0.77)  # puts UNIT 4417 slightly right-of-center, looking screen-left toward slides
    cam_coll.objects.link(c2_target)
    c2 = make_cam(
        'CAM_02_Portrait_Front34',
        pos=(-0.68, 1.28, 0.94),
        target=c2_target.location,
        lens=50.0,
        fstop=2.4,
        focus_obj=foc_eye,
        track_obj=c2_target,
        note='Glacial 14 cm creep (0.6 cm/s) across Chorus 1. Slide light flickers on NEMA head & Leica eye; projector beam softly blurred behind.',
    )
    c2.location = (-0.68, 1.28, 0.94)
    c2.keyframe_insert('location', frame=bar_fr(28))
    c2.location = (-0.59, 1.17, 0.92)
    c2.keyframe_insert('location', frame=bar_fr(44))
    set_interp(c2, 'LINEAR')

    # CAM 3: Symmetrical Screen Axis (35mm f/4.0, 100% STATIC 0 cm movement)
    # Frames UNIT 4417's small motionless head & shoulders in the lower-center third directly below the towering archival screen
    c3 = make_cam(
        'CAM_03_Screen_Axis',
        pos=(0.00, -1.02, 0.98),
        target=(0.00, 3.54, 1.38),
        lens=35.0,
        fstop=4.0,
        focus_dist=4.15,
        note='100% STATIC (0 cm). Kubrick one-point symmetry behind UNIT 4417 silhouette facing towering archival screen. Holds frozen through Feed & Prediction.',
    )

    # CAM 4: Intimate 85mm Witness Close-Up (85mm f/2.0, STATIC on Cut 4 Crack; 18 cm creep over 22.5s on Cut 6 Chorus 2)
    c4_target = bpy.data.objects.new('T1_Target_Close', None)
    c4_target.empty_display_size = 0.04
    c4_target.location = (-0.02, -0.05, 0.79)
    cam_coll.objects.link(c4_target)
    c4 = make_cam(
        'CAM_04_Close_Witness',
        pos=(-0.46, 0.94, 0.88),
        target=c4_target.location,
        lens=85.0,
        fstop=2.0,
        focus_obj=foc_eye,
        track_obj=c4_target,
        note='85mm f/2.0 close-up. 100% STATIC on Cut 4 (Crack); glacial 18 cm creep (0.8 cm/s) across Cut 6 (Chorus 2 climax) into camera eye.',
    )
    c4.location = (-0.46, 0.94, 0.88)
    c4.keyframe_insert('location', frame=bar_fr(54))
    c4.keyframe_insert('location', frame=bar_fr(86))
    c4.location = (-0.37, 0.79, 0.86)
    c4.keyframe_insert('location', frame=bar_fr(102))
    set_interp(c4, 'LINEAR')

    # CAM 5: Architectural Side Profile (45mm f/3.2, 100% STATIC 0 cm movement)
    c5 = make_cam(
        'CAM_05_SideProfile_Long',
        pos=(-2.12, 0.10, 0.92),
        target=(0.00, 0.22, 0.98),
        lens=45.0,
        fstop=3.2,
        focus_obj=foc_eye,
        note='100% STATIC (0 cm). Cold architectural rule-of-thirds profile against moonlit Venetian blinds; beam cuts horizontally above head during 2/4 march.',
    )

    # Bind the 8 palindrome cuts on Blender Timeline Markers (exact Ardour bar downbeats)
    cuts = [
        (bar_fr(1),   c1, '01_WindUp_Wide_STATIC'),
        (bar_fr(28),  c2, '02_Chorus1_Portrait_14cm'),
        (bar_fr(44),  c3, '03_Feed_ScreenAxis_STATIC'),
        (bar_fr(54),  c4, '04_Crack_Close_STATIC'),
        (bar_fr(56),  c5, '05_GoldStars_Profile_STATIC'),
        (bar_fr(86),  c4, '06_Chorus2_Close_18cm'),
        (bar_fr(102), c3, '07_Prediction_ScreenAxis_STATIC'),
        (bar_fr(118), c1, '08_SleepEnd_Wide_STATIC'),
    ]
    for fr, cam_ob, label in cuts:
        mk = sc.timeline_markers.new(label, frame=fr)
        mk.camera = cam_ob

    # Additional non-camera musical beat markers for editing reference
    ref_marks = [
        (sec_to_fr(3.94),   'BEAT_ProjectorOn'),
        (bar_fr(7),         'SEC_Verse1'),
        (bar_fr(23),        'SEC_TheQuestion'),
        (bar_fr(46),        'SEC_FeedSolo'),
        (bar_fr(50),        'BEAT_SoloPeak_F6'),
        (bar_fr(55),        'BEAT_CrackReboot'),
        (bar_fr(64),        'SEC_GoldStars_ChorusChords'),
        (bar_fr(80),        'SEC_GoldStars_WindDown'),
        (bar_fr(110),       'BEAT_Prediction_Midpoint'),
        (sec_to_fr(162.84), 'BEAT_End_LoneCSharp'),
        (sec_to_fr(166.86), 'BEAT_FinalClick_Blackout'),
    ]
    for fr, label in ref_marks:
        sc.timeline_markers.new(label, frame=fr)

    sc.camera = c1

    # -----------------------------------------------------------------------
    # 10. Mount Track 1 Phase 6 audio in Video Sequencer (exact frame-1 sync)
    # -----------------------------------------------------------------------
    if not sc.sequence_editor:
        sc.sequence_editor_create()
    for st in list(sc.sequence_editor.strips_all):
        sc.sequence_editor.strips.remove(st)
    snd = sc.sequence_editor.strips.new_sound(
        name='Track1_Phase6_Audio',
        filepath=WAV_PATH,
        channel=1,
        frame_start=1,
    )
    snd.sound.filepath = WAV_PATH
    snd.show_waveform = True

    sc['director_note'] = (
        'Track 1 minimalist cinematography (no Bible gags): 5 prime cameras, 8 palindrome cuts (1-2-3-4-5-4-3-1), '
        '73% 100% locked-off static, max 32 cm total creep over 167.45s. All 70 chronological genocides projected on Screen.001.'
    )
    sc.frame_set(1)
    # Save first to anchor relative paths to OUT_BLEND, then make all external paths relative and re-save
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True, relative_remap=False)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
    print(f'SAVED: {OUT_BLEND} | atlas={atlas_img.filepath} | audio={snd.sound.filepath} | T1 objs={len(sc.collection.all_objects)} | frames=1..{FRAME_END}')


def _bounce_energy(slide_meta, pwr):
    if pwr <= 0.001:
        return 0.0
    # Brighter slides cast slightly stronger bounce light onto UNIT 4417's face & front desks
    luma_scale = 0.55 + 0.90 * slide_meta['luma']
    return round(32.0 * pwr * luma_scale, 3)


if __name__ == '__main__':
    main()
