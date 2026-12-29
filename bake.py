# Joins the room into web-ready pieces, exports web_next/room.glb, then bakes daylight/evening light maps and reflection probes.
# Everything is written to web_next/. When it is finished, node go_live.mjs moves it to web/ in one go.
import bpy, json, math, os, time, numpy as np
from mathutils import Matrix, Vector
F = .3048; N = 3072; LOG = None
def atlas(n): return 'B' if n.startswith('P_') else 'C' if n.startswith('O_') else 'A'   # our room, parents' home, outdoors
def unwrap(L):
    vl = bpy.context.view_layer; bpy.ops.object.select_all(action='DESELECT')
    for o in L: k = o.data.uv_layers.new(name='LM'); o.data.uv_layers['UVMap'].active_render = True; o.data.uv_layers.active = k; o.select_set(True)
    vl.objects.active = L[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in L:   # the neighbours are far away: give them less of the map, so our own walls stay sharp
        if o.name == 'O_NEIGH': d = o.data.uv_layers['LM'].data; u = np.empty(len(d)*2, np.float32); d.foreach_get('uv', u); d.foreach_set('uv', u*.45)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0011, margin_method='FRACTION', shape_method='AABB', rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def prep(R):
    os.makedirs(R+'web_next/light', exist_ok=True)
    vl = bpy.context.view_layer; C = bpy.data.collections; out = []
    for c in C: c.hide_viewport = c.hide_render = False
    vl.update()
    for c in list(C):
        if c.name == 'RIG': continue
        every = c.name.startswith('DOOR') or c.name == 'VIEW'
        for tag, obs in (('', [o for o in c.objects if not (o.get('nolm') or every)]), ('__p', [o for o in c.objects if o.get('nolm') or every])):
            if not obs: continue
            bpy.ops.object.select_all(action='DESELECT')
            for o in obs:
                if o.data.users > 1: o.data = o.data.copy()
                o.select_set(True)
            vl.objects.active = obs[0]; bpy.ops.object.convert(target='MESH')
            for o in obs:
                L = o.data.uv_layers
                while len(L) > 1: L.remove(L[-1])
                if len(L): L[0].name = 'UVMap'
                t = tris(o)
                if t > 7000: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = max(.3, 7000/t); vl.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
            vl.objects.active = obs[0]
            if len(obs) > 1: bpy.ops.object.join()
            o = vl.objects.active; o.name = c.name+tag; o['nolm'] = 1 if tag else 0; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); out.append(o.name)
    lm = [bpy.data.objects[n] for n in out if not n.endswith('__p')]; t = time.time()
    for S in 'ABC': unwrap([o for o in lm if atlas(o.name) == S])
    bpy.ops.object.select_all(action='DESELECT')
    for n in out: bpy.data.objects[n].select_set(True)
    for im in bpy.data.images:
        if im.size[0] >= 1024 and any(t in im.name for t in ('_arm_', 'frame_01', 'table', '_nor_', '_rough_', '_metal_', 'clock', 'book', 'vase', 'leaves', 'basket_01_diff')): im.scale(512, 512)
        if im.size[0] >= 512 and '_arm_' in im.name: im.scale(256, 256)
    bpy.ops.export_scene.gltf(filepath=R+'web_next/room.glb', export_format='GLB', use_selection=True, export_image_format='JPEG', export_image_quality=84, export_cameras=False, export_lights=False, export_apply=False, export_animations=False)
    area = dict(A=0, B=0, C=0)
    for o in lm:
        u = np.empty(len(o.data.loops)*2, np.float32); o.data.uv_layers['LM'].data.foreach_get('uv', u); o.data.calc_loop_triangles(); L = np.empty(len(o.data.loop_triangles)*3, np.int32); o.data.loop_triangles.foreach_get('loops', L); q = u.reshape(-1, 2)[L.reshape(-1, 3)]
        area[atlas(o.name)] += float(np.abs(np.cross(np.c_[q[:, 1]-q[:, 0], np.zeros(len(q))], np.c_[q[:, 2]-q[:, 0], np.zeros(len(q))])[:, 2]).sum()/2)
    return {'names': out, 'tris': sum(tris(bpy.data.objects[n]) for n in out), 'mb': os.path.getsize(R+'web_next/room.glb')/1e6, 'uv_s': time.time()-t, 'uv_fill': area}
def setup(cfg, eve):
    D = bpy.data.objects
    for n, x, y in (('DOOR_MAIN__p', 13.62, .1), ('DOOR_PMAIN__p', 44.07, .1)): h = Matrix.Translation((x*F, y*F, 0)); D[n].matrix_world = h @ Matrix.Rotation(math.pi/2, 4, 'Z') @ h.inverted()
    for o in D:
        if o.type == 'MESH': o.hide_render = False
        if o.type == 'LIGHT':
            day = 'window' in o.name or o.name == 'Sun'
            if day: o.hide_render = eve; continue
            if 'e' not in o: o['e'] = o.data.energy*1.4
            o.hide_render = not eve and o.name.startswith('O '); o.data.energy = o['e']*(1 if eve else .55)
    bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[1].default_value = .012 if eve else .6
    for n in ('glow', 'led'): next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = {'glow': 6, 'led': 5}[n]*(1 if eve else .6)
    for n in ('rgb1', 'rgb2', 'rgb3'): next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 0   # their colours change, so the viewer adds this glow live
    next(x for x in bpy.data.materials['outside'].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = .02 if eve else 1.6
def daylight_only():
    """day light maps hold sun and sky alone; the viewer adds the lamps from the evening map, room by room"""
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and not ('window' in o.name or o.name == 'Sun'): o.hide_render = True
    for n in ('glow', 'led'): next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 0
def srgb(a): return np.where(a <= .0031308, a*12.92, 1.055*np.power(np.maximum(a, 1e-9), 1/2.4)-.055)
def fill(a, m):
    """grows colours into the empty parts of the map, so nothing blends with black at the edges"""
    P = [(a*m[..., None], m)]
    while P[-1][0].shape[0] % 2 == 0:
        q, k = P[-1]; h = q.shape[0]//2; P.append((q.reshape(h, 2, h, 2, 3).sum((1, 3)), k.reshape(h, 2, h, 2).sum((1, 3))))
        w = P[-1][1]; P[-1] = (P[-1][0]/np.maximum(w, 1e-6)[..., None]*(w > 0)[..., None], (w > 0).astype(np.float32))
    up = P[-1][0]
    for q, k in P[-2::-1]: up = up.repeat(2, 0).repeat(2, 1); up = np.where(k[..., None] > 0, q, up)
    return up
def finish(im, path):
    raw = np.empty(N*N*4, np.float32); im.pixels.foreach_get(raw); raw = raw.reshape(N, N, 4)[..., :3]; m = (raw.sum(2) > 0).astype(np.float32); a = denoise(im, path)
    # the outermost pixels have mixed with the empty background: take their colour from just inside, then fill the empty parts
    sh = lambda q, dy, dx: np.roll(q, (dy, dx), (0, 1)); E8 = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]; core = m.copy()
    for e in E8: core = np.minimum(core, sh(m, *e))
    T = np.zeros_like(a); K = np.zeros((N, N), np.float32)
    for e in E8: c = sh(core, *e); T += sh(a, *e)*c[..., None]; K += c
    a = np.where(((m > 0) & (core == 0) & (K > 0))[..., None], T/np.maximum(K, 1)[..., None], a); a = fill(a, m)
    # gentle 3x3 smoothing that ignores empty pixels and keeps shadow edges
    L = np.log(a.mean(2)+.02); S = np.zeros_like(a); W = np.zeros((N, N), np.float32)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            sh = lambda q: np.roll(q, (dy, dx), (0, 1)); w = np.exp(-(dx*dx+dy*dy)/3.0-((sh(L)-L)/.22)**2); S += sh(a)*w[..., None]; W += w
    a = S/np.maximum(W, 1e-6)[..., None]; sc = float(np.clip(np.percentile(a.max(2)[m > 0], 99.6), .5, 6))
    o = bpy.data.images.new('o', N, N); q = np.ones((N, N, 4), np.float32); q[..., :3] = srgb(np.clip(a/sc, 0, 1)); o.pixels.foreach_set(q.ravel()); o.file_format = 'JPEG'; o.filepath_raw = path; o.save(quality=86); bpy.data.images.remove(o); return sc, float(a[m > 0].mean())
def denoise(im, path):
    """Open Image Denoise on the light map, run through a tiny compositor scene"""
    s = bpy.data.scenes.new('DN'); s.render.resolution_x = s.render.resolution_y = N; s.render.resolution_percentage = 100; s.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in s.render.bl_rna.properties['engine'].enum_items] else 'CYCLES'
    c = bpy.data.objects.new('DNC', bpy.data.cameras.new('DNC')); s.collection.objects.link(c); s.camera = c
    t = bpy.data.node_groups.new('DN', 'CompositorNodeTree'); t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); s.compositing_node_group = t; s.render.use_compositing = True
    a = t.nodes.new('CompositorNodeImage'); a.image = im; d = t.nodes.new('CompositorNodeDenoise'); o = t.nodes.new('NodeGroupOutput'); t.links.new(a.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0])
    for q in d.inputs:
        if q.name == 'HDR': q.default_value = True
    f = path[:-4]+'.exr'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = f; s.view_settings.view_transform = 'Raw' if False else s.view_settings.view_transform
    bpy.ops.render.render(write_still=True, scene=s.name); q = bpy.data.images.load(f); q.colorspace_settings.name = 'Non-Color'; v = np.empty(N*N*4, np.float32); q.pixels.foreach_get(v); bpy.data.images.remove(q); os.remove(f)
    cam = c.data; bpy.data.scenes.remove(s); bpy.data.node_groups.remove(t); bpy.data.objects.remove(c); bpy.data.cameras.remove(cam); return np.maximum(v.reshape(N, N, 4)[..., :3], 0)
def probes(R, tag, S):
    sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y = 1024, 512; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -2; sc.cycles.samples = 96; sc.cycles.use_denoising = True
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
    c = bpy.data.objects.get('PANO') or bpy.data.objects.new('PANO', bpy.data.cameras.new('PANO'))
    if not c.users_collection: sc.collection.objects.link(c)
    c.data.type = 'PANO'
    try: c.data.panorama_type = 'EQUIRECTANGULAR'
    except Exception: c.data.cycles.panorama_type = 'EQUIRECTANGULAR'
    c.data.clip_start = .02; sc.camera = c
    for n, p in S.items(): c.location = Vector(p)*F; c.rotation_euler = (math.pi/2, 0, -math.pi/2); r.filepath = f'{R}web_next/light/probe_{n}_{tag}.jpg'; bpy.ops.render.render(write_still=True)
def start(R, cfgs, samples=160, probe=True):
    """runs in small steps from a timer, so Blender stays responsive"""
    global LOG
    LOG = R+'web_next/light/progress.json'; sc = bpy.context.scene; g = {}; exec(open(R+'render.py').read(), g); st = {'done': [], 'scale': {}, 't0': time.time(), 'error': None, 'finished': False}
    if os.path.exists(R+'web/light/scale.json'): st['scale'] = json.load(open(R+'web/light/scale.json'))
    p = bpy.context.preferences.addons['cycles'].preferences; sc.render.engine = 'CYCLES'; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'; sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 5; sc.cycles.sample_clamp_indirect = 4; sc.render.use_persistent_data = False  # reuse makes later bakes come out empty
    im = bpy.data.images.get('LMBAKE') or bpy.data.images.new('LMBAKE', N, N, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for m in bpy.data.materials:
        if not m.node_tree: continue
        n = m.node_tree.nodes.get('LMB') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'LMB'; n.image = im
        for x in m.node_tree.nodes:
            x.select = False
            if x.type == 'NORMAL_MAP': x.inputs['Strength'].default_value = 0
        n.select = True; m.node_tree.nodes.active = n
    Q = []; last = None   # day or evening light is set up again whenever it changes, so any order works
    for c in cfgs:
        cfg, eve = c[0], c.endswith('eve'); Q += [('setup', cfg, eve)] if eve != last else []; last = eve; Q.append(('bake', c)); Q.append(('save', c))
        if cfg == cfgs[0][0] and probe: Q.append(('probe', c))
    def step():
        if bpy.app.driver_namespace.get('STOP'): Q.clear(); return None
        try:
            k = Q.pop(0)
            if k[0] == 'setup': setup(k[1], k[2])
            elif k[0] == 'bake':
                if k[1].endswith('day'): daylight_only()
                # one joined copy bakes in a single pass; swinging doors stay out so they leave no shadow behind
                vl = bpy.context.view_layer; bpy.ops.object.select_all(action='DESELECT'); obs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.get('nolm') and atlas(o.name) == k[1][0]]; swing = [o for o in bpy.data.objects if o.name.startswith('DOOR_') and 'MAIN' not in o.name]
                for o in swing: o.hide_render = True
                cp = []
                for o in obs: c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); c.hide_viewport = False; cp.append(c); o.hide_render = True
                for c in cp: c.select_set(True)
                vl.objects.active = cp[0]; bpy.ops.object.join(); c = vl.objects.active; c.name = 'JOIN'; c.data.uv_layers.active = c.data.uv_layers['LM']; c.data.uv_layers['UVMap'].active_render = True
                sc.cycles.samples = samples; sc.cycles.use_denoising = False
                try: bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True, target='IMAGE_TEXTURES')
                finally: bpy.data.objects.remove(c, do_unlink=True)
                for o in obs: o.hide_render = False
                for o in swing: o.hide_render = False
                q = np.empty(N*N*4, np.float32); im.pixels.foreach_get(q); lit = float((q.reshape(-1, 4)[:, :3].sum(1) > 0).mean()); st['lit_'+k[1]] = lit
                if lit < .2: raise RuntimeError(f'{k[1]} bake is mostly empty: {lit:.2f}')
            elif k[0] == 'save': st['scale'][k[1]], st['mean_'+k[1]] = finish(im, f'{R}web_next/light/lm_{k[1]}.jpg')
            else: setup(k[1][0], k[1].endswith('eve')); probes(R, k[1][2:], {'hall': (10.6, 8.6, 4.6), 'bed': (11.4, 19.6, 4.6), 'bath': (16.2, 20.4, 4.6), 'phall': (38.8, 10.2, 4.6), 'pkit': (31.8, 6.4, 4.6), 'pbed': (27.8, 18.0, 4.6), 'pbath': (25.6, 12.2, 4.6), 'out': (-5, 9, 6)})
            st['done'].append([str(k), round(time.time()-st['t0'], 1)])
        except Exception as e: st['error'] = repr(e); Q.clear()
        if not Q: st['finished'] = True; json.dump(st['scale'], open(R+'web_next/light/scale.json', 'w'))
        json.dump(st, open(LOG, 'w')); return .2 if Q else None
    bpy.app.timers.register(step, first_interval=.3)
