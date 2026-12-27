# Cloth simulation for pillows, sofa cushions and the duvet. Saves plain meshes (feet) to assets/sim.npz
import bpy, bmesh, math, numpy as np
F = .3048
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
def cloth(o, frames, **k):
    m = o.modifiers.new('c', 'CLOTH'); s = m.settings; s.quality = 8; s.mass = .25
    s.tension_stiffness = s.compression_stiffness = k.get('stiff', 15); s.shear_stiffness = k.get('shear', 8); s.bending_stiffness = k.get('bend', .5); s.air_damping = k.get('air', 2)
    if 'pin' in k: s.vertex_group_mass = k['pin']
    if 'press' in k: s.use_pressure = True; s.uniform_pressure_force = k['press']; s.effector_weights.gravity = 0; s.shrink_min = k.get('shrink', 0)
    c = m.collision_settings; c.use_collision = 'press' not in k; c.distance_min = .006; c.friction = 12; c.collision_quality = 3
    c.use_self_collision = k.get('selfc', False); c.self_distance_min = .006
    m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames
    for f in range(1, frames+1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)/F, [tuple(p.vertices) for p in me.polygons]
def pillow(w, h, t, n=30, **k):
    """closed fabric bag w x h (ft); t = starting thickness, gives a boxed cushion"""
    clear(); bm = bmesh.new(); nx, ny = n, max(8, round(n*h/w)); V = {}
    lay = [-t/2, t/2] if t else [0, 0]
    for s in (0, 1):
        for i in range(nx+1):
            for j in range(ny+1):
                e = i in (0, nx) or j in (0, ny)
                V[s, i, j] = V[0, i, j] if (s and e and not t) else bm.verts.new(((i/nx-.5)*w*F, (j/ny-.5)*h*F, (lay[s]+(0 if e else (.02 if s else -.02)))*F))
        for i in range(nx):
            for j in range(ny):
                q = [V[s, i, j], V[s, i+1, j], V[s, i+1, j+1], V[s, i, j+1]]; bm.faces.new(q if s else q[::-1])
    if t:   # side wall with 3 rows
        ring = [(i, 0) for i in range(nx)]+[(nx, j) for j in range(ny)]+[(i, ny) for i in range(nx, 0, -1)]+[(0, j) for j in range(ny, 0, -1)]
        rows = [[V[0, i, j] for i, j in ring]]
        for r in (1, 2): rows.append([bm.verts.new((V[0, i, j].co.x, V[0, i, j].co.y, (-t/2+t*r/3)*F)) for i, j in ring])
        rows.append([V[1, i, j] for i, j in ring]); L = len(ring)
        for r in range(3):
            for a in range(L): bm.faces.new((rows[r][a], rows[r][(a+1) % L], rows[r+1][(a+1) % L], rows[r+1][a]))
    me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o)
    return cloth(o, k.pop('frames', 26), **k)
def duvet():
    clear()
    def col(x0, x1, y0, y1, z0, z1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2*F, (y0+y1)/2*F, (z0+z1)/2*F)); o = bpy.context.object; o.scale = ((x1-x0)*F, (y1-y0)*F, (z1-z0)*F); bpy.ops.object.transform_apply(scale=True)
        b = o.modifiers.new('b', 'BEVEL'); b.width = .12*F; b.segments = 3; o.modifiers.new('k', 'COLLISION'); o.collision.thickness_outer = .008; o.collision.cloth_friction = 15
    col(.25, 6.75, 17, 23, .3, 1.85)
    x0, x1, y0, y1, d = 2.25, 7.75, 15.75, 24.25, .105; nx, ny = round((x1-x0)/d), round((y1-y0)/d); rs = np.random.default_rng(3)
    ph = rs.random(6)*6.3
    vs = [((x0+i*d)*F, (y0+j*d)*F, (1.93+.05*math.sin(i*.33+ph[0]+.6*math.sin(j*.13))+.05*math.sin(j*.27+ph[1]+.5*math.sin(i*.2)))*F) for i in range(nx+1) for j in range(ny+1)]
    fs = [(i*(ny+1)+j, (i+1)*(ny+1)+j, (i+1)*(ny+1)+j+1, i*(ny+1)+j+1) for i in range(nx) for j in range(ny)]
    me = bpy.data.meshes.new('d'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o)
    g = o.vertex_groups.new(name='pin'); g.add([i*(ny+1)+j for i in range(nx+1) for j in range(ny+1) if abs(j-ny/2) < 4 and i < nx*.7], 1, 'REPLACE')
    v, f = cloth(o, 45, pin='pin', stiff=12, shear=4, bend=1.2, air=3); return v, f, (nx, ny)
def run(path):
    out = {}
    for n, a in dict(pillow=dict(w=2.4, h=1.55, t=0, press=7, stiff=12, bend=.3), square=dict(w=1.55, h=1.55, t=0, press=8, stiff=12, bend=.3), seat=dict(w=2.42, h=2.25, t=.55, press=.9, stiff=25, bend=2, frames=20), back=dict(w=2.42, h=1.75, t=.45, press=1.6, stiff=20, bend=1.2, frames=20)).items():
        v, f = pillow(**a); out[n+'_v'] = v; out[n+'_f'] = np.array(f, np.int32)
    v, f, s = duvet(); out['duvet_v'] = v; out['duvet_f'] = np.array(f, np.int32); out['duvet_s'] = np.array(s)
    np.savez_compressed(path, **out); return {k: [np.round(x.min(0), 2).tolist(), np.round(x.max(0), 2).tolist(), len(x)] for k, x in out.items() if k.endswith('_v')}
