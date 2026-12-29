# Parametric room model. All sizes below are in FEET. Origin = inside bottom-left corner, y runs towards the washroom end.
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
F = 0.3048
H = 9.5            # ceiling height (assumed)
random.seed(4); rng = np.random.default_rng(4)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for d in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras, bpy.data.lights):
    for x in list(d):
        if x.users == 0: d.remove(x)
sc = bpy.context.scene
cur = None
def group(n):
    global cur
    cur = bpy.data.collections.new(n); sc.collection.children.link(cur)

# ---------- textures ----------
def img(name, a):
    a = np.clip(a, 0, 1); h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h)
    px = np.ones((h, w, 4), np.float32); px[..., :3] = a[::-1]
    im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
def hexc(s): return np.array([int(s[i:i+2], 16)/255 for i in (1, 3, 5)])
def lin(s):
    c = hexc(s); return tuple(np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4))+(1,)
def grain(h, w, along=0, s=1.0):
    n = np.zeros(w if along == 0 else h)
    L = w if along == 0 else h
    t = np.arange(L)/L*2*np.pi
    for f in range(1, 40):
        n += np.sin(t*f*3+rng.random()*6.3)*rng.random()/f**.5
    o = (h if along == 0 else w); u = np.arange(o)/o*2*np.pi
    wob = (np.sin(u+1)*6+np.sin(2*u)*3).astype(int)
    out = np.stack([np.roll(n, k) for k in wob])
    out = out/np.abs(out).max()+rng.normal(0, .12, (h, w))*.6
    return (out if along == 0 else out.T)*s
def planks(base):
    a = np.zeros((768, 768, 3)); pw = 128
    for i in range(6):
        off = [0, 420, 200, 610, 330, 90][i]
        for j in range(2):
            tone = 1+rng.uniform(-.07, .07)
            seg = hexc(base)*tone+grain(384, pw, 0, .045)[..., None]
            seg[:2] *= .72; seg[:, :2] *= .72
            rows = (np.arange(384)+j*384+off) % 768
            a[np.ix_(rows, range(i*pw, (i+1)*pw))] = seg
    return a
def wood(base, s=.05): return hexc(base)+grain(512, 512, 0, s)[..., None]*np.array([1, .9, .75])
def cloth(base, s=.05):
    y, x = np.mgrid[0:256, 0:256]
    return hexc(base)+((np.sin(x*np.pi/4)*np.sin(y*np.pi/4))*s*.6+rng.normal(0, s*.5, (256, 256)))[..., None]
def marble(base, g=True):
    y, x = np.mgrid[0:512, 0:512]/512*2*np.pi
    v = np.zeros((512, 512))
    for k in range(5): v += np.sin(x*rng.integers(1, 4)+y*rng.integers(1, 4)+2*np.sin(x*rng.integers(1, 3)+rng.random()*6))/(k+1)
    a = hexc(base)-(np.exp(-(v*5)**2)*.035)[..., None]
    if g: a[:3] *= .8; a[:, :3] *= .8
    return a
def rug():
    a = cloth('#e4dccd', .06); a = np.tile(a, (2, 2, 1)); y, x = np.mgrid[0:512, 0:512]
    d = np.abs((x+y) % 128-64) ; e = np.abs((x-y) % 128-64)
    a[(d < 4) | (e < 4)] *= .72; return a
def code(w, h, cols, side=True):
    a = np.ones((h, w, 3))*hexc('#12181f'); pal = [hexc(c) for c in ('#7ee0b8', '#8fb8ff', '#f2b880', '#d9dee6', '#e88f9c', '#6f7c8c')]
    x0 = 0
    if side:
        a[:, :int(w*.13)] = hexc('#1a222b'); x0 = int(w*.13)
        for r in range(12, h//2, 14): a[r:r+5, 14+rng.integers(0, 2)*10:14+rng.integers(40, int(w*.11))] = hexc('#8494a6')
    a[:12] = hexc('#26313c'); cw = (w-x0)//cols
    for c in range(cols):
        X = x0+c*cw; a[:, X:X+2] = hexc('#26313c'); ind = 0
        for r in range(22, h-14, 12):
            a[r:r+5, X+8:X+16] = hexc('#3c4a58')
            ind = max(0, min(4, ind+rng.integers(-1, 2)))
            if rng.random() < .12: continue
            p = X+26+ind*14
            for _ in range(rng.integers(1, 6)):
                q = p+rng.integers(12, 60)
                if q > X+cw-10: break
                a[r:r+5, p:q] = pal[rng.integers(0, 6)]; p = q+7
    a[-9:] = hexc('#2f7f6b'); return a
def scene_pic():
    y, x = np.mgrid[0:288, 0:512]; a = np.ones((288, 512, 3))*hexc('#f3c9a0')
    a = a*(1-(y/288)[..., None]*.25); a[(x-350)**2+(y-120)**2 < 1500] = hexc('#fff3d8')
    for k, c in enumerate(('#7f9d9a', '#4e7672', '#28504d')):
        a[y > 150+k*38+22*np.sin(x/60+k*2)+9*np.sin(x/21+k)] = hexc(c)
    return a
def art(k):
    y, x = np.mgrid[0:384, 0:256]; a = np.ones((384, 256, 3))*hexc('#f2ece0')
    a[(x-150)**2+(y-130)**2 < 3600] = hexc(['#c8775a', '#d9a441'][k])
    a[y > 230+30*np.sin(x/45+k*2)] = hexc('#41645a'); a[y > 295+22*np.sin(x/35+1+k)] = hexc('#233f3a')
    b = np.zeros((384, 256), bool); b[24:-24, 24:-24] = 1; a[~b] = hexc('#faf8f3'); return a

MAT = {}
def mat(n, col='#ffffff', r=.6, m=0, tex=None, tile=1.0, em=None, es=1.0, al=1.0):
    k = bpy.data.materials.new(n); k.use_nodes = True
    b = next(x for x in k.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if tex is not None:
        t = k.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img(n, tex)
        k.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
        if em: k.node_tree.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = es
    elif em: b.inputs['Emission Color'].default_value = lin(em); b.inputs['Emission Strength'].default_value = es
    if al < 1: b.inputs['Alpha'].default_value = al
    MAT[n] = (k, tile)
mat('wall', '#f0ebe1', .9); mat('ceiling', '#f8f6f1', .95); mat('oldwall', '#cdbfae', .95)
mat('floor', tex=planks('#c3a27c'), r=.5, tile=1.2); mat('oak', tex=wood('#c6a47c'), r=.5, tile=.9)
mat('walnut', tex=wood('#76523a', .06), r=.45, tile=.9); mat('green', '#46645a', .7); mat('white', '#f4f2ed', .35)
mat('cream', tex=cloth('#e6dccb'), r=.95, tile=.12); mat('sofa', tex=cloth('#5d7b70'), r=.95, tile=.12)
mat('linen', tex=cloth('#f1ece2', .03), r=.95, tile=.15); mat('terra', tex=cloth('#bf7256'), r=.95, tile=.12)
mat('mustard', tex=cloth('#d1a14a'), r=.95, tile=.12); mat('black', '#1c1d1f', .45); mat('mesh', '#2b2e31', .85)
mat('metal', '#b9bcc0', .28, 1); mat('brass', '#b8935a', .3, 1); mat('mirror', '#f2f5f5', .03, 1)
mat('glass', '#d6e8e6', .05, al=.22); mat('frost', '#e2ece8', .4, al=.55); mat('tilef', tex=marble('#a9aaa5'), r=.35, tile=.6)
mat('tilew', tex=marble('#ece7dd'), r=.25, tile=.6); mat('tileg', tex=marble('#6f8d82'), r=.25, tile=.3)
mat('ceramic', '#fbfbf9', .12); mat('stone', tex=marble('#ddd6ca', False), r=.25, tile=1); mat('rug', tex=rug(), r=1, tile=1.1)
mat('leaf', '#4c7a4a', .6); mat('soil', '#3b2c22', 1); mat('paper', '#efe9dc', .9); mat('alu', '#c9ccd1', .35, .8)
mat('glow', '#fff1dc', .5, em='#ffdfb0', es=5); mat('led', '#fff1dc', .5, em='#ffcf94', es=3)
mat('code1', tex=code(1376, 576, 3), r=.35, em=1, es=1.1); mat('code2', tex=code(384, 640, 1, False), r=.35, em=1, es=1.1)
mat('code3', tex=code(640, 400, 1), r=.35, em=1, es=1.1); mat('tvpic', tex=scene_pic(), r=.35, em=1, es=.8)
mat('art1', tex=art(0), r=.8); mat('art2', tex=art(1), r=.8); mat('keys', '#e9e6df', .6)
for i, c in enumerate(('#bf7256', '#46645a', '#d1a14a', '#e9e2d3', '#34495a')): mat(f'bk{i}', c, .8)

# ---------- photo materials (Poly Haven, CC0) ----------
ROOT = globals().get('ROOT') or bpy.path.abspath('//')
def readimg(p, n=1024):
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'
    if tuple(im.size) != (n, n): im.scale(n, n)
    a = np.empty(n*n*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(n, n, 4)[::-1, :, :3].copy()
def drop(n):
    if n in MAT: bpy.data.materials.remove(MAT.pop(n)[0])
    if n in bpy.data.images: bpy.data.images.remove(bpy.data.images[n])
def pbr(n, src, tile, r, tint=None, con=1.0, nor=1.0, size=1024, m=0):
    """photo texture; tint recolours it while keeping its own pattern"""
    d = readimg(f'{ROOT}assets/tex/{src}/diff.jpg', size)
    if tint: l = d.mean(2, keepdims=True); d = hexc(tint)*(l/l.mean())**con
    finish(n, d, tile, r, readimg(f'{ROOT}assets/tex/{src}/nor.jpg', 512) if nor else None, nor)
def finish(n, d, tile, r, nm=None, nor=1.0):
    drop(n); mat(n, tex=d, r=r, tile=tile); k = MAT[n][0]; nt = k.node_tree
    if nm is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(n+'_n', nm); t.image.colorspace_settings.name = 'Non-Color'
        q = nt.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nor; nt.links.new(t.outputs[0], q.inputs['Color'])
        nt.links.new(q.outputs[0], next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Normal'])
def noise(h, w, beta, seed):
    q = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(h)[:, None]*h, np.fft.fftfreq(w)[None]*w); f[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(q.normal(size=(h, w)))/f**beta).real; return (a-a.mean())/a.std()
def slab(h, w, seed, base, vein, amt=1.0):
    """one polished marble slab: cloudy base, soft grey veins and a few thin sharp ones"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); wx, wy = noise(h, w, 1.9, seed)*60, noise(h, w, 1.9, seed+1)*60
    n1 = noise(2*h, 2*w, 1.75, seed+2); yy = np.clip((y*.9+x*.5+wy) % (2*h), 0, 2*h-1).astype(int); xx = np.clip((x+wx) % (2*w), 0, 2*w-1).astype(int)
    a = n1[yy, xx]; soft = np.exp(-np.abs(a)*7)*np.clip(noise(h, w, 1.8, seed+3)*.5+.55, 0, 1); thin = np.exp(-np.abs(a-.55)*42)*np.clip(noise(h, w, 1.6, seed+4)*.6+.3, 0, 1)
    cloud = noise(h, w, 1.7, seed+5)*.008; k = np.clip(soft*.42+thin*.5, 0, 1)*amt
    return hexc(base)*(1-k[..., None])+hexc(vein)*k[..., None]+cloud[..., None]
def tiled(N, cols, rows, base, vein, grout, seed, amt=1.0, g=2):
    a = np.zeros((N, N, 3), np.float32); h, w = N//rows, N//cols
    for i in range(cols):
        for j in range(rows):
            t = slab(h, w, seed+17*(i*rows+j), base, vein, amt)
            if (i+j) % 2: t = t[::-1, ::-1]
            t[:g] = t[:, :g] = hexc(grout); o = (h//2 if i % 2 and rows > 1 else 0)*0; a[j*h:(j+1)*h, i*w:(i+1)*w] = t
    return a
finish('floor', tiled(2048, 4, 2, '#ebe8e3', '#7d7b7a', '#b9b5ae', 11, 1.25), 8*F, .1)
finish('tilef', tiled(1024, 2, 2, '#8f8d89', '#6c6a67', '#6a6864', 90, .5), 4*F, .55)
finish('tilew', tiled(1024, 1, 2, '#ece8e1', '#a89f92', '#cbc5bb', 130, .9), 4*F, .14)
finish('stone', slab(1024, 1024, 210, '#f1eee9', '#77736e').astype(np.float32), 1.2, .12)
pbr('tileg', 'long_white_tiles', .95, .16, '#5f8577', 1.0, .8)
finish('tilebw', tiled(2048, 4, 2, '#74787c', '#94989b', '#a9abac', 330, .7, g=3), 8*F, .36); finish('tilebf', tiled(1024, 4, 4, '#9a9c9e', '#86888b', '#6c6e71', 420, .4, g=4), 4*F, .6); mat('graph', '#4a4e52', .35, .2); mat('graphcloth', tex=cloth('#5a5f63'), r=.95, tile=.12)   # parents' bathroom: graphite
pbr('oak', 'oak_veneer_01', 1.1, .45, '#c4a27a', 1.1, .4); pbr('walnut', 'walnut_veneer', 1.1, .42, '#74502f', 1.0, .4)
pbr('sofa', 'rough_linen', .55, .93, '#6f8071', .85, 1.2); pbr('cream', 'rough_linen', .5, .92, '#e4dccd', .7); pbr('linen', 'cotton_jersey', .4, .95, '#f3f0ea', .5, .6)
pbr('terra', 'rough_linen', .4, .92, '#a9705a', .9); pbr('mustard', 'poly_wool_herringbone', .3, .95, '#b8934f', .8); pbr('headb', 'rough_linen', .55, .93, '#52695e', .85, 1.2); pbr('knit', 'poly_wool_herringbone', .5, .97, '#ab755f', .9)
pbr('rug', 'poly_wool_herringbone', .55, 1, '#cfc5b4', .9, 1.5)
finish('wall', np.ones((64, 64, 3))*hexc('#f2efe9'), .9, .9, readimg(f'{ROOT}assets/tex/white_plaster_02/nor.jpg', 512), .35)
def view():
    """sky, far hills and three layers of trees, repeating left to right"""
    h, w = 1024, 2048; Y = np.arange(h)[:, None]/h; X = np.arange(w); a = (hexc('#9cc3e6')*(1-Y[..., None])**1.2+hexc('#eef2ee')*(1-(1-Y[..., None])**1.2))*np.ones((1, w, 1))
    c = np.clip(noise(h, w, 1.5, 7)*.5-.25, 0, 1)[..., None]*np.clip(1-Y*1.6, 0, 1)[..., None]*np.clip(Y*6-.3, 0, 1)[..., None]; a = a*(1-c)+c
    leaf = noise(h, w, .75, 8); big = noise(h, w, 1.25, 9)
    for k, (top, amp, col, n0) in enumerate((('.66', .02, '#a9bdb4', .0), ('.64', .05, '#7f9b6c', .5), ('.70', .07, '#5f7f46', .8), ('.80', .06, '#476534', 1))):
        q = np.random.default_rng(40+k); t = float(top)+amp*sum(np.sin(X/w*2*np.pi*f+q.random()*6.3)*(.75 if f > 9 else .4)/(1+f*.045) for f in (3, 7, 13, 23, 41))*.55
        d = Y-t[None]+n0*(big*.012+leaf*.008); m = np.clip(d*220, 0, 1)[..., None]; g = hexc(col)*(1+n0*(leaf*.17+big*.12)-np.clip(d, 0, .15)*1.6*n0)[..., None]; a = a*(1-m)+g*m
    return np.clip(a, 0, 1)
mat('outside', tex=view(), r=1, em=1, es=1.6)

# ---------- geometry helpers ----------
def mk(name, vs, fs, uv, m, loc=(0, 0, 0), rz=0, bev=0, smooth=False, ry=0):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(MAT[m][0])
    ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = (0, math.radians(ry), math.radians(rz)); cur.objects.link(ob)
    if bev or smooth:
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if smooth: me.set_sharp_from_angle(angle=math.radians(40))
    if bev:
        b = ob.modifiers.new('bevel', 'BEVEL'); b.width = bev*F; b.segments = 3; b.harden_normals = True
    return ob
def boxes(name, L, m, rz=0, bev=0, c=None, ry=0):
    """L: list of (x0,x1,y0,y1,z0,z1); rotates about c (default centre of all)"""
    A = np.array(L, float)*F
    if c is None: c = [(A[:, 2*i].min()+A[:, 2*i+1].max())/2 for i in range(3)]
    else: c = [v*F for v in c]
    t = MAT[m][1]; vs, fs, uv = [], [], []
    for x0, x1, y0, y1, z0, z1 in A:
        b = len(vs); P = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        vs += [(p[0]-c[0], p[1]-c[1], p[2]-c[2]) for p in P]
        vert = (z1-z0) >= max(x1-x0, y1-y0)
        for q, ax in (((3, 2, 1, 0), 2), ((4, 5, 6, 7), 2), ((0, 1, 5, 4), 1), ((1, 2, 6, 5), 0), ((2, 3, 7, 6), 1), ((3, 0, 4, 7), 0)):
            fs.append([b+i for i in q])
            for i in q:
                p = P[i]; u, v = [(p[1], p[2]), (p[0], p[2]), (p[0], p[1])][ax]
                if ax != 2 and not vert: u, v = v, u          # grain follows the long side
                if ax == 2 and (x1-x0) > (y1-y0) and m in ('oak', 'walnut'): u, v = v, u
                uv.append((u/t, v/t))
    return mk(name, vs, fs, uv, m, c, rz, bev, ry=ry)
def box(name, x0, x1, y0, y1, z0, z1, m, bev=0, rz=0, ry=0): return boxes(name, [(x0, x1, y0, y1, z0, z1)], m, rz, bev, ry=ry)
def lathe(name, x, y, prof, m, n=28, sx=1, sy=1):
    vs, fs, uv = [], [], []
    for r, z in prof:
        for i in range(n):
            a = 2*math.pi*i/n; vs.append((r*F*math.cos(a)*sx, r*F*math.sin(a)*sy, z*F))
    for j in range(len(prof)-1):
        for i in range(n):
            k = (i+1) % n; fs.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i)); uv += [(i/n*3, j), ((i+1)/n*3, j), ((i+1)/n*3, j+1), (i/n*3, j+1)]
    return mk(name, vs, fs, uv, m, (x*F, y*F, 0), smooth=True)
def cyl(name, x, y, r, z0, z1, m, n=28): return lathe(name, x, y, [(0, z0), (r, z0), (r, z1), (0, z1)], m, n)
def tube(name, a, b, r, m, n=10):
    a, b = Vector(a)*F, Vector(b)*F; q = (b-a).to_track_quat('Z', 'Y'); vs, fs, uv = [], [], []
    for p in (a, b):
        for i in range(n):
            t = 2*math.pi*i/n; vs.append(tuple(p+q @ Vector((r*F*math.cos(t), r*F*math.sin(t), 0))))
    for i in range(n): fs.append((i, (i+1) % n, n+(i+1) % n, n+i))
    fs += [tuple(range(n))[::-1], tuple(range(n, 2*n))]
    uv = [(0, 0)]*sum(len(f) for f in fs)
    return mk(name, vs, fs, uv, m, smooth=True)
def soft(name, x0, x1, y0, y1, z0, z1, m, e=.4, rz=0, ry=0, nu=28, nv=14):
    """rounded cushion shape"""
    s = lambda t, p: math.copysign(abs(t)**p, t)
    R = ((x1-x0)/2*F, (y1-y0)/2*F, (z1-z0)/2*F); vs, fs, uv = [], [], []; T = MAT[m][1]
    for j in range(nv+1):
        f = -math.pi/2+math.pi*j/nv
        for i in range(nu):
            t = 2*math.pi*i/nu
            vs.append((R[0]*s(math.cos(f), e)*s(math.cos(t), e), R[1]*s(math.cos(f), e)*s(math.sin(t), e), R[2]*s(math.sin(f), e)))
    for j in range(nv):
        for i in range(nu):
            q = (j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i); fs.append(q); uv += [((vs[k][0]+vs[k][2]*.5)/T, (vs[k][1]+vs[k][2]*.5)/T) for k in q]
    ob = mk(name, vs, fs, uv, m, ((x0+x1)/2*F, (y0+y1)/2*F, (z0+z1)/2*F), rz, ry=ry); ob.data.polygons.foreach_set('use_smooth', [True]*len(fs)); return ob
def pic(name, x, y, z, w, h, m, rz):
    """flat picture; faces +x when rz=0"""
    a, b = w/2*F, h/2*F
    return mk(name, [(0, -a, -b), (0, a, -b), (0, a, b), (0, -a, b)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], m, (x*F, y*F, z*F), rz)
def screen(name, x, y, z, w, h, m, rz):
    box(name+' body', x-.05, x+.05, y-w/2-.03, y+w/2+.03, z-h/2-.03, z+h/2+.03, 'black', .015, rz)
    d = .056; pic(name, x+d*math.cos(math.radians(rz)), y+d*math.sin(math.radians(rz)), z, w, h, m, rz)
def frame(name, x, y, z, w, h, m, rz): 
    box(name+' frame', x-.03, x+.03, y-w/2-.06, y+w/2+.06, z-h/2-.06, z+h/2+.06, 'oak', 0, rz)
    d = .04; pic(name, x+d*math.cos(math.radians(rz)), y+d*math.sin(math.radians(rz)), z, w, h, m, rz)
ACACHE = {}
def asset(name, x, y, z, rz=0, s=1, dec=(), only=None, nolm=False):
    """places a Poly Haven model. dec = [(part name, keep ratio)]"""
    if name not in ACACHE:
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ROOT}assets/model/{name}/{name}.gltf'); new = [o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update()
        ACACHE[name] = []
        for o in new:
            if o.type == 'MESH': me = o.data.copy(); me.transform(o.matrix_world); ACACHE[name].append((o.name, me))
        for o in new: bpy.data.objects.remove(o, do_unlink=True)
    for pn, me in ACACHE[name]:
        if only and not any(k in pn for k in only): continue
        o = bpy.data.objects.new(pn, me); o.location = (x*F, y*F, z*F); o.rotation_euler = (0, 0, math.radians(rz)); o.scale = (s, s, s); cur.objects.link(o)
        for k, ra in dec:
            if k in pn: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ra
        if nolm: o['nolm'] = 1
SIM = np.load(f'{ROOT}assets/sim.npz')
def sim(name, key, m, loc, rot=(0, 0, 0), sc=(1, 1, 1), sub=1, sel=None, off=0, thick=0):
    v, f = SIM[key+'_v'].astype(float)*np.array(sc), SIM[key+'_f']
    if sel is not None: f = f[sel(v[f].mean(1))]
    T = MAT[m][1]; c = v[f]; e1, e2 = c[:, 1]-c[:, 0], c[:, 2]-c[:, 0]; nn = np.abs(np.cross(e1, e2)); ax = nn.argmax(1); uv = []
    if key == 'duvet':
        nx, ny = SIM['duvet_s']; uv = np.stack([f//(ny+1)*.105*F/T, f % (ny+1)*.105*F/T], -1).reshape(-1, 2)
    else:
        for q, a in zip(c, ax):
            u = q[:, [1, 2]] if a == 0 else q[:, [0, 2]] if a == 1 else q[:, [0, 1]]; uv += (u*F/T).tolist()
    ob = mk(name, (v*F).tolist(), f.tolist(), uv, m, tuple(x*F for x in loc)); ob.rotation_euler = [math.radians(a) for a in rot]; ob.data.polygons.foreach_set('use_smooth', [True]*len(f))
    if off: d = ob.modifiers.new('o', 'DISPLACE'); d.strength = off*F; d.mid_level = 0
    if thick: d = ob.modifiers.new('t', 'SOLIDIFY'); d.thickness = thick*F; d.offset = 1
    if sub: d = ob.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = sub
    return ob
def skirt(L): boxes('Skirting', [q+(0, .33) for q in L], 'white')
def curtain(name, axis, at, a0, a1, z0, z1, m, k=1.35):
    n = 60; vs, fs, uv = [], [], []
    for z in (z0, z1):
        for i in range(n+1):
            p = a0+(a1-a0)*i/n; d = at+.09*math.sin(i*k)
            vs.append(((d if axis == 'y' else p)*F, (p if axis == 'y' else d)*F, z*F))
    for i in range(n): fs.append((i, i+1, n+2+i, n+1+i)); uv += [(i*.1, 0), (i*.1+.1, 0), (i*.1+.1, 8), (i*.1, 8)]
    ob = mk(name, vs, fs, uv, m); ob.data.polygons.foreach_set('use_smooth', [True]*n); s = ob.modifiers.new('t', 'SOLIDIFY'); s.thickness = .012
def wall(name, axis, t0, t1, a0, a1, m, ops=(), h=H):
    """axis = direction the wall runs. ops: (from,to,sill,head)"""
    L = []; p = a0
    for s, e, lo, hi in sorted(ops):
        L.append((p, s, -.1, h)); p = e
        if lo > 0: L.append((s, e, -.1, lo))
        if hi < h: L.append((s, e, hi, h))
    L.append((p, a1, -.1, h))
    boxes(name, [((a, b, t0, t1) if axis == 'x' else (t0, t1, a, b))+(z0, z1) for a, b, z0, z1 in L if b-a > .001], m)
def window(name, axis, t0, t1, a0, a1, lo, hi):
    f = .13; m = (a0+a1)/2; L = [(a0, a1, lo, lo+f), (a0, a1, hi-f, hi), (a0, a0+f, lo, hi), (a1-f, a1, lo, hi), (m-f/2, m+f/2, lo, hi)]; c = (t0+t1)/2
    g = lambda a, b, z0, z1, d: ((a, b, c-d, c+d) if axis == 'x' else (c-d, c+d, a, b))+(z0, z1)
    boxes(name+' frame', [g(*q, .1) for q in L], 'white'); boxes(name+' glass', [g(a0, a1, lo, hi, .015)], 'glass')
def plant(x, y, z, s, n=14):
    lathe('Plant pot', x, y, [(0, z), (.42*s, z), (.55*s, z+.9*s), (.48*s, z+.9*s), (.46*s, z+.8*s), (0, z+.8*s)], 'paper'); vs, fs, uv = [], [], []
    for i in range(n):
        a = i*2.4; tilt = .35+.5*random.random(); L = s*(1.5+1.6*random.random()); w = .2*s; b = len(vs)
        for j in range(7):
            t = j/6; rr = L*t*math.sin(tilt*(.5+t)); zz = z+.8*s+L*t*math.cos(tilt*(.4+t)); ww = w*math.sin(math.pi*min(1, .08+t*.92))**.8
            for sgn in (-1, 1): vs.append(((rr*math.cos(a)-sgn*ww*math.sin(a))*F, (rr*math.sin(a)+sgn*ww*math.cos(a))*F, zz*F))
        for j in range(6): k = b+2*j; fs.append((k, k+1, k+3, k+2)); uv += [(0, 0)]*4
    ob = mk('Plant leaves', vs, fs, uv, 'leaf', (x*F, y*F, 0)); ob.data.polygons.foreach_set('use_smooth', [True]*len(fs)); s = ob.modifiers.new('t', 'SOLIDIFY'); s.thickness = .004
def books(x0, x1, y0, y1, z, axis, n):
    p = (y0 if axis == 'y' else x0); e = (y1 if axis == 'y' else x1)
    for i in range(n):
        w = .09+.08*random.random(); h = .6+.3*random.random()
        if p+w > e: break
        a = (x0, x1, p, p+w) if axis == 'y' else (p, p+w, y0, y1)
        box('Book', *a, z, z+h, f'bk{random.randrange(5)}'); p += w+.006
def tablelamp(x, y, z):
    lathe('Lamp base', x, y, [(0, z), (.22, z), (.22, z+.05), (.05, z+.1), (.05, z+.7), (0, z+.7)], 'brass'); lathe('Lamp shade', x, y, [(.38, z+.65), (.28, z+1.25), (0, z+1.25)], 'glow')

# ================= SHELL =================
# Whole-house sketch, 2026-12-27: the washroom stands fully outside the 14 ft width, and a void (open shaft) with its own door is on the right wall
WX, WY, BX = 14, 16.8, 2.42   # washroom wall line, washroom front wall, shift of the washroom fittings
YP = 13.5                     # hall face of the new partition, just past the void door
VD = (10.2, 12.8, 0, 7); WD = (17.4, 19.9, 0, 7)
def move(names, dx, dy):
    bpy.context.view_layer.update()
    for n in names:
        for o in bpy.data.collections[n].objects: o.matrix_world = Matrix.Translation((dx*F, dy*F, 0)) @ o.matrix_world
def turn(col, obs, c1, c2):
    """quarter turn left: something drawn against the right wall ends up on the back wall"""
    bpy.context.view_layer.update()
    for o in obs: o.matrix_world = Matrix.Translation((c1*F, c2*F, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z') @ o.matrix_world
group('SHELL')
boxes('Room floor', [(-.5, 14.5, -.5, YP+.1, -.3, 0)], 'floor')
boxes('Washroom floor', [(14.5, 20.2, WY+.33, 25.5, -.3, -.04)], 'tilef')
group('SHELL_BED'); boxes('Bedroom floor', [(-.5, 14.5, YP+.1, 25.5, -.3, 0)], 'floor')
group('W_S'); skirt([(0, 10.35, 0, .05), (13.65, 14, 0, .05)]); wall('Front wall', 'x', -.5, 0, -.5, 14.5, 'wall', [(10.35, 13.65, 0, 7)])
boxes('Main door frame', [(10.35, 10.47, -.5, .06, 0, 7), (13.53, 13.65, -.5, .06, 0, 7), (10.35, 13.65, -.5, .06, 6.9, 7.02)], 'walnut')
def dframe(n, a, b): boxes(n, [(13.95, 14.55, a, a+.1, 0, 7), (13.95, 14.55, b-.1, b, 0, 7), (13.95, 14.55, a, b, 6.9, 7.03)], 'walnut')
group('W_E'); skirt([(13.95, 14, 0, VD[0]), (13.95, 14, VD[1], WY)]); wall('Right wall', 'y', 14, 14.5, 0, WY, 'wall', [VD]); dframe('Void door frame', *VD[:2])
group('W_W'); skirt([(0, .05, 0, 25)]); boxes('Window sills', [(-.05, .25, 1, 4.6, 2.92, 3), (-.05, .25, 17.5, 22.5, 2.92, 3)], 'stone'); wall('Left wall', 'y', -.5, 0, 0, 25, 'wall', [(1.1, 4.5, 3, 7), (17.6, 22.4, 3, 7)]); window('Hall window', 'y', -.5, 0, 1.1, 4.5, 3, 7); window('Bedroom window', 'y', -.5, 0, 17.6, 22.4, 3, 7)
group('W_N'); skirt([(0, WX, 24.95, 25)]); VX = (12.6+BX, 14.2+BX); wall('Back wall', 'x', 25, 25.5, -.5, 20.2, 'wall', [(*VX, 6.8, 8.2)])
window('Washroom ventilator', 'x', 25, 25.5, *VX, 6.8, 8.2)
boxes('Shower tiles', [(14.5, VX[0], 24.96, 25, 0, H), (VX[1], 19.72, 24.96, 25, 0, H), (*VX, 24.96, 25, 0, 6.8), (*VX, 24.96, 25, 8.2, H)], 'tileg')
group('W_X'); wall('Washroom right wall', 'y', 19.72, 20.2, WY, 25, 'wall'); boxes('Washroom tiles R', [(19.68, 19.72, WY+.33, 25, 0, H)], 'tilew')
group('W_Z'); wall('Washroom front wall', 'x', WY, WY+.33, 14.5, 19.72, 'wall'); boxes('Washroom tiles F', [(14.5, 19.68, WY+.33, WY+.37, 0, H)], 'tilew')
group('W_I'); skirt([(13.95, 14, WY, WD[0]), (13.95, 14, WD[1], 25)]); wall('Washroom left wall', 'y', 14, 14.5, WY, 25, 'wall', [WD]); wall('Washroom tiles L', 'y', 14.5, 14.54, WY+.37, 24.96, 'tilew', [WD]); dframe('Washroom door frame', *WD[:2])

# ================= A: storeroom removed =================
group('A'); OP = [(10.3, 13.3, 0, 7.2)]
wall('Partition', 'x', YP, YP+.33, 0, 14, 'wall', OP); skirt([(0, 10.3, YP+.33, YP+.38), (13.3, 14, YP+.33, YP+.38), (7.15, 10.3, YP-.05, YP)])
group('WARD')
boxes('Wardrobe body', [(8, 14, 23.1, 25, .25, 9.4), (8, 14, 23.25, 24.9, 0, .25)], 'oak')
for i in range(3):
    a = 8+2*i; box('Wardrobe shutter', a+.02, a+1.98, 23.02-(i % 2)*.05, 23.1, .3, 7.1, 'mirror' if i == 1 else 'cream', .01); box('Wardrobe loft', a+.02, a+1.98, 23, 23.1, 7.15, 9.35, 'oak', .01)
    box('Wardrobe handle', a+(.12 if i == 2 else 1.82), a+(.18 if i == 2 else 1.88), 22.91, 23.02, 2.8, 4.4, 'brass')
# ================= HALL, front part =================
group('DOOR_MAIN')
box('Main door leaf', 13.55, 13.7, .06, 3.2, .03, 6.88, 'walnut', .01); tube('Door handle', (13.5, 2.9, 3.4), (13.5, 2.9, 4), .04, 'brass'); tube('Door handle in', (13.75, 2.9, 3.4), (13.75, 2.9, 4), .04, 'brass')
group('HALLS')
box('Rug', 2.4, 8.4, 2.0, 7.3, 0, .07, 'rug', .03)
# sofa bed: two sections sit inside the base; the viewer slides them out and lifts them level with the seat
X0, X1, AR = 2.3, 8.3, .35
box('Sofa base', X0+.05, X1-.05, .3, 3.05, .3, .97, 'sofa', .06); box('Sofa back frame', X0+.05, X1-.05, .2, .75, .3, 2.4, 'sofa', .14)
for a in (X0, X1-AR): box('Sofa arm', a, a+AR, .2, 3.1, .3, 2.0, 'sofa', .13)
for k, a in enumerate((3.975, 6.625)): box('Sofa seat pad', a-1.32, a+1.32, .7, 3.06, .95, 1.5, 'sofa', .12); sim('Sofa back cushion', 'back', 'sofa', (a, 1.02, 2.1), (76, 0, 180), (1.1-.02*k, 1, .85))
box('Sofa pull handle', 4.6, 6.0, 3.05, 3.09, .55, .68, 'walnut', .015)
sim('Cushion', 'square', 'terra', (3.3, 1.55, 2.0), (68, 0, 194)); sim('Cushion', 'square', 'cream', (7.35, 1.5, 2.0), (68, 0, 168))
boxes('Sofa legs', [(a, a+.13, b, b+.13, 0, .33) for a in (2.55, 7.92) for b in (.5, 2.75)], 'walnut', bev=.02)
for g in 'AB':
    group('DOOR_BED'+g); box('Bed section', 2.72, 7.88, .95, 2.95, .53, .9, 'sofa', .1); box('Bed section frame', 2.78, 7.82, 1.0, 2.9, .45, .55, 'walnut', .01); boxes('Bed section legs', [(a, a+.12, b, b+.12, -.6, .46) for a in (2.95, 7.53) for b in (1.1, 2.65)], 'walnut')
group('DOOR_BEDC')
for x in (4.0, 6.6): sim('Bed pillow', 'pillow', 'linen', (x, 1.75, 1.72), (12, 0, 180), (1.05, 1, .8))
box('Bed throw', 2.66, 7.94, 5.3, 6.9, 1.49, 1.56, 'knit', .03); box('Bed throw fold', 2.66, 7.94, 5.25, 5.75, 1.55, 1.62, 'cream', .03)
group('DOOR_TABLE')
asset('coffee_table_round_01', 5.6, 5.3, .07, 0, .6); TT = .07+1.19*.6/.74; asset('ceramic_vase_01', 5.95, 5.6, TT, 0, .55); box('Magazine', 4.85, 5.5, 4.85, 5.35, TT+.005, TT+.04, 'bk1', 0, 15); box('Magazine', 4.9, 5.45, 4.9, 5.35, TT+.04, TT+.07, 'paper', 0, 28)
cur = bpy.data.collections['HALLS']
asset('potted_plant_01', 1.2, 1.2, 0, 40, 1.0, [('leaves', .22), ('pebbles', .04), ('pot', .5), ('stem', .4)], nolm=True)
asset('wicker_basket_01', 9.05, 3.0, 0, 90, 1.25, [('wicker', .5)]); sim('Basket throw', 'square', 'cream', (9.05, 3.0, .42), (8, 0, 20), (.62, .5, .8))
cyl('Floor lamp foot', 9.1, .85, .42, 0, .07, 'black'); tube('Floor lamp pole', (9.1, .85, 0), (9.1, .85, 5), .04, 'black'); lathe('Floor lamp shade', 9.1, .85, [(.62, 4.7), (.45, 5.6), (0, 5.6)], 'glow')
box('Shoe cabinet', 13.0, 14, 3.8, 7.3, .4, 2.9, 'oak', .02); boxes('Shoe cabinet fronts', [(12.96, 13, 3.85+i*1.15, 4.95+i*1.15, .45+j*1.22, 1.62+j*1.22) for i in range(3) for j in range(2)], 'cream')
box('Shoe cabinet top', 12.95, 14, 3.75, 7.35, 2.9, 2.98, 'stone'); boxes('Shoe cabinet legs', [(13.1, 13.2, 3.9, 4, 0, .4), (13.1, 13.2, 7.1, 7.2, 0, .4), (13.8, 13.9, 3.9, 4, 0, .4), (13.8, 13.9, 7.1, 7.2, 0, .4)], 'black')
lathe('Key bowl', 13.5, 4.4, [(0, 2.98), (.14, 2.98), (.3, 3.12), (.28, 3.13), (.13, 3.01), (0, 3.01)], 'brass'); asset('potted_plant_04', 13.5, 6.75, 2.98, 0, 1.1); asset('ceramic_vase_03', 13.55, 5.0, 2.98, 20, .8)
group('HALLS_onE')
def rmirror(name, x, y, z, r, rz, fr='oak'):
    for nm, R, d, m in (('frame', r+.07, 0, fr), ('glass', r, .03, 'mirror')):
        o = lathe(name+' '+nm, 0, 0, [(0, 0), (R, 0), (R, .05), (0, .05)], m, 40); o.location = ((x+d*math.cos(math.radians(rz)))*F, (y+d*math.sin(math.radians(rz)))*F, z*F); o.rotation_euler = (0, math.pi/2, math.radians(rz))
rmirror('Entry mirror', 13.98, 5.5, 5.1, 1.05, 180)
boxes('Coat rail', [(13.92, 14, 7.6, 9.8, 5.6, 5.85)], 'walnut'); [tube('Coat hook', (13.92, 7.85+i*.42, 5.7), (13.75, 7.85+i*.42, 5.75), .03, 'brass') for i in range(5)]
soft('Laptop backpack', 13.35, 13.92, 8.1, 9.1, 3.9, 5.6, 'bk4', .5)
group('HALLS_onS')   # the two stock market prints are hung further down, once their pictures are loaded
group('HALLS_onW'); curtain('Hall curtain', 'y', .2, .5, 1.25, 2.62, 7.7, 'linen'); curtain('Hall curtain', 'y', .2, 4.35, 5.1, 2.62, 7.7, 'linen'); tube('Curtain rod', (.2, .35, 7.75), (.2, 5.3, 7.75), .05, 'brass')

# ================= HALL, partition side: DEV WORKSTATION + TV (moves with the partition) =================
group('HALLN')
DZ = 2.42
# fitted L-shaped workstation. The main run is written as if on the left wall (x = depth, y = along), then turned onto the partition below
TURN = set(cur.objects)
mat('lam', '#ece7dc', .36); mat('char', '#2b2c32', .5)
for n, c in (('rgb1', '#8a3cff'), ('rgb2', '#1fa8ff'), ('rgb3', '#ff3d9a')): mat(n, '#08080c', .4, em=c, es=2.2)   # colour-changing strips: the viewer animates them and adds their glow
def deskmat():
    n = noise(512, 512, 1.9, 21); n = (n-n.min())/(n.max()-n.min()); x = np.linspace(0, 1, 512)[None, :, None]; a = hexc('#1a1a22')*(1-x)+hexc('#22203a')*x
    k = np.clip(1-np.abs((n*11) % 1-.5)*14, 0, 1)[..., None]; return a*(1-k*.6)+hexc('#6f63b8')*k*.6
mat('dmat', tex=deskmat(), r=.9, tile=3)
def pull(x, y, z, l, ax='z'):   # slim brass handle on a front that faces +x
    box('Handle', x, x+.05, *((y-.02, y+.02, z-l/2, z+l/2) if ax == 'z' else (y-l/2, y+l/2, z-.02, z+.02)), 'brass', .008)
def pngtex(f):
    i = bpy.data.images.load(f'{ROOT}assets/gen/{f}.png'); w_, h_ = i.size; q = np.empty(w_*h_*4, np.float32); i.pixels.foreach_get(q); bpy.data.images.remove(i); return q.reshape(h_, w_, 4)[::-1, :, :3].copy()
for n, e in (('film', .9), ('ticker', 1.3), ('clock', 1.2), ('poster', None), ('stock1', None), ('stock2', None)): mat(n, tex=pngtex(n), r=.4, em=1 if e else None, es=e or 1)
mat('leaf', '#3a7a35', .45); mat('leafd', '#2f6b33', .5); mat('moon', tex=np.clip(hexc('#ffe3b0')*(.86+.1*noise(256, 512, 1.6, 31))[..., None], 0, 1), r=.8, em=1, es=.9); mat('rugg', tex=cloth('#6f6d73', .16), r=1, tile=.3)
mat('amber', '#ffb45a', .5, em='#ff9a33', es=5); mat('terra2', '#d22a2a', .25)
def dbooks(x0, x1, y0, y1, z, n):
    p = y0
    for i in range(n):
        w_ = .1+.07*random.random()
        if p+w_ > y1: break
        box('Dark book', x0, x1, p, p+w_, z, z+.6+.22*random.random(), ('black', 'char', 'bk0', 'white', 'char', 'black')[(i*5+n) % 6]); p += w_+.006
def nl(o): o['nolm'] = 1; return o
def ball(n, x, y, z, r, m): return soft(n, x-r, x+r, y-r, y+r, z-r, z+r, m, 1.0)
def trail(x, y, z, k, drop, seed, front):   # pot with a trailing plant: vines rise, bend over the front edge and hang down. Front is +x
    q = np.random.default_rng(seed); lathe('Plant pot', x, y, [(0, z), (.17, z), (.22, z+.34), (.19, z+.34), (.17, z+.28), (0, z+.28)], 'black', 24); V, Q, U = [], [], []
    def leaf(p, a, tilt, s):
        c, sn = math.cos(a), math.sin(a); b = len(V)
        for u, v, h in ((0, 0, 0), (-.42, .3, .1), (-.34, .68, .08), (0, 1.05, 0), (.34, .68, .08), (.42, .3, .1)):
            fw = v*math.cos(tilt)+h*math.sin(tilt); V.append(((p[0]+s*(fw*c-u*sn))*F, (p[1]+s*(fw*sn+u*c))*F, (p[2]+s*(-v*math.sin(tilt)+h*math.cos(tilt)))*F))
        Q.extend([(b, b+1, b+2, b+3), (b, b+3, b+4, b+5)]); U.extend([(0, 0)]*8)
    for i in range(k):
        a = q.uniform(-1.3, 1.3); L = drop*q.uniform(.35, 1); P = [(x, y, z+.28), (x+.12*math.cos(a), y+.16*math.sin(a), z+.52+.12*q.random()), (front+.03+.07*q.random(), y+(.32+.25*q.random())*math.sin(a), z+.3)]
        n_ = max(2, int(L/.17)); yy = P[-1][1]
        for j in range(1, n_+1): yy += q.uniform(-.045, .045); P.append((P[2][0]+q.uniform(-.02, .04), yy, z+.3-L*j/n_))
        for a0, b0 in zip(P, P[1:]): nl(tube('Vine', a0, b0, .012, 'leafd', 5))
        for j, p in enumerate(P[1:]): leaf(p, q.uniform(-1.2, 1.2), q.uniform(.5, 1.25), q.uniform(.15, .24))
    for i in range(26): a = q.uniform(0, 6.28); r_ = q.uniform(.03, .2); leaf((x+r_*math.cos(a), y+r_*math.sin(a), z+.36+q.uniform(0, .26)), a, q.uniform(-.5, .7), q.uniform(.17, .27))
    nl(mk('Plant leaves', V, Q, U, 'leaf'))
def neon(n, P, m, r=.018, close=True):
    P = P+[P[0]] if close else P
    for a0, b0 in zip(P, P[1:]): tube(n, a0, b0, r, m, 8);
mat('code4', tex=code(1376, 774, 3), r=.35, em=1, es=1.0); T = DZ+.1; DW = 8.7   # main side: x = depth from the wall, y = along it. The bedroom door slides behind the panel, so everything starts .22 ft off the wall
box('Desk top', .22, 2.75, 0, DW, DZ-.04, T, 'oak', .012)
box('Wall panel', .22, .28, 0, DW+.02, DZ-.3, 8.96, 'char'); boxes('Wall ribs', [(.28, .37, .02+i*.2, .02+i*.2+.13, T, 6.86) for i in range(43)], 'char', bev=.02)
box('Upper cabinet', .28, 1.2, 0, DW, 6.88, 8.96, 'char'); boxes('Upper shutters', [(1.2, 1.26, i*DW/6+.008, (i+1)*DW/6-.008, 6.9, 8.94) for i in range(6)], 'oak', bev=.008); box('Cabinet light', .5, .58, .1, DW-.1, 6.85, 6.88, 'rgb1')
box('Floating shelf', .37, 1.02, .3, DW-.3, 5.8, 5.88, 'oak', .008); box('Shelf light', .4, .46, .35, DW-.35, 5.77, 5.8, 'rgb3')
boxes('Light lines', [(.37, .4, a, a+.05, T+.08, 5.7) for a in (2.8, 7.85)], 'rgb2'); box('Desk back light', .38, .42, .1, DW-.1, T+.01, T+.06, 'rgb1')
screen('65in screen', .52, 5.3, 4.17, 4.72, 2.66, 'film', 0); box('Screen back light', .4, .46, 3.2, 7.4, 3.1, 5.25, 'rgb1'); box('Soundbar', .62, .95, 3.9, 6.7, T, T+.2, 'black', .04)
boxes('Hanging drawers', [(.4, 2.45, 7.3, 8.66, 1.3, DZ-.04)], 'oak', bev=.01); boxes('Hanging drawer fronts', [(2.45, 2.51, 7.32, 8.64, z, z+.52) for z in (1.31, 1.85)], 'char', bev=.008); [pull(2.51, 7.98, z, .5, 'y') for z in (1.7, 2.24)]
box('Cable tray', .4, .8, 2.4, 7.2, 1.95, 2.15, 'black')
def keys(x, y, a, b):   # keyboard, mouse and mat, centred at (x, y)
    box('Desk mat', x-.5, x+.42, y-1.45, y+1.35, T, T+.015, 'dmat')
    box('Keyboard glow', x-.25, x+.25, y-.95, y+.35, T+.016, T+.032, a, .005); box('Mouse glow', x-.18, x+.21, y+.56, y+.79, T+.016, T+.028, b, .005); box('Mechanical keyboard', x-.225, x+.225, y-.925, y+.325, T+.015, T+.08, 'black', .02)
    boxes('Keycaps', [(x-.195+r*.078, x-.13+r*.078, y-.895+k*.08, y-.83+k*.08, T+.08, T+.115) for r in range(5) for k in range(15) if not (r == 4 and 4 <= k <= 9)]+[(x+.117, x+.182, y-.575, y-.11, T+.08, T+.115)], 'keys'); soft('Mouse', x-.16, x+.19, y+.575, y+.775, T+.01, T+.13, 'black', .7)
def laptop(lx, ly, rz):
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); at = lambda u, v: (lx+u*c-v*s, ly+u*s+v*c)
    def b(n, u, v, du, dv, z0, z1, m, bev=0): x, y = at(u, v); box(n, x-du, x+du, y-dv, y+dv, z0, z1, m, bev, rz)
    b('Laptop stand', 0, 0, .34, .36, T, T+.03, 'alu', .01); b('Laptop stand', -.27, 0, .025, .16, T+.02, T+.36, 'alu', .01); b('Laptop stand', 0, 0, .34, .4, T+.35, T+.38, 'alu', .01)
    b('Laptop base', 0, 0, .38, .58, T+.38, T+.43, 'alu', .015); b('Laptop keyboard', -.08, 0, .17, .5, T+.431, T+.437, 'black'); b('Laptop trackpad', .23, 0, .1, .17, T+.431, T+.436, 'metal')
    screen('Laptop display', *at(-.42, 0), T+.82, 1.12, .72, 'code3', rz)
keys(2.2, 5.5, 'rgb2', 'rgb3'); laptop(1.55, 7.95, -22)
lathe('Coffee mug', 2.3, 3.75, [(0, T+.005), (.13, T+.005), (.14, T+.33), (.12, T+.33), (.11, T+.06), (0, T+.06)], 'terra'); box('Thunderbolt dock', .8, 1.05, 7.15, 7.6, T, T+.12, 'alu', .02)
# lit cabinet beside the bedroom door: storage, glass bay with the PC, shelves
C0, C1 = DW+.03, 10.27
boxes('PC cabinet', [(.22, 1.6, C0, C0+.06, 0, 8.96), (.22, 1.6, C1-.06, C1, 0, 8.96), (.22, .28, C0, C1, 0, 8.96)]+[(.28, 1.56, C0+.06, C1-.06, z, z+.07) for z in (.25, 2.48, 5.0, 5.95, 6.88, 8.89)], 'oak', bev=.006); box('PC cabinet plinth', .3, 1.5, C0+.06, C1-.06, 0, .25, 'black')
boxes('PC cabinet doors', [(1.56, 1.62, a0+.01, a1-.01, z0, z1) for a0, a1 in ((C0, (C0+C1)/2), ((C0+C1)/2, C1)) for z0, z1 in ((.27, 2.48), (6.92, 8.94))], 'char', bev=.008); [pull(1.62, (C0+C1)/2+d, z, .6) for d in (-.1, .1) for z in (1.9, 7.4)]
boxes('PC bay light', [(1.4, 1.45, C0+.07, C0+.11, 2.6, 4.95), (1.4, 1.45, C1-.11, C1-.07, 2.6, 4.95)], 'rgb2'); boxes('Shelf lights', [(.5, .56, C0+.1, C1-.1, z, z+.03) for z in (5.91, 6.85)], 'rgb3')
p0, p1, z0, z1 = C0+.2, C1-.2, 2.6, 4.7
boxes('PC case', [(.4, 1.36, p0, p0+.05, z0, z1), (.4, 1.36, p1-.05, p1, z0, z1), (.4, 1.36, p0, p1, z0, z0+.08), (.4, 1.36, p0, p1, z1-.06, z1), (.4, .46, p0, p1, z0, z1)], 'black', bev=.006); box('PC mainboard', .46, .5, p0+.12, p1-.35, 3.0, 4.5, 'char'); box('PC graphics card', .5, 1.05, p0+.1, p1-.38, 3.2, 3.38, 'mesh', .01); box('PC card light', 1.05, 1.062, p0+.12, p1-.4, 3.27, 3.31, 'rgb3')
boxes('PC memory light', [(.5, .7, p0+.56+i*.05, p0+.58+i*.05, 3.75, 4.2) for i in range(4)], 'rgb1')
for y, z, R0, m in ((p1-.2, 3.0, .15, 'rgb2'), (p1-.2, 3.6, .15, 'rgb1'), (p1-.2, 4.2, .15, 'rgb3'), (p0+.33, 3.95, .17, 'rgb2')):
    o = lathe('PC fan ring', 0, 0, [(R0-.03, 0), (R0, 0), (R0, .03), (R0-.03, .03), (R0-.03, 0)], m, 32); o.location = (1.1*F, y*F, z*F); o.rotation_euler = (0, math.pi/2, 0)
    o = lathe('PC fan', 0, 0, [(0, 0), (R0-.04, 0), (R0-.04, .015), (0, .015)], 'mesh', 24); o.location = (1.09*F, y*F, z*F); o.rotation_euler = (0, math.pi/2, 0)
dbooks(.5, 1.1, C1-.62, C1-.12, 6.02, 4)
# ---- main wall: shelf collection, ticker, desk toys (x = depth, y = along) ----
S0 = 5.88
trail(.68, 1.55, S0, 9, 1.15, 4, 1.02)
ball('Moon lamp', .7, 2.95, S0+.36, .32, 'moon'); cyl('Moon lamp foot', .7, 2.95, .16, S0, S0+.07, 'oak')
def astronaut(x, y, z):
    for d in (-.09, .09): soft('Astronaut leg', x-.08, x+.08, y+d-.075, y+d+.075, z, z+.34, 'white', .7); soft('Astronaut boot', x-.09, x+.13, y+d-.08, y+d+.08, z, z+.1, 'alu', .6)
    soft('Astronaut body', x-.13, x+.13, y-.18, y+.18, z+.26, z+.62, 'white', .6); soft('Astronaut pack', x-.24, x-.1, y-.15, y+.15, z+.3, z+.64, 'alu', .4); box('Astronaut panel', x+.115, x+.14, y-.07, y+.07, z+.42, z+.52, 'char'); box('Astronaut light', x+.14, x+.146, y-.05, y-.01, z+.45, z+.48, 'rgb2')
    for d in (-1, 1): tube('Astronaut arm', (x, y+d*.17, z+.54), (x+.05, y+d*.27, z+.32), .055, 'white', 12); ball('Astronaut glove', x+.05, y+d*.275, z+.29, .062, 'alu')
    ball('Astronaut helmet', x, y, z+.76, .17, 'white'); soft('Astronaut visor', x+.05, x+.185, y-.125, y+.125, z+.67, z+.86, 'black', .85)
astronaut(.7, 3.75, S0)
def car(x, y, z):   # little sports car, side on
    soft('Model car body', x-.21, x+.21, y-.56, y+.56, z+.06, z+.27, 'terra2', .5); soft('Model car cabin', x-.16, x+.16, y-.36, y+.24, z+.18, z+.42, 'black', .7); box('Model car lights', x+.0, x+.17, y+.525, y+.545, z+.13, z+.16, 'led')
    for a in (-.34, .34):
        for d in (-.2, .13): o = lathe('Model car wheel', 0, 0, [(0, 0), (.1, 0), (.1, .07), (0, .07)], 'black', 24); o.location = ((x+d)*F, (y+a)*F, (z+.1)*F); o.rotation_euler = (0, math.pi/2, 0); o = lathe('Model car rim', 0, 0, [(0, 0), (.06, 0), (.06, .075), (0, .075)], 'alu', 16); o.location = ((x+d)*F, (y+a)*F, (z+.1)*F); o.rotation_euler = (0, math.pi/2, 0)
car(.7, 4.95, S0)
def bull(x, y, z):   # brass bull, head down and charging along the shelf
    box('Bull base', x-.22, x+.22, y-.5, y+.5, z, z+.05, 'black', .01); z += .05
    soft('Bull body', x-.15, x+.15, y-.4, y+.18, z+.2, z+.52, 'brass', .85); soft('Bull shoulders', x-.18, x+.18, y-.06, y+.32, z+.2, z+.66, 'brass', .9); soft('Bull neck', x-.12, x+.12, y+.16, y+.42, z+.22, z+.5, 'brass', .9); soft('Bull head', x-.085, x+.085, y+.3, y+.5, z+.1, z+.36, 'brass', .8)
    for a, b0, r0 in ((-.3, -.42, .06), (-.24, -.2, .06), (.14, .3, .055), (.1, .08, .055)):
        d = .09 if r0 == .06 and a == -.3 or b0 == .3 else -.09; tube('Bull thigh', (x+d, y+a, z+.36), (x+d, y+(a+b0)/2, z+.17), r0+.02, 'brass', 12); tube('Bull leg', (x+d, y+(a+b0)/2, z+.19), (x+d, y+b0, z), .035, 'brass', 10)
    for d in (-1, 1): tube('Bull horn', (x+d*.06, y+.4, z+.32), (x+d*.2, y+.42, z+.36), .028, 'brass', 10); tube('Bull horn', (x+d*.2, y+.42, z+.36), (x+d*.2, y+.54, z+.46), .018, 'brass', 10)
    tube('Bull tail', (x, y-.39, z+.46), (x+.02, y-.47, z+.62), .018, 'brass', 8); tube('Bull tail', (x+.02, y-.47, z+.62), (x+.04, y-.36, z+.7), .022, 'brass', 8)
bull(.7, 6.25, S0); 
def bear(x, y, z):   # silver bear rearing up, facing the bull
    box('Bear base', x-.22, x+.22, y-.34, y+.34, z, z+.05, 'black', .01); z += .05
    soft('Bear body', x-.17, x+.17, y-.12, y+.2, z+.12, z+.58, 'alu', .9); soft('Bear chest', x-.15, x+.15, y-.17, y+.14, z+.36, z+.66, 'alu', .9); soft('Bear head', x-.1, x+.1, y-.24, y+.02, z+.58, z+.78, 'alu', .9); soft('Bear nose', x-.045, x+.045, y-.34, y-.18, z+.61, z+.7, 'alu', .8)
    for d in (-1, 1):
        ball('Bear ear', x+d*.08, y-.06, z+.77, .035, 'alu'); tube('Bear leg', (x+d*.1, y+.06, z+.26), (x+d*.11, y+.0, z+.04), .07, 'alu', 12); soft('Bear foot', x+d*.11-.06, x+d*.11+.06, y-.12, y+.06, z, z+.08, 'alu', .8)
        tube('Bear arm', (x+d*.14, y-.06, z+.54), (x+d*.15, y-.24, z+.44), .05, 'alu', 12); ball('Bear paw', x+d*.15, y-.27, z+.44, .055, 'alu')
bear(.7, 7.12, S0)
dbooks(.42, .95, .42, 1.15, S0, 6); dbooks(.42, .95, 7.7, 8.35, S0, 5)
box('Ticker case', .4, .58, 2.92, 7.68, 5.55, 5.765, 'black', .01); pic('Ticker screen', .586, 5.3, 5.657, 4.7, .18, 'ticker', 0)
def speaker(x, y):
    box('Speaker', x-.2, x+.2, y-.21, y+.21, T, T+.82, 'black', .04)
    for z, R0, m in ((T+.26, .14, 'rgb2'), (T+.6, .09, 'rgb1')):
        o = lathe('Speaker ring', 0, 0, [(R0-.02, 0), (R0, 0), (R0, .012), (R0-.02, .012), (R0-.02, 0)], m, 32); o.location = ((x+.2)*F, y*F, z*F); o.rotation_euler = (0, math.pi/2, 0); o = lathe('Speaker cone', 0, 0, [(0, .004), (R0-.03, .008), (0, .008)], 'mesh', 24); o.location = ((x+.2)*F, y*F, z*F); o.rotation_euler = (0, math.pi/2, 0)
speaker(.85, 2.45); speaker(.7, 8.38)
box('Desk clock', 1.12, 1.3, 4.93, 5.67, T, T+.33, 'black', .06); pic('Desk clock face', 1.306, 5.3, T+.165, .6, .25, 'clock', 0)
def pad(x, y, z):
    soft('Gamepad body', x-.12, x+.13, y-.2, y+.2, z, z+.13, 'white', .6)
    for d in (-1, 1): soft('Gamepad grip', x-.02, x+.26, y+d*.21-.075, y+d*.21+.075, z, z+.12, 'white', .75); cyl('Gamepad stick', x+.07, y+d*.08, .035, z+.1, z+.165, 'black', 14); cyl('Gamepad buttons', x-.01, y+d*.16, .04, z+.1, z+.135, 'char', 14)
    box('Gamepad light', x-.1, x-.02, y-.07, y+.07, z+.125, z+.134, 'rgb2')
pad(2.1, 2.75, T); lathe('Water bottle', 1.0, 3.0, [(0, T), (.13, T), (.13, T+.6), (.07, T+.7), (.07, T+.82), (0, T+.82)], 'black', 24)
asset('potted_plant_02', .95, .85, T, 0, .55, [('', .3)], nolm=True)
trail(.85, C0+.42, 6.02, 7, .55, 9, 1.55)
neon('Code sign', [(1.0, C0+.44, 5.55), (1.0, C0+.22, 5.4), (1.0, C0+.44, 5.25)], 'rgb2', .02, False); neon('Code sign', [(1.0, C0+.62, 5.22), (1.0, C0+.78, 5.6)], 'rgb1', .02, False); neon('Code sign', [(1.0, C0+.96, 5.55), (1.0, C0+1.18, 5.4), (1.0, C0+.96, 5.25)], 'rgb3', .02, False); box('Code sign foot', .9, 1.1, C0+.2, C0+1.2, 5.07, 5.13, 'black', .01)
box('Modesty panel', .3, .36, 2.3, 7.3, .95, DZ-.04, 'char'); boxes('Warm floor light', [(.34, .42, 2.3, 7.3, .9, .95), (2.3, 2.38, 7.32, 8.64, 1.25, 1.3), (1.44, 1.5, C0+.08, C1-.08, .2, .25)], 'amber'); box('Desk edge light', 2.6, 2.66, 2.2, 7.2, DZ-.08, DZ-.045, 'amber')
# turn the main side onto the partition
bpy.context.view_layer.update(); M = Matrix.Translation((0, 11.5*F, 0)) @ Matrix.Rotation(-math.pi/2, 4, 'Z')
for o in set(cur.objects)-TURN: o.matrix_world = M @ o.matrix_world
# window side: 42 inch screen and the second laptop. y here is 2 ft less than in the finished room
Y0, YC, YS = 3.6, 8.75, 6.3; box('Wing top', 0, 2.2, Y0, YC, DZ-.04, T, 'oak', .012)
boxes('Wing fluted end', [(.03+i*.165, .03+i*.165+.13, Y0+.02, Y0+.1, 0, DZ-.04) for i in range(13)], 'oak', bev=.02); box('Wing end backing', .03, 2.15, Y0+.08, Y0+.13, 0, DZ-.04, 'oak')
box('Wing drawers', .1, 1.95, Y0+.13, 4.75, 1.3, DZ-.04, 'oak', .006); boxes('Wing drawer fronts', [(1.95, 2.01, Y0+.15, 4.74, z, z+.52) for z in (1.31, 1.85)], 'char', bev=.008); [pull(2.01, 4.25, z, .42, 'y') for z in (1.7, 2.24)]
box('Wing wall panel', 0, .05, 4.65, 7.95, T, 5.1, 'char'); boxes('Wing ribs', [(.05, .12, 4.67+i*.2, 4.8+i*.2, T, 5.1) for i in range(16)], 'char', bev=.015); box('Wing back light', .13, .17, 4.75, 7.85, T+.01, T+.06, 'rgb3')
screen('42in screen', .42, YS, 3.8, 3.05, 1.72, 'code4', 0); tube('42in arm', (.12, YS, 3.8), (.4, YS, 3.8), .09, 'metal'); box('42in back light', .2, .24, YS-1.3, YS+1.3, 3.1, 4.5, 'rgb3')
keys(1.6, YS+.15, 'rgb1', 'rgb2'); laptop(1.1, 4.35, 18); lathe('Pen cup', .5, 8.2, [(0, T), (.13, T), (.13, T+.35), (.11, T+.35), (.11, T+.03), (0, T+.03)], 'terra'); [tube('Pencil', (.5+dx, 8.2, T+.05), (.5+dx*2.2, 8.2+dx*.6, T+.56), .014, m, 6) for dx, m in ((-.05, 'brass'), (.0, 'black'), (.05, 'green'))]
for k, (hy, hz) in enumerate(((5.52, 5.7), (6.3, 5.7), (7.08, 5.7), (5.91, 6.375), (6.69, 6.375), (6.3, 7.05))):   # hexagon light panels above the 42 inch
    for nm, R0, d0, m in (('Hex panel', .425, .0, 'white'), ('Hex light', .4, .04, 'rgb%d' % (k % 3+1))):
        o = lathe(nm, 0, 0, [(0, 0), (R0, 0), (R0, .04), (0, .04)], m, 6); o.location = (d0*F, hy*F, hz*F); o.rotation_euler = (0, math.pi/2, 0)
# ---- window wall: shelves, poster, neon controller, headphones (y is 2 ft less than in the finished room) ----
for z, y1 in ((5.55, 4.85), (7.0, 5.05)): box('Wall shelf', 0, .72, 3.3, y1, z, z+.09, 'char', .01); box('Wall shelf light', .08, .14, 3.36, y1-.06, z-.03, z, 'amber')
trail(.42, 3.72, 7.09, 13, 2.6, 21, .74); dbooks(.1, .62, 4.15, 4.75, 5.64, 5)
def robot(x, y, z):   # small collectible robot
    for d in (-.08, .08): box('Robot leg', x-.06, x+.06, y+d-.05, y+d+.05, z+.06, z+.3, 'alu', .02); box('Robot foot', x-.08, x+.12, y+d-.065, y+d+.065, z, z+.08, 'terra', .02)
    box('Robot body', x-.1, x+.1, y-.17, y+.17, z+.28, z+.58, 'terra', .04); box('Robot chest', x+.1, x+.112, y-.09, y+.09, z+.36, z+.5, 'rgb2'); box('Robot head', x-.11, x+.11, y-.13, y+.13, z+.61, z+.83, 'white', .05); box('Robot eyes', x+.11, x+.118, y-.09, y+.09, z+.7, z+.76, 'rgb1')
    for d in (-1, 1): tube('Robot arm', (x, y+d*.2, z+.52), (x+.08, y+d*.26, z+.3), .035, 'alu', 10); ball('Robot hand', x+.08, y+d*.26, z+.28, .05, 'terra')
    tube('Robot aerial', (x, y, z+.82), (x, y, z+.95), .01, 'alu', 6); ball('Robot aerial tip', x, y, z+.96, .025, 'rgb3')
robot(.4, 4.72, 7.09)
box('Poster frame', 0, .06, 7.68, 8.92, 5.4, 7.26, 'black', .01); pic('Poster', .066, 8.3, 6.33, 1.12, 1.72, 'poster', 0)
G0 = [(-.5, -.33), (-.63, -.1), (-.6, .12), (-.5, .28), (-.32, .35), (-.14, .27), (.14, .27), (.32, .35), (.5, .28), (.6, .12), (.63, -.1), (.5, -.33), (.36, -.3), (.2, -.08), (-.2, -.08), (-.36, -.3)]; gy, gz = 3.98, 4.72
neon('Neon controller', [(.09, gy+a*.92, gz+b0*.92) for a, b0 in G0], 'rgb2', .022)
for a0, b0 in (((-.38, .1), (-.2, .1)), ((-.29, .01), (-.29, .19))): neon('Neon buttons', [(.09, gy+a0[0], gz+a0[1]), (.09, gy+b0[0], gz+b0[1])], 'rgb3', .018, False)
for a, b0 in ((.21, .1), (.37, .1), (.29, .02), (.29, .18)): ball('Neon buttons', .09, gy+a, gz+b0, .032, 'rgb3')
hx, hy = 1.75, 3.86; cyl('Headphone stand', hx, hy, .2, T, T+.05, 'black'); box('Headphone stand light', hx-.14, hx+.14, hy-.14, hy+.14, T+.05, T+.056, 'rgb1'); tube('Headphone stand', (hx, hy, T), (hx, hy, T+.86), .025, 'alu')
for a in range(10): tube('Headphone band', *[(hx, hy+.27*math.cos(math.pi*k/10), T+.62+.29*math.sin(math.pi*k/10)) for k in (a, a+1)], .035, 'black', 8)
for d in (-.27, .27): soft('Headphone cup', hx-.17, hx+.17, hy+d-.075, hy+d+.075, T+.4, T+.78, 'black', .7)
box('Wing modesty panel', .06, .1, 4.8, 8.7, .95, DZ-.04, 'char'); boxes('Warm floor light', [(.08, .16, 4.8, 8.7, .9, .95), (1.8, 1.88, Y0+.15, 4.72, 1.25, 1.3), (2.05, 2.1, Y0+.2, YC, DZ-.08, DZ-.045)], 'amber')
box('Desk rug', 2.7, 8.2, 5.5, 8.7, 0, .05, 'rugg', .02)
for a in (1.2, 3.2, 5.2, 7.2): cyl('Cabinet downlight', a, 9.7, .13, 8.97, 8.995, 'glow', 18)
asset('wall_clock', 11.8, 11.47, 8.35, 0, .95)
# sliding door
box('Sliding track', 7.25, 13.4, 11.3, 11.5, 7.2, 7.4, 'black')
cur = bpy.data.collections['HALLS_onS']; frame('Stock print 1', 4.4, .03, 5.6, 1.7, 2.4, 'stock1', 90); frame('Stock print 2', 6.5, .03, 5.6, 1.7, 2.4, 'stock2', 90)
group('DOOR_SLIDE'); boxes('Sliding door frame', [(7.3, 10.3, 11.36, 11.46, .05, .2), (7.3, 10.3, 11.36, 11.46, 7.05, 7.2)]+[(a, a+.1, 11.36, 11.46, .05, 7.2) for a in (7.3, 8.25, 9.2, 10.2)], 'black'); box('Sliding fluted glass', 7.35, 10.25, 11.4, 11.42, .15, 7.1, 'frost')
group('DOOR_CHAIR')   # rolls between the two screens in the viewer
# ergonomic chair
cx, cy = 2.55, 6.3
for i in range(5):
    a = 2*math.pi*i/5+.3; e = (cx+.95*math.cos(a), cy+.95*math.sin(a)); tube('Chair base', (cx, cy, .35), (*e, .22), .06, 'black'); soft('Chair castor', e[0]-.1, e[0]+.1, e[1]-.1, e[1]+.1, 0, .2, 'mesh', .9, nu=12, nv=8)
tube('Chair gas lift', (cx, cy, .3), (cx, cy, 1.35), .09, 'metal'); soft('Chair seat', cx-.85, cx+.8, cy-.85, cy+.85, 1.35, 1.75, 'mesh', .4)
soft('Chair mesh back', cx+.78, cx+.98, cy-.8, cy+.8, 1.95, 3.95, 'mesh', .35, 0, 9); soft('Chair lumbar', cx+.68, cx+.85, cy-.6, cy+.6, 2.1, 2.6, 'char', .4); soft('Chair headrest', cx+1.0, cx+1.2, cy-.45, cy+.45, 4.05, 4.55, 'mesh', .45)
tube('Chair spine', (cx+.2, cy, 1.4), (cx+.95, cy, 2.0), .08, 'black'); tube('Chair spine', (cx+.95, cy, 2.0), (cx+1.18, cy, 4.2), .07, 'black')
for d in (-1, 1): tube('Chair arm post', (cx+.2, cy+d*.88, 1.5), (cx+.2, cy+d*.95, 2.25), .06, 'black'); box('Chair arm pad', cx-.4, cx+.45, cy+d*.95-.14, cy+d*.95+.14, 2.23, 2.33, 'mesh', .04)

# ================= BEDROOM =================
group('BEDH'); by = 20.0
boxes('Headboard panels', [(.0, .3, 15.6+i*.55, 15.6+i*.55+.545, .3, 4.5) for i in range(16)], 'headb', bev=.11); box('Headboard ledge', 0, .4, 15.6, 24.4, 4.5, 4.58, 'walnut', .01); box('Headboard light', .02, .1, 15.7, 24.3, 4.6, 4.64, 'led')
box('Bed frame', .3, 6.95, by-3.12, by+3.12, .42, 1.0, 'headb', .1); boxes('Bed feet', [(a, a+.18, b, b+.18, 0, .45) for a in (.6, 6.5) for b in (by-2.9, by+2.72)], 'walnut')
box('Mattress', .3, 6.72, by-2.98, by+2.98, .95, 1.86, 'linen', .13)
sim('Duvet', 'duvet', 'linen', (0, 0, .03), thick=.09); sim('Duvet fold', 'duvet', 'cream', (0, 0, .13), sel=lambda c: c[:, 0] < 3.2, thick=.07); sim('Throw', 'duvet', 'knit', (0, 0, .13), sel=lambda c: (c[:, 0] > 5.1) & (c[:, 0] < 6.45), thick=.05)
for k, y in enumerate((by-1.45, by+1.45)):
    sim('Pillow', 'pillow', 'linen', (.95, y, 2.38), (48, 0, 90), (1.08, 1, .95-.07*k)); sim('Pillow front', 'pillow', 'cream', (1.5, y+.05, 2.28), (36, 0, 90), (1, .95, .9-.06*k))
sim('Accent cushion', 'square', 'mustard', (2.05, by, 2.42), (52, 0, 90), (.95, .95, .95))
for y in (by-3.8, by+3.8):
    box('Bedside table', .18, 1.6, y-.68, y+.68, .8, 1.75, 'walnut', .03); box('Bedside drawer', 1.6, 1.63, y-.62, y+.62, .87, 1.68, 'cream'); tablelamp(.7, y, 1.75)
box('Phone', 1.15, 1.42, by-4.1, by-3.6, 1.75, 1.78, 'black'); books(.9, 1.4, by+4.0, by+4.4, 1.75, 'y', 2)
box('Bedroom rug', 3.6, 9.2, by-4, by+4, 0, .07, 'rug', .03)
# bed set above is drawn against the left wall, then turned so the headboard is on the east (partition) wall
for o in cur.objects:
    o.location = ((24.9-o.location.y/F)*F, (11.83+o.location.x/F)*F, o.location.z); o.rotation_euler = (Matrix.Rotation(math.pi/2, 3, 'Z') @ o.rotation_euler.to_matrix()).to_euler()
group('BED')
# dressing table against washroom wall
box('Dresser top', 10.35, 11.75, 20.4, 24.6, 2.42, 2.52, 'oak', .02); box('Dresser drawers', 10.45, 11.75, 22.9, 24.55, .3, 2.42, 'cream', .02); boxes('Dresser drawer gaps', [(10.435, 10.45, 22.95, 24.5, z, z+.02) for z in (1.0, 1.7)], 'walnut'); box('Dresser leg', 10.45, 11.75, 20.45, 20.55, 0, 2.42, 'oak'); box('Dresser plinth', 10.6, 11.7, 23, 24.5, 0, .3, 'black')
cyl('Stool seat', 10.25, 21.7, .65, 1.05, 1.45, 'terra', 32); cyl('Stool base', 10.25, 21.7, .5, 0, 1.05, 'walnut', 32)
for i, y in enumerate((23.2, 23.5, 23.75)): cyl('Perfume', 11.2, y, .09+.02*i, 2.52, 2.85+.1*(i % 2), ('brass', 'glass', 'terra')[i], 16)
lathe('Dresser vase', 11.2, 24.2, [(0, 2.52), (.16, 2.52), (.24, 2.8), (.08, 3.2)], 'paper')
turn('BED', list(cur.objects), 25.8, 13.25)
group('BED_onN'); rmirror('Dresser mirror', 11.73, 21.7, 4.6, 1.15, 180, 'brass'); turn('BED_onN', list(cur.objects), 25.8, 13.25)
group('BED_onI')
box('Split AC', 13.3, 14, 19.7, 22.7, 7.6, 8.55, 'white', .06); box('AC vent', 13.29, 13.31, 19.85, 22.55, 7.68, 7.8, 'mesh')
group('DOOR_WC'); box('Washroom door leaf', 14.57, 16.87, 17.5, 17.62, .03, 6.88, 'walnut', .01); tube('Door handle', (16.6, 17.48, 3.3), (16.6, 17.4, 3.3), .05, 'brass'); tube('Door handle', (16.6, 17.4, 3.3), (16.2, 17.4, 3.3), .035, 'brass')
group('DOOR_VOID'); boxes('Void door frame leaf', [(14.57, 14.8, 10.32, 10.42, .03, 6.88), (16.7, 16.93, 10.32, 10.42, .03, 6.88), (14.8, 16.7, 10.32, 10.42, .03, .5), (14.8, 16.7, 10.32, 10.42, 6.5, 6.88), (14.8, 16.7, 10.33, 10.41, 3.3, 3.42)], 'black'); box('Void door glass', 14.8, 16.7, 10.36, 10.38, .5, 6.5, 'glass')
group('BED_onW'); curtain('Bedroom curtain', 'y', .2, 16.6, 17.8, .1, 7.7, 'linen'); curtain('Bedroom curtain', 'y', .2, 22.1, 22.85, .1, 7.7, 'linen'); tube('Curtain rod', (.2, 16.4, 7.75), (.2, 22.9, 7.75), .05, 'brass')

# ================= WASHROOM =================
group('BATH')
box('Vanity cabinet', 15.75, 17.26, 17.75, 19.7, 1.25, 2.55, 'oak', .02); box('Vanity top', 15.65, 17.26, 17.7, 19.75, 2.55, 2.67, 'stone', .01); box('Vanity line', 15.735, 15.75, 17.8, 19.65, 1.9, 1.92, 'black')
lathe('Basin', 16.45, 18.72, [(0, 2.72), (.3, 2.67), (.62, 3.05), (.58, 3.05), (.3, 2.76), (0, 2.76)], 'ceramic', 36); tube('Basin tap', (17.1, 18.72, 2.67), (17.1, 18.72, 3.5), .05, 'brass'); tube('Basin tap', (17.1, 18.72, 3.48), (16.65, 18.72, 3.45), .045, 'brass')
box('Mirror cabinet', 16.85, 17.26, 17.75, 19.7, 3.9, 6.4, 'oak', .01); box('Mirror door', 16.83, 16.85, 17.8, 19.65, 3.95, 6.35, 'mirror'); box('Mirror light', 16.9, 17.2, 17.8, 19.65, 3.84, 3.9, 'led')
lathe('WC bowl', 16.0, 20.95, [(0, .75), (.35, .75), (.62, 1.15), (.7, 1.42), (.5, 1.42), (.42, 1.1), (0, 1.0)], 'ceramic', 36, 1.35, 1); lathe('WC seat', 16.0, 20.95, [(0, 1.42), (.72, 1.42), (.72, 1.5), (0, 1.52)], 'white', 36, 1.35, 1); box('WC mount', 16.3, 17.26, 20.35, 21.55, .7, 1.42, 'ceramic', .08)
box('Cistern ledge', 16.9, 17.26, 19.95, 21.95, 0, 3.7, 'tileg'); box('Flush plate', 16.88, 16.9, 20.55, 21.35, 2.7, 3.2, 'metal'); tube('Health faucet', (16.85, 20.1, 1.9), (16.75, 20.1, 2.5), .05, 'metal')
box('Shower glass', 14.65, 17.24, 22.2, 22.24, 0, 6.8, 'glass'); boxes('Shower glass frame', [(14.6, 17.24, 22.18, 22.26, 6.8, 6.88), (14.6, 14.68, 22.18, 22.26, 0, 6.88), (12.12, 17.26, 22.17, 22.27, -.04, .06)], 'black')
tube('Shower pipe', (15.2, 24.85, 3.2), (15.2, 24.85, 7.3), .05, 'brass'); tube('Shower arm', (15.2, 24.85, 7.3), (15.2, 23.9, 7.3), .05, 'brass'); cyl('Rain shower', 15.2, 23.85, .45, 7.15, 7.22, 'brass', 32); box('Shower mixer', 14.9, 15.5, 24.7, 24.95, 3.2, 3.4, 'brass', .03)
o = cyl('Geyser', 0, 0, .55, -.9, .9, 'white', 32); o.rotation_euler = (math.pi/2, 0, 0); o.location = (16.6*F, 23.7*F, 8.2*F)
boxes('Shower niche', [(17.0, 17.26, 23.1, 24.6, 3.5, 3.56), (17.0, 17.26, 23.1, 24.6, 4.6, 4.66)], 'stone'); [cyl('Bottle', 17.12, 23.3+i*.25, .07, 3.56, 4.1, ('paper', 'green', 'terra', 'brass')[i], 14) for i in range(4)]
tube('Towel rail', (12.3, 20.3, 4.2), (12.3, 21.9, 4.2), .04, 'brass'); box('Towel', 12.22, 12.38, 20.5, 21.6, 2.6, 4.24, 'terra', .04); box('Bath mat', 12.6, 14.4, 21.1, 22.0, -.04, .03, 'cream', .02) ; asset('potted_plant_04', 16.95, 18.0, 2.67, 0, .6)

# ================= CEILING (viewer hides it from above) =================
group('CEIL'); boxes('Ceiling slab', [(-.5, 14.5, -.5, 25.5, H, H+.3), (14.5, 20.2, WY, 25.5, H, H+.3)], 'ceiling')
group('CEIL_A')
for (x0, x1, y0, y1) in ((0, 14, 0, YP), (0, 14, YP+.33, 25)):
    e = 1.3; Z = (9.0, H); boxes('False ceiling', [(x0, x1, y0, y0+e)+Z, (x0, x1, y1-e, y1)+Z, (x0, x0+e, y0+e, y1-e)+Z, (x1-e, x1, y0+e, y1-e)+Z], 'ceiling')
    boxes('Cove light', [(x0+e, x1-e, y0+e, y0+e+.05, 9.3, 9.36), (x0+e, x1-e, y1-e-.05, y1-e, 9.3, 9.36), (x0+e, x0+e+.05, y0+e, y1-e, 9.3, 9.36), (x1-e-.05, x1-e, y0+e, y1-e, 9.3, 9.36)], 'rgb1' if y0 == 0 else 'led')
group('CEIL2')
def fan(x, y, g):   # its own group, so the viewer can spin it and it leaves no fixed shadow
    global cur; keep = cur; group(g)
    cyl('Fan rod', x, y, .05, 8.3, H, 'black', 12); lathe('Fan motor', x, y, [(0, 8.1), (.35, 8.12), (.4, 8.25), (.2, 8.4), (0, 8.4)], 'black')
    for k in range(3):
        a = 120*k+20; r = math.radians(a); box('Fan blade', x+1.35*math.cos(r)-1, x+1.35*math.cos(r)+1, y+1.35*math.sin(r)-.2, y+1.35*math.sin(r)+.2, 8.22, 8.25, 'walnut', 0, a)
    cur = keep
fan(5.4, 6.4, 'DOOR_FANHALL'); fan(4.9, 19.6, 'DOOR_FANBED')
for x, y in ((2, 2), (8, 2), (2, 6.5), (8, 6.5), (12, 2), (12, 7), (12, 11), (2, 16), (8, 16), (2, 22), (8, 22), (12, 16), (12, 21), (17.4, 23.6), (17.6, 20.8)): cyl('Downlight', x, y, .22, H-.04, H-.01, 'glow', 20)

move(['BATH'], BX, 0); move(['HALLN', 'DOOR_SLIDE', 'DOOR_CHAIR', 'BEDH'], 0, YP-11.5); move(['DOOR_TABLE'], 0, .5)

exec(compile(open(ROOT+'house.py', encoding='utf8').read(), 'house', 'exec'))

# ================= lights & cameras for renders =================
group('RIG')
def area(n, x, y, z, sx, sy, w, col=(1, .86, .7)):
    d = bpy.data.lights.new(n, 'AREA'); d.shape = 'RECTANGLE'; d.size = sx*F; d.size_y = sy*F; d.energy = w; d.color = col; o = bpy.data.objects.new(n, d); o.location = (x*F, y*F, z*F); o.visible_camera = o.visible_glossy = False; cur.objects.link(o); return o
area('Hall light', 6, 6.2, 9.3, 8, 8, 34); area('Bed light', 6, 19.4, 9.3, 8, 7, 26); area('Bath light', 17.1, 21, 9.3, 3, 5, 24); area('Passage light', 12, 16, 9.3, 2, 3, 6)
for n, x, y, r, sx in (('Hall window light', .1, 2.8, (0, -math.pi/2, 0), 4), ('Bed window light', .1, 20, (0, -math.pi/2, 0), 4.8)):
    o = area(n, x, y, 5, 4, sx, 70, (.85, .93, 1)); o.rotation_euler = r
for n, x, y, sx, sy, e in (('P hall', 39.7, 7.5, 7, 10, 34), ('P kitchen', 26.5, 5, 9, 7, 34), ('P corridor', 32.4, 15.8, 2, 10, 11), ('P bedroom', 25.2, 19.6, 7, 8, 27), ('P bath', 25.4, 12.2, 8, 1.6, 34), ('P toilet', 32.4, 23.4, 2, 2, 9), ('O parking', 40, 20.2, 6, 6, 16), ('O void', 17, 12, 3, 4, 5), ('O stair', 17, 3, 3, 3, 5), ('O terrace', 7, 12, 8, 8, 14), ('O terrace2', 33, 12, 12, 8, 18), ('O front', 12, -1.5, 4, 1, 5), ('O front2', 42.6, -1.5, 4, 1, 5), ('O garden', -7, 11, 8, 14, 9), ('O road', 52, 10, 4, 24, 18)): area(n+' light', x, y, 14 if 'terrace' in n else 9.2 if n[2:] not in ('front', 'front2') else 7.8, sx, sy, e)
for n, x, y, r, sx, e in (('Hall road window light', 44.62, 7.5, (0, math.pi/2, 0), 4.8, 45), ('Kitchen window light', 24.9, .08, (math.pi/2, 0, 0), 3.2, 28), ('Hall side window light', 37.4, .15, (math.pi/2, 0, 0), 3.6, 28), ('Parents window light', 25, 24.72, (-math.pi/2, 0, 0), 4.6, 32)):
    o = area(n, x, y, 5, *((4, sx) if 'road' in n else (sx, 3.4)), e, (.85, .93, 1)); o.rotation_euler = r
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 5; sd.color = (1, .93, .82); sd.angle = .012; so = bpy.data.objects.new('Sun', sd); so.rotation_euler = (Vector((0, 0, 0))-Vector((-1, -.42, .95))).to_track_quat('-Z', 'Y').to_euler(); cur.objects.link(so)
CAMS = {'30_ironing': ((23.2, 16.75, 5.5), (29.3, 19.7, 3.1), 18), '28_shower': ((23.0, 11.7, 5.7), (28.2, 12.5, 3.4), 17), '27_neighbour_veranda': ((57.5, 27.0, 6.2), (41, 38.5, 2.6), 20), '25_terrace': ((3.2, 3.4, 15.4), (19.5, 21.5, 11.2), 20), '22_tv_wall': ((41.9, 1.2, 5.6), (38.6, 14.5, 3.5), 18), '19_street': ((82, -20, 17), (42, 13, 9), 24), '20_open_parking': ((57.6, 8.5, 6.0), (46.6, 20.6, 2.6), 22), '21_side_gap': ((57, -15, 5.6), (44, 14, 9), 20), '1_overview': ((74, -44, 62), (22, 9.5, 0), 38), '8_family_hall': ((36.0, 11.9, 5.6), (39.4, 1.6, 1.9), 17), '9_kitchen': ((33.6, 9.7, 5.7), (24.5, 2.6, 3.0), 17), '18_pooja_ghar': ((32.3, 9.8, 5.3), (32.2, 0, 4.4), 21), '10_parents_bedroom': ((29.6, 18.6, 5.6), (22.0, 22.6, 2.2), 17), '14_parents_bath': ((30.05, 12.0, 5.6), (22.5, 12.25, 2.4), 16), '26_washing_machine': ((25.9, 12.1, 5.3), (21.0, 12.2, 2.5), 17), '32_washbasin': ((33.75, 16.2, 5.5), (30.9, 20.0, 3.2), 18), '15_toilet': ((32.2, 20.9, 5.6), (32.45, 24.4, 1.7), 17), '16_passage': ((46.6, -3.4, 5.4), (20, -2.4, 0.4), 25), '17_corridor': ((32.0, 3.6, 5.6), (32.6, 18, 3.6), 17), '11_void': ((15.2, 13.6, 5.4), (20.6, 9.6, 3.0), 16), '12_parking': ((57.4, 11.0, 6.4), (42, 19.6, 2.6), 24), '13_garden': ((-1.6, 1.2, 5.6), (-9.8, 18, 2.6), 20), '2_workstation': ((9.9, 3.7, 5.3), (4.4, 12.4, 3.9), 17), '23_sofa_bed': ((9.9, 11.3, 6.2), (4.9, 3.6, 1.6), 17), '24_from_sofa': ((5.3, .9, 4.0), (5.0, 13, 3.9), 18), '3_hall': ((12.9, 11.6, 5.6), (4.2, 3.4, 2.3), 19), '4_bedroom': ((12.6, 22.4, 5.6), (4.2, 15.4, 2.2), 18), '5_washroom': ((14.8, 17.75, 5.6), (18.1, 21.9, 2.8), 16), '6_plan': ((21.5, 11, 110), (21.5, 11, 0), 50), '7_wardrobe': ((1.0, 15.0, 5.7), (9.4, 23.4, 3.0), 18)}
for n, (p, t, l) in CAMS.items():
    c = bpy.data.cameras.new(n); c.lens = l; c.clip_start = .02; o = bpy.data.objects.new(n, c); o.location = Vector(p)*F; cur.objects.link(o)
    o.rotation_euler = (0, 0, 0) if 'plan' in n else (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
sc.camera = bpy.data.objects['1_overview']
w = sc.world or bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.82, .88, .95, 1); bg.inputs[1].default_value = .6
sc.unit_settings.system = 'IMPERIAL'
