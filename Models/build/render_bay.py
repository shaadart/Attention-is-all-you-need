"""Render inspection cells: blender -b Master.blend -P render_bay.py -- [--res 960] [--spp 64] [--frame 20] [--az deg] ID ..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
a = sys.argv[sys.argv.index('--') + 1:]
opt = {'--az': 999.0, '--el': 12.0, '--zoom': 1.0, '--res': 960, '--spp': 64, '--frame': 20, '--out': os.path.join(ROOT, 'previews')}
while a and a[0] in opt:
    opt[a[0]] = type(opt[a[0]])(a[1]); a = a[2:]
sc = bpy.data.scenes['ASSETS']; sc.frame_set(opt['--frame'])
sc.render.resolution_x = opt['--res']; sc.render.resolution_y = opt['--res'] * 3 // 4; sc.render.resolution_percentage = 100
sc.cycles.samples = opt['--spp']
for aid in a or [x['id'] for x in SPEC['assets']]:
    if aid not in bpy.data.collections: continue
    for row in sc.view_layers[0].layer_collection.children:
        for lc in row.children:
            if lc.exclude != (lc.name != aid): lc.exclude = lc.name != aid   # re-setting the same value would latch children excluded
            if lc.name == aid:
                for ch in lc.children: ch.exclude = False
    sc.camera = cam = bpy.data.objects[aid + '_cam']
    if opt['--az'] != 999.0:   # ad-hoc inspection angle
        lo, hi = bbox(asset_meshes(aid)); cen = (lo + hi) / 2; R = (hi - lo).length / 2
        az, el = rad(opt['--az']), rad(opt['--el'])
        d = V((sin(az) * cos(el), -cos(az) * cos(el), sin(el))) * (R / sin(math.atan(13.5 / 50) * 0.92) / opt['--zoom'])
        cam.matrix_world = look_at(cen + d, cen)
        sc.render.filepath = os.path.join(opt['--out'], '_cell_%s_az%d.png' % (aid, opt['--az']))
        bpy.ops.render.render(write_still=True, scene='ASSETS'); continue
    sc.render.filepath = os.path.join(opt['--out'], '_cell_%s.png' % aid)
    bpy.ops.render.render(write_still=True, scene='ASSETS')
