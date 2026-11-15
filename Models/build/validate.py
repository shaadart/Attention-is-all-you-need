"""Validate every asset bay against _spec.json and write validation.json + a table."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
bpy.context.scene.frame_set(1); rows = []
for a in SPEC['assets']:
    aid = a['id']; obs = asset_meshes(aid); core = [o for o in obs if not o.get('nodim') and not o.get('variant')]
    lo, hi = bbox(core) if core else (V(), V()); d = [(hi[i] - lo[i]) * 100 for i in range(3)]; fails = []
    if a['dims'] and len(a['dims']) == 3:
        if any(abs(d[i] - a['dims'][i]) > 1.0 for i in range(3)): fails.append('dims')
        dims = '%.1f x %.1f x %.1f' % tuple(d)
    elif a['dims']: dims = '%.0f long' % (bpy.data.objects['Cable'].get('length_m', 0) * 100)
    else: dims = 'various'
    tris = tris_of(obs)
    if a['tris'] and tris > a['tris']: fails.append('tris')
    ng = sum(1 for o in obs for p in o.data.polygons if len(p.vertices) > 4)
    if aid in ('T0_CHR_Robot', 'T0_CHR_HumanHand') and ng: fails.append('ngons %d' % ng)
    if a['uv']:
        seen = set()
        for o in obs:
            if o.data.name in seen or not len(o.data.polygons): continue
            seen.add(o.data.name)
            if len(o.data.uv_layers) < 2: fails.append('uv'); break
            uv = [0.0] * (len(o.data.loops) * 2); o.data.uv_layers[0].uv.foreach_get('vector', uv)
            if min(uv) < -1e-4 or max(uv) > 1 + 1e-4: fails.append('uv bounds'); break
    arms = [o for o in bpy.data.collections[aid].objects if o.type == 'ARMATURE' and not o.get('variant')]
    keys = [o for o in obs if o.data.shape_keys]
    rig = ', '.join(['%d bones' % len(x.data.bones) for x in arms] + ['%d shape keys' % (len(o.data.shape_keys.key_blocks) - 1) for o in keys]) or '-'
    mats_ = sorted({m.name.split('_MAT_')[-1] for o in obs for m in o.data.materials if m})
    rows.append({'asset': aid, 'dims': dims, 'spec': a['dims'], 'tris': tris, 'budget': a['tris'], 'rig': rig, 'materials': mats_, 'result': 'PASS' if not fails else 'FAIL: ' + ', '.join(fails)})
json.dump(rows, open(os.path.join(ROOT, 'validation.json'), 'w'), indent=1)
for r in rows: print('VAL | %s | %s | %d/%s | %s | %s | %s' % (r['asset'], r['dims'], r['tris'], r['budget'], r['rig'], ' '.join(r['materials'][:6]) + (' +%d' % (len(r['materials']) - 6) if len(r['materials']) > 6 else ''), r['result']))
