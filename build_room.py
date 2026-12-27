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
def curtain(name, axis, at, a0, a1, z0, z1, m):
    n = 60; vs, fs, uv = [], [], []
    for z in (z0, z1):
        for i in range(n+1):
            p = a0+(a1-a0)*i/n; d = at+.09*math.sin(i*1.35)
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
X0, X1 = 2.3, 8.3
box('Sofa base', X0+.1, X1-.1, .3, 3.05, .42, .95, 'sofa', .09); box('Sofa back frame', X0+.1, X1-.1, .2, .75, .42, 2.35, 'sofa', .16)
for a in (X0, X1-.62): box('Sofa arm', a, a+.62, .2, 3.12, .42, 1.98, 'sofa', .2)
for k, a in enumerate((X0+1.81, X1-1.81)):
    sim('Sofa seat cushion', 'seat', 'sofa', (a, 2.0, 1.2), (0, 0, 180*k), (1.0, 1.02, .8)); sim('Sofa back cushion', 'back', 'sofa', (a, 1.02, 2.05), (76, 0, 180), (1.0-.02*k, 1, .85))
sim('Cushion', 'square', 'terra', (3.35, 1.55, 2.0), (68, 0, 194)); sim('Cushion', 'square', 'cream', (7.2, 1.5, 2.0), (68, 0, 168)); sim('Cushion', 'square', 'mustard', (6.55, 1.72, 1.92), (62, 0, 176), (.85, .85, .9))
boxes('Sofa legs', [(a, a+.13, b, b+.13, 0, .43) for a in (2.55, 7.92) for b in (.5, 2.75)], 'walnut', bev=.02)
group('TABLE'); asset('coffee_table_round_01', 5.6, 5.3, .07, 0, .6); TT = .07+1.19*.6/.74; asset('ceramic_vase_01', 5.95, 5.6, TT, 0, .55); box('Magazine', 4.85, 5.5, 4.85, 5.35, TT+.005, TT+.04, 'bk1', 0, 15); box('Magazine', 4.9, 5.45, 4.9, 5.35, TT+.04, TT+.07, 'paper', 0, 28)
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
group('HALLS_onS'); frame('Art 1', 4.4, .03, 5.6, 1.7, 2.4, 'art1', 90); frame('Art 2', 6.5, .03, 5.6, 1.7, 2.4, 'art2', 90)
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
mat('dmat', tex=deskmat(), r=.9, tile=3); T = DZ+.1; U0, U1 = 4.14, 11.34
def pull(x, y, z, l, ax='z'):   # slim brass handle on a front that faces +x
    box('Handle', x, x+.05, *((y-.02, y+.02, z-l/2, z+l/2) if ax == 'z' else (y-l/2, y+l/2, z-.02, z+.02)), 'brass', .008)
box('Workstation top', 0, 2.3, U0, U1, DZ-.04, T, 'walnut', .012)
boxes('Workstation carcass', [(0, 1.25, U0, U0+.08, T, 8.96), (0, 1.25, U1-.08, U1, T, 8.96), (0, 1.25, U0+.08, U1-.08, 5.12, 5.2), (0, 1.25, U0+.08, U1-.08, 6.3, 6.38), (0, 1.25, U0+.08, U1-.08, 8.88, 8.96), (0, 1.2, 6.5, 6.56, 5.2, 6.3), (0, 1.2, 8.92, 8.98, 5.2, 6.3)], 'walnut', bev=.006)
boxes('Workstation back', [(.0, .05, U0+.08+i*.2, U0+.08+i*.2+.19, T, 5.12) for i in range(35)], 'walnut', bev=.008); box('Shelf back', 0, .04, U0+.08, U1-.08, 5.2, 6.3, 'walnut')
W3 = (U1-U0-.16)/6
boxes('Upper shutters', [(1.2, 1.27, U0+.08+i*W3+.008, U0+.08+(i+1)*W3-.008, 6.39, 8.87) for i in range(6)], 'char', bev=.008); box('Upper cabinet', .05, 1.2, U0+.08, U1-.08, 6.38, 8.88, 'char')
for i in range(6): pull(1.27, U0+.08+(i+(.9 if i % 2 == 0 else .1))*W3, 6.85, .6)
box('Task light', .55, .65, U0+.2, U1-.2, 5.09, 5.12, 'rgb1'); box('Shelf light', .1, .16, U0+.2, U1-.2, 6.26, 6.3, 'rgb3')
box('Desk edge light', 2.21, 2.25, U0+2.1, U1-.1, DZ-.075, DZ-.045, 'rgb2'); box('Monitor back light', .6, .62, 7.6, 9.8, T+.85, T+1.85, 'rgb1')
# base: drawers and an open bay for the PC
boxes('Base carcass', [(.05, 2.15, 9.92, 9.98, .3, DZ-.04), (.05, 2.15, 10.64, 10.7, .3, DZ-.04), (.05, 2.15, U1-.06, U1, .3, DZ-.04), (.05, 2.15, 9.98, U1-.06, .3, .36), (.05, .1, 9.98, U1, .36, DZ-.04)], 'walnut', bev=.006); box('Base plinth', .1, 2.0, 9.98, U1-.04, 0, .3, 'black')
boxes('Drawer fronts', [(2.12, 2.18, 9.93, 10.69, z+.01, z+.66) for z in (.32, .99, 1.66)], 'char', bev=.008); [pull(2.18, 10.31, z, .4, 'y') for z in (.82, 1.49, 2.16)]
box('Cable tray', .25, .65, 7.4, 9.8, 1.95, 2.15, 'black')
box('Desk mat', 1.15, 2.4, 7.2, 10.1, T, T+.015, 'dmat')
screen('34in ultrawide monitor', .72, 8.7, T+1.35, 2.66, 1.15, 'code1', 0)
tube('Monitor arm', (.3, 8.7, T), (.3, 8.7, T+1.25), .06, 'metal'); tube('Monitor arm', (.3, 8.7, T+1.25), (.68, 8.7, T+1.35), .06, 'metal'); cyl('Monitor arm clamp', .3, 8.7, .17, T, T+.06, 'metal')
screen('24in vertical monitor', .98, 10.52, T+1.3, 1.02, 1.8, 'code2', -26)
tube('Side monitor arm', (.45, 10.62, T), (.45, 10.62, T+1.3), .05, 'metal'); tube('Side monitor arm', (.45, 10.62, T+1.3), (.93, 10.54, T+1.3), .05, 'metal')
box('Monitor light bar', .74, .86, 7.95, 9.45, T+1.98, T+2.05, 'black', .02); box('Light bar led', .8, .87, 8.0, 9.4, T+1.965, T+1.98, 'glow'); box('Webcam', .68, .8, 8.6, 8.8, T+2.05, T+2.16, 'black', .02)
# laptop on a slim stand
def laptop(lx, ly, rz):
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz)); at = lambda u, v: (lx+u*c-v*s, ly+u*s+v*c)
    def b(n, u, v, du, dv, z0, z1, m, bev=0): x, y = at(u, v); box(n, x-du, x+du, y-dv, y+dv, z0, z1, m, bev, rz)
    b('Laptop stand', 0, 0, .34, .36, T, T+.03, 'alu', .01); b('Laptop stand', -.27, 0, .025, .16, T+.02, T+.36, 'alu', .01); b('Laptop stand', 0, 0, .34, .4, T+.35, T+.38, 'alu', .01)
    b('Laptop base', 0, 0, .38, .58, T+.38, T+.43, 'alu', .015); b('Laptop keyboard', -.08, 0, .17, .5, T+.431, T+.437, 'black'); b('Laptop trackpad', .23, 0, .1, .17, T+.431, T+.436, 'metal')
    screen('Laptop display', *at(-.42, 0), T+.82, 1.12, .72, 'code3', rz)
# keyboard, mouse, accessories
box('Keyboard glow', 1.525, 2.025, 7.975, 9.275, T+.016, T+.032, 'rgb2', .005); box('Mouse glow', 1.6, 1.99, 9.485, 9.715, T+.016, T+.028, 'rgb3', .005)
box('Mechanical keyboard', 1.55, 2.0, 8.0, 9.25, T+.015, T+.08, 'black', .02)
boxes('Keycaps', [(1.58+r*.078, 1.645+r*.078, 8.03+k*.08, 8.095+k*.08, T+.08, T+.115) for r in range(5) for k in range(15) if not (r == 4 and 4 <= k <= 9)]+[(1.892, 1.957, 8.35, 8.815, T+.08, T+.115)], 'keys')
soft('Mouse', 1.62, 1.97, 9.5, 9.7, T+.01, T+.13, 'black', .7); None
lathe('Coffee mug', 2.0, 7.35, [(0, T+.015), (.13, T+.015), (.14, T+.33), (.12, T+.33), (.11, T+.06), (0, T+.06)], 'terra')
box('Thunderbolt dock', .35, .6, 7.15, 7.75, T, T+.12, 'alu', .02); box('Dock light', .6, .605, 7.2, 7.24, T+.04, T+.07, 'led')
for y in (7.55, 9.88): box('Speaker', .3, .62, y-.05+(.3 if y < 8 else -.12), y+.2+(.3 if y < 8 else -.12), T+.0, T+.62, 'black', .03)
cyl('Headphone stand', 1.4, 10.78, .17, T, T+.03, 'walnut'); tube('Headphone stand', (1.4, 10.78, T), (1.4, 10.78, T+.8), .025, 'walnut')
for a in range(8):
    p = [(1.4+.27*math.cos(math.pi*(k)/8), 10.78, T+.62+.27*math.sin(math.pi*(k)/8)) for k in (a, a+1)]; tube('Headphone band', *p, .03, 'black', 8)
for d in (-.27, .27): soft('Headphone cup', 1.4+d-.07, 1.4+d+.07, 10.62, 10.94, T+.42, T+.76, 'black', .7)
box('LED strip', .06, .1, 4.3, 11.2, T+.03, T+.09, 'rgb1')
# under desk
box('UPS inverter', .3, 1.5, 10.8, 11.17, .38, 1.35, 'mesh', .03); box('UPS light', 1.5, 1.507, 10.96, 11.0, 1.1, 1.14, 'rgb2')
# glass-sided PC on the desk, in the corner: its lit side faces the chair
a, b, PT = .25, 1.65, T+1.5
boxes('PC case', [(a, b, 4.36, 4.4, T+.04, PT), (a, b, 4.36, 5.02, PT-.05, PT), (a, b, 4.36, 5.02, T+.04, T+.12), (b-.05, b, 4.36, 5.02, T+.04, PT), (a, a+.05, 4.36, 5.02, T+.04, PT)], 'black', bev=.006); boxes('PC feet', [(x, x+.1, 4.4, 4.98, T, T+.04) for x in (a+.1, b-.2)], 'black')
box('PC mainboard', a+.1, 1.02, 4.4, 4.43, T+.25, PT-.12, 'char'); box('PC graphics card', a+.08, 1.0, 4.45, 4.85, T+.42, T+.56, 'mesh', .01); box('PC card light', a+.1, .98, 4.851, 4.862, T+.47, T+.5, 'rgb3')
boxes('PC memory light', [(.86+i*.045, .88+i*.045, 4.44, 4.56, T+.8, T+1.16) for i in range(4)], 'rgb1')
for x, z, R0, m in ((1.32, T+.33, .185, 'rgb2'), (1.32, T+.76, .185, 'rgb1'), (1.32, T+1.19, .185, 'rgb3'), (.62, T+.98, .17, 'rgb2')):
    o = lathe('PC fan ring', 0, 0, [(R0-.03, 0), (R0, 0), (R0, .03), (R0-.03, .03), (R0-.03, 0)], m, 32); o.location = (x*F, 4.9*F, z*F); o.rotation_euler = (-math.pi/2, 0, 0)
    o = lathe('PC fan', 0, 0, [(0, 0), (R0-.04, 0), (R0-.04, .015), (0, .015)], 'mesh', 24); o.location = (x*F, 4.89*F, z*F); o.rotation_euler = (-math.pi/2, 0, 0)
# open shelf: books, plants, router
books(.15, .75, 4.4, 5.3, 5.2, 'y', 8); asset('ceramic_vase_03', .6, 5.95, 5.2, 0, .75); asset('book_encyclopedia_set_01', .5, 6.7, 5.2, 90, 1, [('book', .22)], only=['book0', 'book10', 'book11', 'book12']); books(.15, .75, 7.75, 8.4, 5.2, 'y', 5); asset('potted_plant_04', .6, 9.4, 5.2, 0, .8); books(.15, .75, 9.85, 10.55, 5.2, 'y', 6)
box('Wi-Fi router', .3, .65, 10.72, 11.2, 5.2, 5.3, 'white', .02); [tube('Router antenna', (.33, y, 5.25), (.33, y, 5.85), .02, 'white', 6) for y in (10.78, 11.14)]
# ergonomic chair
cx, cy = 3.25, 8.65
for i in range(5):
    a = 2*math.pi*i/5+.3; e = (cx+.95*math.cos(a), cy+.95*math.sin(a)); tube('Chair base', (cx, cy, .35), (*e, .22), .06, 'black'); soft('Chair castor', e[0]-.1, e[0]+.1, e[1]-.1, e[1]+.1, 0, .2, 'mesh', .9, nu=12, nv=8)
tube('Chair gas lift', (cx, cy, .3), (cx, cy, 1.35), .09, 'metal'); soft('Chair seat', cx-.85, cx+.8, cy-.85, cy+.85, 1.35, 1.75, 'mesh', .4)
soft('Chair mesh back', cx+.78, cx+.98, cy-.8, cy+.8, 1.95, 3.95, 'mesh', .35, 0, 9); soft('Chair lumbar', cx+.68, cx+.85, cy-.6, cy+.6, 2.1, 2.6, 'char', .4); soft('Chair headrest', cx+1.0, cx+1.2, cy-.45, cy+.45, 4.05, 4.55, 'mesh', .45)
tube('Chair spine', (cx+.2, cy, 1.4), (cx+.95, cy, 2.0), .08, 'black'); tube('Chair spine', (cx+.95, cy, 2.0), (cx+1.18, cy, 4.2), .07, 'black')
for d in (-1, 1): tube('Chair arm post', (cx+.2, cy+d*.88, 1.5), (cx+.2, cy+d*.95, 2.25), .06, 'black'); box('Chair arm pad', cx-.4, cx+.45, cy+d*.95-.14, cy+d*.95+.14, 2.23, 2.33, 'mesh', .04)
# turn the main run onto the partition: depth now runs down from y = 11.5, along becomes x
bpy.context.view_layer.update(); M = Matrix.Translation((-U0*F, 11.5*F, 0)) @ Matrix.Rotation(-math.pi/2, 4, 'Z')
for o in set(cur.objects)-TURN: o.matrix_world = M @ o.matrix_world
# laptop wing along the left wall
Y0, YC = 6.5, 9.2; box('Wing top', 0, 2.0, Y0, YC, DZ-.04, T, 'walnut', .012); box('Wing back', .02, .06, Y0+.1, YC, .3, DZ-.04, 'walnut')
boxes('Wing fluted end', [(.03+i*.16, .03+i*.16+.13, Y0+.02, Y0+.1, .06, DZ-.04) for i in range(12)], 'walnut', bev=.02); box('Wing end backing', .03, 1.95, Y0+.08, Y0+.13, 0, DZ-.04, 'walnut')
box('Wing drawer box', .05, 1.88, Y0+.13, 7.5, .3, DZ-.04, 'walnut', .006); box('Wing plinth', .1, 1.75, Y0+.13, 7.48, 0, .3, 'black')
boxes('Wing drawer fronts', [(1.88, 1.94, Y0+.14, 7.49, z+.01, z+.66) for z in (.32, .99, 1.66)], 'char', bev=.008); [pull(1.94, 7.06, z, .42, 'y') for z in (.82, 1.49, 2.16)]
laptop(1.0, 8.35, 0); box('Writing pad', .75, 1.5, 6.75, 7.45, T, T+.05, 'bk0', .01, 8); tube('Pen', (.95, 6.95, T+.07), (1.3, 7.2, T+.07), .02, 'brass', 8)
asset('potted_plant_04', .45, 7.3, T, 0, .75)
for k, (hy, hz) in enumerate(((7.2, 6.0), (7.98, 6.0), (8.76, 6.0), (7.59, 6.675), (8.37, 6.675), (7.98, 7.35))):   # hexagon light panels above the laptop side
    for nm, R0, d0, m in (('Hex panel', .425, .0, 'white'), ('Hex light', .4, .04, 'rgb%d' % (k % 3+1))):
        o = lathe(nm, 0, 0, [(0, 0), (R0, 0), (R0, .04), (0, .04)], m, 6); o.location = (d0*F, hy*F, hz*F); o.rotation_euler = (0, math.pi/2, 0)
lathe('Pen cup', .35, 6.8, [(0, T), (.13, T), (.13, T+.35), (.11, T+.35), (.11, T+.03), (0, T+.03)], 'terra'); [tube('Pencil', (.35+dx, 6.8, T+.05), (.35+dx*2.2, 6.8+dx*.6, T+.56), .014, m, 6) for dx, m in ((-.05, 'brass'), (.0, 'black'), (.05, 'green'))]
asset('wall_clock', 11.8, 11.47, 8.35, 0, .95)
# sliding door
box('Sliding track', 7.25, 13.4, 11.3, 11.5, 7.2, 7.4, 'black')
group('DOOR_SLIDE'); boxes('Sliding door frame', [(7.3, 10.3, 11.36, 11.46, .05, .2), (7.3, 10.3, 11.36, 11.46, 7.05, 7.2)]+[(a, a+.1, 11.36, 11.46, .05, 7.2) for a in (7.3, 8.25, 9.2, 10.2)], 'black'); box('Sliding fluted glass', 7.35, 10.25, 11.4, 11.42, .15, 7.1, 'frost')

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
    boxes('Cove light', [(x0+e, x1-e, y0+e, y0+e+.05, 9.3, 9.36), (x0+e, x1-e, y1-e-.05, y1-e, 9.3, 9.36), (x0+e, x0+e+.05, y0+e, y1-e, 9.3, 9.36), (x1-e-.05, x1-e, y0+e, y1-e, 9.3, 9.36)], 'led')
group('CEIL2')
def fan(x, y):
    cyl('Fan rod', x, y, .05, 8.3, H, 'black', 12); lathe('Fan motor', x, y, [(0, 8.1), (.35, 8.12), (.4, 8.25), (.2, 8.4), (0, 8.4)], 'black')
    for k in range(3):
        a = 120*k+20; r = math.radians(a); box('Fan blade', x+1.35*math.cos(r)-1, x+1.35*math.cos(r)+1, y+1.35*math.sin(r)-.2, y+1.35*math.sin(r)+.2, 8.22, 8.25, 'walnut', 0, a)
fan(5.4, 6.4); fan(4.9, 19.6)
for x, y in ((2, 2), (8, 2), (2, 6.5), (8, 6.5), (12, 2), (12, 7), (12, 11), (2, 16), (8, 16), (2, 22), (8, 22), (12, 16), (12, 21), (17.4, 23.6), (17.6, 20.8)): cyl('Downlight', x, y, .22, H-.04, H-.01, 'glow', 20)

move(['BATH'], BX, 0); move(['HALLN', 'DOOR_SLIDE', 'BEDH'], 0, YP-11.5); move(['TABLE'], 0, .5)

exec(compile(open(ROOT+'house.py', encoding='utf8').read(), 'house', 'exec'))

# ================= lights & cameras for renders =================
# ================= outside walls in peach: every wall face that looks at open air, the parking, stairs or void =================
finish('peach', np.ones((64, 64, 3))*hexc('#f7cfb2'), .9, .9, readimg(f'{ROOT}assets/tex/white_plaster_02/nor.jpg', 512), .35)
def open_air(x, y):
    if 34.92 < x < 45.2 and 15 < y < 25: return True
    return not any(a <= x <= b and c <= y <= d for a, b, c, d in ((-.5, 14.5, -.5, 25.5), (14.5, 20.2, WY, 25.5), (19.72, 45.2, -.5, 10.67), (23.87, 45.2, 10.67, 14.67), (19.72, 45.2, 14.67, 25.5)))
bpy.context.view_layer.update(); PEACH = []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name.startswith(('Hall inner wall', 'Partition')) or [s.material for s in o.material_slots] != [MAT['wall'][0]]: continue
    q = o.matrix_world; hits = []
    for p in o.data.polygons:
        nn = q.to_3x3() @ p.normal
        if abs(nn.z) > .5 or len(p.vertices) != 4: continue
        v = [q @ o.data.vertices[i].co/F for i in p.vertices]; pts = [(v[0]*(1-s)+v[1]*s)*(1-t)+(v[3]*(1-s)+v[2]*s)*t+nn.normalized()*.12 for s in (.02, .15, .3, .5, .7, .85, .98) for t in (.02, .15, .3, .5, .7, .85, .98)]
        if any(open_air(k.x, k.y) for k in pts): hits.append(p.index)
    if hits:
        if o.data.users > 1: o.data = o.data.copy()
        o.data.materials.append(MAT['peach'][0]); PEACH.append(o.name)
        for i in hits: o.data.polygons[i].material_index = 1
group('RIG')
def area(n, x, y, z, sx, sy, w, col=(1, .86, .7)):
    d = bpy.data.lights.new(n, 'AREA'); d.shape = 'RECTANGLE'; d.size = sx*F; d.size_y = sy*F; d.energy = w; d.color = col; o = bpy.data.objects.new(n, d); o.location = (x*F, y*F, z*F); o.visible_camera = o.visible_glossy = False; cur.objects.link(o); return o
area('Hall light', 6, 6.2, 9.3, 8, 8, 28); area('Bed light', 6, 19.4, 9.3, 8, 7, 26); area('Bath light', 17.1, 21, 9.3, 3, 5, 24); area('Passage light', 12, 16, 9.3, 2, 3, 6)
for n, x, y, r, sx in (('Hall window light', .1, 2.8, (0, -math.pi/2, 0), 4), ('Bed window light', .1, 20, (0, -math.pi/2, 0), 4.8)):
    o = area(n, x, y, 5, 4, sx, 70, (.85, .93, 1)); o.rotation_euler = r
for n, x, y, sx, sy, e in (('P hall', 39.7, 7.5, 7, 10, 34), ('P kitchen', 26.5, 5, 9, 7, 34), ('P corridor', 32.4, 14.5, 2, 8, 9), ('P bedroom', 25.2, 20, 7, 7, 26), ('P bath', 27.2, 12.7, 4, 2, 14), ('P toilet', 32.4, 22.4, 2, 3, 12), ('O parking', 40, 20.2, 6, 6, 16), ('O void', 17, 12, 3, 4, 5), ('O stair', 17, 3, 3, 3, 5), ('O front', 12, -1.5, 4, 1, 5), ('O front2', 42.6, -1.5, 4, 1, 5), ('O garden', -7, 11, 8, 14, 9), ('O road', 52, 10, 4, 24, 18)): area(n+' light', x, y, 9.2 if n[2:] not in ('front', 'front2') else 7.8, sx, sy, e)
for n, x, y, r, sx, e in (('Hall road window light', 44.62, 7.5, (0, math.pi/2, 0), 4.8, 45), ('Kitchen window light', 24.9, .08, (math.pi/2, 0, 0), 3.2, 28), ('Hall side window light', 37.4, .15, (math.pi/2, 0, 0), 3.6, 28), ('Parents window light', 25, 24.72, (-math.pi/2, 0, 0), 4.6, 32)):
    o = area(n, x, y, 5, *((4, sx) if 'road' in n else (sx, 3.4)), e, (.85, .93, 1)); o.rotation_euler = r
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 5; sd.color = (1, .93, .82); sd.angle = .012; so = bpy.data.objects.new('Sun', sd); so.rotation_euler = (Vector((0, 0, 0))-Vector((-1, -.42, .95))).to_track_quat('-Z', 'Y').to_euler(); cur.objects.link(so)
CAMS = {'19_street': ((82, -20, 17), (42, 13, 9), 24), '20_open_parking': ((57.6, 8.5, 6.0), (46.6, 20.6, 2.6), 22), '21_side_gap': ((57, -15, 5.6), (44, 14, 9), 20), '1_overview': ((74, -44, 62), (22, 9.5, 0), 38), '8_family_hall': ((36.0, 13.6, 5.6), (42.6, 4.6, 2.4), 17), '9_kitchen': ((33.6, 9.7, 5.7), (24.5, 2.6, 3.0), 17), '18_pooja_ghar': ((32.3, 9.8, 5.3), (32.2, 0, 4.4), 21), '10_parents_bedroom': ((29.6, 18.6, 5.6), (22.0, 22.6, 2.2), 17), '14_parents_bath': ((29.9, 11.75, 5.6), (25.4, 13.4, 2.6), 15), '15_toilet': ((32.2, 19.0, 5.6), (32.5, 24, 2.0), 17), '16_passage': ((46.6, -3.4, 5.4), (20, -2.4, 0.4), 25), '17_corridor': ((32.0, 3.6, 5.6), (32.6, 18, 3.6), 17), '11_void': ((15.2, 13.6, 5.4), (20.6, 9.6, 3.0), 16), '12_parking': ((57.4, 11.0, 6.4), (42, 19.6, 2.6), 24), '13_garden': ((-1.6, 1.2, 5.6), (-9.8, 18, 2.6), 20), '2_workstation': ((8.8, 5.8, 5.5), (3.4, 12.4, 3.7), 20), '3_hall': ((12.9, 11.6, 5.6), (4.2, 3.4, 2.3), 19), '4_bedroom': ((12.6, 22.4, 5.6), (4.2, 15.4, 2.2), 18), '5_washroom': ((14.8, 17.75, 5.6), (18.1, 21.9, 2.8), 16), '6_plan': ((21.5, 11, 110), (21.5, 11, 0), 50), '7_wardrobe': ((1.0, 15.0, 5.7), (9.4, 23.4, 3.0), 18)}
for n, (p, t, l) in CAMS.items():
    c = bpy.data.cameras.new(n); c.lens = l; c.clip_start = .02; o = bpy.data.objects.new(n, c); o.location = Vector(p)*F; cur.objects.link(o)
    o.rotation_euler = (0, 0, 0) if 'plan' in n else (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
sc.camera = bpy.data.objects['1_overview']
w = sc.world or bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.82, .88, .95, 1); bg.inputs[1].default_value = .6
sc.unit_settings.system = 'IMPERIAL'
