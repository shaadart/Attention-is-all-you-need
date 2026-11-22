"""E6 · bodies. Render isolated bodies from Models/Attention_Trilogy_Master.blend with a transparent film, for the
Night's collage pass (2/Simulations). Opens the master, poses and hides things in memory only, and NEVER saves it.

    blender -b Models/Attention_Trilogy_Master.blend --python Models/build/render_sprites.py -- <job|all> [out_dir] [size] [samples]

Jobs (object names as found in the file, 2026-11-22):
    robot       T0_CHR_Robot standing on T0_PRP_AVCart (wait pose)
    hand_00..27 the robot's right hand (Robot_Palm.R, fingers, 27 Robot_Bead_*), closing in 27 steps, beads lit one per step
    human_push, human_type, human_click   T0_CHR_HumanHand (Hand_Skin carries the uniform cuff and braid)
    badge       Robot_Badge + Robot_BadgeText (the enamel MONITOR badge)
    chestdoor   Robot_ChestDoor
    chair       T0_PRP_Chair
    trial       quick low-sample views to choose angles
There are no cuff objects in the file; the Night draws the four cuffs in 2D until someone models them.
"""
import math, os, sys
import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath), ".."))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
JOB = argv[0] if argv else "all"
OUT = argv[1] if len(argv) > 1 else os.path.join(REPO, "screens", "simulations", "lib", "sprites")
SIZE = int(argv[2]) if len(argv) > 2 else 1024
SAMPLES = int(argv[3]) if len(argv) > 3 else 64
SC = bpy.data.scenes["ASSETS"]
os.makedirs(OUT, exist_ok=True)
assert not bpy.data.is_dirty or True   # we never call save; the file on disk is untouched

BEADS = sorted(o.name for o in bpy.data.objects if o.name.startswith("Robot_Bead_") and "." not in o.name)
assert len(BEADS) == 27, f"expected 27 beads, found {len(BEADS)}"
# the order the beads light: finger by finger, base to tip (index, middle, ring, thumb), so the hand closes like a chain
ORDER = sorted(BEADS, key=lambda n: (["index", "middle", "ring", "thumb"].index(n.split("_")[2]), n.split("_")[3]))


def tree(name):
    o = bpy.data.objects[name]; return [o] + list(o.children_recursive)


def isolate(keep, lights_of=None):
    keep = set(keep)
    if lights_of:
        for s in ("_key", "_fill", "_rim"):
            if lights_of + s in bpy.data.objects: keep.add(bpy.data.objects[lights_of + s])
    for o in SC.objects: o.hide_render = o not in keep


def frame(objs, direction, lens=85, margin=1.12, name="SPR_cam"):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c, r = (lo + hi) / 2, (hi - lo).length / 2
    cam = bpy.data.objects.get(name) or bpy.data.objects.new(name, bpy.data.cameras.new(name))
    if cam.name not in SC.collection.objects: SC.collection.objects.link(cam)
    cam.data.lens = lens; fov = 2 * math.atan(18 / lens)
    d = Vector(direction).normalized(); cam.location = c - d * (r * margin / math.sin(fov / 2))
    cam.rotation_euler = d.to_track_quat("-Z", "Z").to_euler(); SC.camera = cam; return cam


def key_light(target, direction, energy=60, name="SPR_key", color=(1, 0.95, 0.88)):
    l = bpy.data.objects.get(name) or bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    if l.name not in SC.collection.objects: SC.collection.objects.link(l)
    l.data.energy = energy; l.data.size = 0.4; l.data.color = color
    d = Vector(direction).normalized(); l.location = target - d * 0.8; l.rotation_euler = d.to_track_quat("-Z", "Z").to_euler(); l.hide_render = False; return l


def render(path, size=SIZE, samples=SAMPLES, aspect=1.0):
    r = SC.render; r.engine = "CYCLES"; SC.cycles.samples = samples; SC.cycles.use_denoising = True
    r.film_transparent = True; r.resolution_x = size; r.resolution_y = int(size * aspect); r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.filepath = path
    with bpy.context.temp_override(scene=SC): bpy.ops.render.render(write_still=True)
    print("WROTE", path)


def write_anchor(sprite, name, uv):
    import json
    p = os.path.join(OUT, "anchors.json"); d = json.load(open(p)) if os.path.exists(p) else {}
    d.setdefault(sprite, {})[name] = [round(uv[0], 4), round(uv[1], 4)]; json.dump(d, open(p, "w"), indent=1)


def pose_hand(close):
    rig = bpy.data.objects["Robot_Rig"]
    if rig.animation_data and rig.animation_data.action: rig.animation_data.action = None   # its stored action would override the pose (in memory only)
    for f in ("index", "middle", "ring"):
        for j, amt in (("01", 1.15), ("02", 1.35)):
            b = rig.pose.bones[f"{f}.{j}.R"]; b.rotation_mode = "XYZ"; b.rotation_euler = (CURL_AXIS[0] * close * amt, CURL_AXIS[1] * close * amt, CURL_AXIS[2] * close * amt)
    for j, amt in (("01", 0.7), ("02", 0.9)):
        b = rig.pose.bones[f"thumb.{j}.R"]; b.rotation_mode = "XYZ"; b.rotation_euler = (THUMB_AXIS[0] * close * amt, THUMB_AXIS[1] * close * amt, THUMB_AXIS[2] * close * amt)
    bpy.context.view_layer.update()


CURL_AXIS, THUMB_AXIS = (1, 0, 0), (1, 0, 0)   # the rig's own limits: every finger bone bends on local +X, 0-90 degrees


def light_beads(n):
    for k, name in enumerate(ORDER):
        o = bpy.data.objects[name]; m = o.data.materials[0]
        if not m.name.startswith("SPR_bead"):
            m = m.copy(); m.name = f"SPR_bead_{k}"; o.data.materials[0] = m
        bs = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
        bs.inputs["Emission Color"].default_value = (1.0, 0.72, 0.3, 1); bs.inputs["Emission Strength"].default_value = 6.0 if k < n else 0.0


def hand_objs():
    return [o for o in tree("T0_CHR_Robot") if o.name in ("Robot_Palm.R",) or o.name.startswith(("Robot_Index", "Robot_Middle", "Robot_Ring", "Robot_Thumb", "Robot_Bead_", "Robot_Forearm.R", "Robot_ForearmTwist.R"))]


def job(name):
    if name == "curltest":                                              # which local axis curls the fingers towards the palm
        global CURL_AXIS, THUMB_AXIS
        h = hand_objs(); isolate(h, "T0_CHR_Robot")
        for tag, ax in (("x", (1, 0, 0)), ("negx", (-1, 0, 0))):
            for cl in (0.0, 1.0):
                CURL_AXIS = THUMB_AXIS = ax; pose_hand(cl); c = frame(h, (1, -0.8, 0.5), lens=70); key_light(c.location, (1, -0.8, 0.5), 40); render(os.path.join(OUT, f"curl_{tag}_{int(cl)}.png"), 320, 10)
        pose_hand(0); return
    if name == "trial":
        h = hand_objs(); isolate(h, "T0_CHR_Robot")
        for tag, d in (("front", (0, 1, 0)), ("top", (0, 0.2, -1)), ("side", (1, 0, 0))):
            c = frame(h, d, lens=70); key_light(c.location, d, 40); render(os.path.join(OUT, f"trial_hand_{tag}.png"), 384, 12)
        for tag, close in (("closed", 1.0),):
            pose_hand(close); frame(h, (0, 1, 0), lens=70); render(os.path.join(OUT, f"trial_hand_{tag}.png"), 384, 12); pose_hand(0)
        r = tree("T0_CHR_Robot"); isolate(r, "T0_CHR_Robot"); SC.camera = bpy.data.objects["T0_CHR_Robot_cam"]; render(os.path.join(OUT, "trial_robot.png"), 384, 12, 0.75)
        u = tree("T0_CHR_HumanHand"); isolate(u, "T0_CHR_HumanHand"); SC.camera = bpy.data.objects["T0_CHR_HumanHand_cam"]; render(os.path.join(OUT, "trial_human.png"), 384, 12, 0.75)
        return
    if name == "robot":
        r = tree("T0_CHR_Robot"); cart = tree("T0_PRP_AVCart")
        def box(objs):
            pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
            return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        (rl, rh), (cl, ch) = box(r), box(cart)
        root = bpy.data.objects["T0_CHR_Robot"]; root.location = root.location + Vector(((cl.x + ch.x - rl.x - rh.x) / 2, (cl.y + ch.y - rl.y - rh.y) / 2, ch.z - rl.z))   # stand it on the cart's centre, in memory only
        bpy.context.view_layer.update(); isolate(r + cart, "T0_PRP_AVCart"); cam = frame(r + cart, (0.25, 1, -0.12), lens=60); render(os.path.join(OUT, "robot_cart.png"), SIZE, SAMPLES, 1.0)
        from bpy_extras.object_utils import world_to_camera_view                 # where the cursor slot lands in the image, so the Night can blink it there
        dg = bpy.context.evaluated_depsgraph_get(); cur = bpy.data.objects["Robot_Cursor"].evaluated_get(dg).matrix_world.translation
        u, v, _ = world_to_camera_view(SC, cam, cur); write_anchor("robot_cart", "cursor", [u, 1 - v]); return
    if name.startswith("hand_"):
        n = int(name.split("_")[1]); h = hand_objs(); isolate(h, "T0_CHR_Robot"); pose_hand(n / 27); light_beads(n)
        c = frame(h, HAND_VIEW, lens=70); key_light(c.location, HAND_VIEW, 40); render(os.path.join(OUT, f"hand_{n:02d}.png"), SIZE, SAMPLES); return
    if name.startswith("human_"):
        u = tree("T0_CHR_HumanHand"); isolate(u, "T0_CHR_HumanHand"); SC.camera = bpy.data.objects["T0_CHR_HumanHand_cam"]; render(os.path.join(OUT, f"{name}.png"), SIZE, SAMPLES, 0.75); return
    if name in ("badge", "chestdoor", "chair"):
        objs = {"badge": [bpy.data.objects["Robot_Badge"], bpy.data.objects["Robot_BadgeText"]], "chestdoor": [bpy.data.objects["Robot_ChestDoor"]], "chair": tree("T0_PRP_Chair")}[name]
        isolate(objs, "T0_PRP_Chair" if name == "chair" else "T0_CHR_Robot"); c = frame(objs, (0, 1, -0.1), lens=85); key_light(c.location, (0.3, 1, -0.4), 30)
        render(os.path.join(OUT, f"{name}.png"), SIZE // 2 if name == "badge" else SIZE, SAMPLES); return
    raise SystemExit(f"unknown job {name}")


HAND_VIEW = (1, -0.8, 0.5)   # three-quarter: the palm towards us, fingers up-left, the arm from lower right; the grip reads
jobs = ["robot", "badge", "chestdoor", "chair", "human_push"] + [f"hand_{k:02d}" for k in range(28)] if JOB == "all" else JOB.split(",")
for j in jobs: job(j)
print("DONE", jobs)
