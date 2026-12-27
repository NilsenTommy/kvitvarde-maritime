"""Studio product photos from the library's .blend files.  python3 render.py <library repo> <out folder> id ..."""
import json, math, os, sys
lib, out = map(os.path.abspath, sys.argv[1:3]); sys.path.insert(0, f'{lib}/source')
import bpy
from PIL import Image, ImageDraw
from felles.blend import lys_og_kamera, tilpass, bilde
cat = {m['id']: m for m in json.load(open(f'{lib}/catalog.json'))['models']}
W, H = 1440, 1080
def backdrop():
    top, bot = (226, 232, 231), (247, 249, 249); g = Image.new('RGB', (1, H))
    for y in range(H):
        t = min(1, y / H * 1.25); g.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bot)))
    return g.resize((W, H)).convert('RGBA')
SCR = os.environ.get('SCREENS', '/home/claude/work/screens')
# Products shown with the units that are mounted on them, placed as in a layout from the library.
MOUNTED = {'console-main': ('bridge-coastal-cargo', ['display-24#1', 'display-24#2', 'display-24#3'])}
def glow(objects, folder, prefix):
    for o in [o for o in objects if o.name.split('.')[0].startswith('SKJERM_')]:
        f = f'{folder}/{prefix}.{o.name.split(".")[0][7:]}.png'
        if not os.path.exists(f): continue
        m = bpy.data.materials.new(prefix + o.name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f)
        m.node_tree.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0
        b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .35
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
def screens(i):
    glow(list(bpy.context.scene.collection.all_objects), f'{SCR}/{i}', i)
    if i not in MOUNTED: return
    from mathutils import Matrix
    layout, parts = MOUNTED[i]; o = json.load(open(f'{lib}/layouts/{layout}/layout.json'))
    T = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    M = lambda p: T @ Matrix([[p['matrise'][c * 4 + r] for c in range(4)] for r in range(4)]) @ T.inverted()
    base = M(next(p for p in o['plasser'] if p['modell'] == i))
    for p in o['plasser']:
        if p['id'] not in parts: continue
        with bpy.data.libraries.load(f'{lib}/{cat[p["modell"]]["path"]}/model.blend', link=False) as (a, b): b.collections = [p['modell']]
        bpy.context.scene.collection.children.link(b.collections[0]); bpy.context.view_layer.update()
        new = list(b.collections[0].all_objects); at = base.inverted() @ M(p)
        for x in [x for x in new if x.parent not in new]: x.matrix_world = at @ x.matrix_world
        bpy.context.view_layer.update(); glow(new, f'{SCR}/{layout}', p['id'].replace('#', '-'))
for i in sys.argv[3:]:
    d = f'{lib}/{cat[i]["path"]}'; bpy.ops.wm.open_mainfile(filepath=f'{d}/model.blend'); sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT')]: bpy.data.objects.remove(o)
    if not any(o.type == 'MESH' for o in sc.collection.all_objects): sc.collection.children.link(bpy.data.collections[i])
    screens(cat[i]['id'])
    bpy.context.view_layer.update()
    P = [o.matrix_world @ __import__('mathutils').Vector(c) for o in sc.collection.all_objects if o.type == 'MESH' and not o.hide_render for c in o.bound_box]
    lo = [min(p[k] for p in P) for k in range(3)]; hi = [max(p[k] for p in P) for k in range(3)]
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]; size = max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
    s = type('S', (), {})(); s.scene = sc
    lys_og_kamera(s, mid, size, asimut=-32, hoyde=22, gulv=False)
    bg = sc.world.node_tree.nodes['Background']; bg.inputs[1].default_value = .85
    r = size * 6; me = bpy.data.meshes.new('_studio_floor'); z = lo[2] - size * .001
    me.from_pydata([(mid[0] - r, mid[1] - r, z), (mid[0] + r, mid[1] - r, z), (mid[0] + r, mid[1] + r, z), (mid[0] - r, mid[1] + r, z)], [], [(0, 1, 2, 3)])
    f = bpy.data.objects.new('_studio_floor', me); sc.collection.objects.link(f); f.is_shadow_catcher = True
    tilpass(s, (W, H), luft=.08, alltid=True); sc.camera.data.clip_end = 5000
    sc.render.film_transparent = True
    png = f'{out}/{i}.png'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .15
    sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = png; bpy.ops.render.render(write_still=True)
    a = Image.open(png).convert('RGBA'); b = backdrop(); b.alpha_composite(a); b.convert('RGB').save(f'{out}/{i}.jpg', quality=86, progressive=True); os.remove(png)
    print('PHOTO', i, flush=True)
