"""Render stage shots: blender -b Master.blend -P render_shots.py -- [--res 960] [--spp 96] [--out dir] SCENE [CAM[@frame] ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
a = sys.argv[sys.argv.index('--') + 1:]
opt = {'--res': 960, '--spp': 96, '--out': os.path.join(ROOT, 'previews')}
while a and a[0] in opt:
    opt[a[0]] = type(opt[a[0]])(a[1]); a = a[2:]
sc = bpy.data.scenes[a[0]]
bpy.context.window.scene = sc
shots = a[1:] or [o.name for o in sc.collection.all_objects if o is not None and o.type == 'CAMERA' and 'CCTV' not in o.name]
for s in shots:
    name, _, fr = s.partition('@'); c = bpy.data.objects[name]
    sc.camera = c; apply_state(sc, c.get('state', '')); f = int(fr) if fr else 1; bpy.context.scene.frame_set(f); sc.frame_set(f)   # render takes the frame from the context scene
    rx, ry = c.get('res', (4, 3)); w = opt['--res']
    sc.render.resolution_x = w; sc.render.resolution_y = int(w * ry / rx); sc.render.resolution_percentage = 100
    sc.cycles.samples = opt['--spp']
    sc.render.filepath = os.path.join(opt['--out'], '_shot_%s%s.png' % (name, ('_f' + fr) if fr else ''))
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print('SHOT', sc.render.filepath)
