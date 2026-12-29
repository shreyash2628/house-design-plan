from mathutils import Matrix
# Rest of the property, run by build_room.py with the same helpers and units (feet).
# P_* = parents' 1BHK, O_* = everything outdoors. x runs south to north (garden to road), y runs east to west.
XB, XK, XC, XH, XE = 20.2, 30.2, 34.2, 34.7, 44.7; XP, XL = 26.9, 27.23; XW = XK+.33   # draft 2: washroom end, lobby start, bedroom wall seen from the parking
#  # bedroom left, bedroom right, corridor right, hall left, hall right
def noisy(base, s, beta, seed, n=1024, fine=.03):
    q = np.random.default_rng(seed); return (hexc(base)*(1+s*noise(n, n, beta, seed)[..., None]+fine*q.normal(size=(n, n, 1)))).astype(np.float32)
finish('grass', noisy('#6f8a4b', .13, .8, 31, fine=.12), 5*F, 1); finish('asphalt', noisy('#77787a', .05, .9, 32, fine=.09), 6*F, .95)
finish('cement', noisy('#b9b5ac', .035, 1.0, 35, fine=.06), 7*F, .93); mat('joint', '#8a867d', .95); mat('nbsand', '#dcc6a4', .92); mat('nbclay', '#b4674a', .9); mat('nbgrey', '#b4c0c2', .92); mat('nbwhite', '#eceae4', .9); mat('nbglass', '#2a3a42', .12, .2); mat('nbcut', '#8d978f', .95)
finish('paver', tiled(1024, 2, 2, '#bdb3a3', '#8f8576', '#8d8578', 300, .35, 5), 4*F, .85); finish('concrete', noisy('#c9c4ba', .03, 1.2, 33), 6*F, .9)
mat('fence', '#e3b341', .6); mat('car', '#33453a', .22, .25); mat('carglass', '#12181b', .06); mat('tyre', '#1b1b1c', .9); mat('bark', '#6b5442', .95); mat('leaf2', '#6b8f4a', .7); mat('steel', '#c8cbce', .3, 1); mat('redlamp', '#a32420', .2)
finish('concrete', noisy('#c9c4ba', .03, 1.2, 33), 6*F, .9)
def place(obs, x, y, rz=0):
    """things drawn around the origin, moved to x, y and turned"""
    bpy.context.view_layer.update(); M = Matrix.Translation((x*F, y*F, 0)) @ Matrix.Rotation(math.radians(rz), 4, 'Z')
    for o in obs: o.matrix_world = M @ o.matrix_world
class at:
    def __init__(s, x, y, rz=0): s.p = (x, y, rz)
    def __enter__(s): s.old = set(cur.objects)
    def __exit__(s, *a): place([o for o in cur.objects if o not in s.old], *s.p)
def leaves(name, pts, size, m, seed):
    q = np.random.default_rng(seed); n = len(pts); d = q.normal(size=(n, 3)); d[:, 2] = np.abs(d[:, 2])*.5; d /= np.linalg.norm(d, axis=1)[:, None]; e = np.cross(d, q.normal(size=(n, 3))); e /= np.linalg.norm(e, axis=1)[:, None]; s = size*q.uniform(.7, 1.3, (n, 1))
    p = np.asarray(pts); V4 = np.stack([p, p+d*s*.5+e*s*.24, p+d*s, p+d*s*.5-e*s*.24], 1).reshape(-1, 3)*F; ob = mk(name, V4.tolist(), [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)], [(0, 0), (1, 0), (1, 1), (0, 1)]*n, m); ob['nolm'] = 1; return ob
def tree(x, y, h, r, seed):
    q = np.random.default_rng(seed); tube('Tree trunk', (x, y, -.1), (x+.15, y, h*.55), .2, 'bark'); C = []
    for k in range(7):
        a = k*2.4; c = np.array((x+r*.55*math.cos(a), y+r*.55*math.sin(a), h*(.62+.06*(k % 4)))); tube('Tree branch', (x+.1, y, h*.42), tuple(c), .07, 'bark', 6); C.append(c)
    P = np.concatenate([c+(lambda v: v/np.linalg.norm(v, axis=1)[:, None]*r*.6*q.uniform(.55, 1, (260, 1)))(q.normal(size=(260, 3))) for c in C]); leaves('Tree leaves', P, .62, 'leaf', seed); leaves('Tree leaves', P[::3]+.1, .55, 'leaf2', seed+1)
def bush(x0, x1, y0, y1, z0, z1, n, seed, size=.4):
    q = np.random.default_rng(seed); P = q.uniform((x0, y0, z0), (x1, y1, z1), (n, 3)); leaves('Hedge', P, size, 'leaf', seed); leaves('Hedge', P[::3], size, 'leaf2', seed+1)
def chair(m='cream'):   # dining chair at the origin, facing +y
    boxes('Dining chair legs', [(a, a+.12, b, b+.12, 0, 1.45) for a in (-.72, .6) for b in (-.7, .58)]+[(-.6, -.48, -.7, -.6, 1.4, 2.6), (.48, .6, -.7, -.6, 1.4, 2.6)], 'walnut', bev=.02); soft('Dining chair seat', -.78, .78, -.75, .78, 1.38, 1.68, m, .35); soft('Dining chair back', -.75, .75, -.8, -.58, 2.1, 3.1, m, .35)
def bar(a, b, r=.05):   # grab bar standing off the wall
    tube('Grab bar', a, b, r, 'steel')
def doorframe(n, axis, t0, t1, a, b): boxes(n, [((t0, t1, u, v) if axis == 'y' else (u, v, t0, t1))+z for u, v, z in ((a, a+.1, (0, 7)), (b-.1, b, (0, 7)), (a, b, (6.9, 7.03)))], 'walnut')

# ================= 1BHK SHELL =================
group('P_SHELL')
boxes('1BHK floor', [(19.7, XC+.25, -.5, 10.5, -.3, 0), (XK+.15, XC+.25, 10.5, 21.76, -.3, 0), (XC+.25, 45.2, -.5, 14.75, -.3, 0), (19.72, XK+.15, 13.84, 26.5, -.3, 0)], 'floor')
boxes('1BHK wet floor', [(19.72, XK+.15, 10.5, 13.84, -.3, -.02), (XK+.15, XC+.25, 21.76, 26.5, -.3, -.02)], 'tilef')
group('P_WALLS')
def frosted(*n):
    for k in n: bpy.data.objects[k+' glass'].data.materials[0] = MAT['frost'][0]
PD = (41, 44.2, 0, 7); HD = (9.5, 12.5, 0, 7); BD = (15.3, 18.1, 0, 7); SD = (10.9, 13.4, 0, 7); TD = (31.2, 33.6, 0, 7)
wall('East wall', 'x', -.5, 0, 19.72, 45.2, 'wall', [(23.2, 26.6, 3.4, 7), (35.5, 39.3, 3.4, 7), PD]); window('Kitchen window', 'x', -.5, 0, 23.2, 26.6, 3.4, 7); window('Hall side window', 'x', -.5, 0, 35.5, 39.3, 3.4, 7)   # hall window beside the main door; size assumed
wall('Kitchen side wall', 'y', 19.72, XB, 0, 16.8, 'wall', [(8.0, 10.0, 8.72, 9.35), (11.2, 13.1, 6.6, 7.9)]); window('Kitchen vent', 'y', 19.72, XB, 8.0, 10.0, 8.72, 9.35); window('Bath vent', 'y', 19.72, XB, 11.2, 13.1, 6.6, 7.9)   # both vents open to the main void now that the small one is part of the bathroom
wall('Bedroom side wall', 'y', 20.18, XB+.02, 14, 26, 'wall'); wall('Window wall return', 'y', 19.72, 20.2, 25.5, 26.5, 'wall')
wall('Kitchen west wall', 'x', 10.33, 10.67, XB, XK+.33, 'wall')
wall('Bedroom east wall', 'x', 13.67, 14, XB, XK+.33, 'wall'); wall('Corridor wall', 'y', XK, XK+.33, 10.67, 13.67, 'wall', [SD]); wall('Corridor wall', 'y', XK, XK+.33, 14, 26, 'wall', [BD])
wall('Hall inner wall', 'y', XC, XH, 0, 26, 'wall', [HD]); wall('Toilet front wall', 'x', 21.6, 21.93, XK+.33, XC, 'wall', [TD])
wall('Hall west wall', 'x', 14.5, 15, XH, 45.2, 'wall'); box('Parking back lining', XH, 35.2, 15, 26, -.8, H, 'wall'); wall('Hall road wall', 'y', XE, 45.2, 0, 14.5, 'wall', [(5.0, 10.0, 3, 7)]); window('Hall road window', 'y', XE, 45.2, 5.0, 10.0, 3, 7)
# the bedroom is 12 ft deep: its window wall stands 1 ft further out than the 1RK and the parking
wall('West wall', 'x', 26, 26.5, 20.2, 35.2, 'wall', [(22.6, 27.4, 3, 7), (31.6, 33.2, 6.8, 8.2)]); wall('Parking side wall', 'x', 25, 25.5, 35.2, 45.2, 'wall'); window('Parents window', 'x', 26, 26.5, 22.6, 27.4, 3, 7); window('Toilet vent', 'x', 26, 26.5, 31.6, 33.2, 6.8, 8.2)
for n, ax, a, b, d in (('1BHK main door frame', 'x', -.5, .06, PD), ('Bedroom door frame', 'y', XK-.05, XK+.38, BD), ('Bath door frame', 'y', XK-.05, XK+.38, SD), ('Toilet door frame', 'x', 21.55, 21.98, TD)): doorframe(n, ax, a, b, *d[:2])
skirt([(XH, XH+.05, 0, 9.5), (XH, XH+.05, 12.5, 14.5), (XE-.05, XE, 0, 14.5), (XH, XE, 14.45, 14.5), (XH, 41, 0, .05), (XC-.05, XC, 2.5, 9.5), (XC-.05, XC, 12.5, 21.6), (XK+.33, XK+.38, 13.4, 15.3), (XK+.33, XK+.38, 18.1, 21.6), (XB, XK, 25.95, 26), (XB, XB+.05, 16.05, 26), (XK-.05, XK, 18.1, 26), (22.2, XK+.33, 10.28, 10.33)])
boxes('Window sills', [(22.5, 27.5, 25.75, 26.05, 2.92, 3), (XE-.25, XE+.05, 4.9, 10.1, 2.92, 3)], 'stone')
frosted('Kitchen vent', 'Bath vent', 'Toilet vent')
T0 = .04
wall('Bath tiles', 'x', 10.67, 10.67+T0, XB, XK, 'tilebw'); wall('Bath tiles', 'x', 13.67-T0, 13.67, XB, XK, 'tilebw'); wall('Bath tiles', 'y', XK-T0, XK, 10.67, 13.67, 'tilebw', [SD]); wall('Bath tiles end', 'y', XB, XB+T0, 10.67, 13.67, 'tilebw', [(11.2, 13.1, 6.6, 7.9)])
for o in [q for q in cur.objects if q.name.startswith('Bath tiles')]:   # joints start at the corners: five whole 2 x 4 ft tiles along the room, an equal pair across it
    M = o.data; U = M.uv_layers[0].data
    for p in M.polygons:
        for l in p.loop_indices: w = M.vertices[M.loops[l].vertex_index].co+o.location; U[l].uv = ((w.x/F-XB if abs(p.normal.y) > .5 else w.y/F-12.17)/8, w.z/F/8)
wall('Toilet tiles', 'y', XK+.33, XK+.33+T0, 21.93, 26, 'tilew'); wall('Toilet tiles', 'y', XC-T0, XC, 21.93, 26, 'tilew'); wall('Toilet tiles', 'x', 21.93, 21.93+T0, XK+.33, XC, 'tilew', [TD]); wall('Toilet tiles end', 'x', 26-T0, 26, XK+.33, XC, 'tileg', [(31.6, 33.2, 6.8, 8.2)])
group('P_CEIL'); boxes('1BHK slab', [(20.2, 45.2, -.5, 25.5, H, H+.3), (19.72, 35.2, 25.5, 26.5, H, H+.3)], 'ceiling')
for x0, x1, y0, y1 in ((XH, XE, 0, 14.5), (XB, XK, 14, 26)):
    e = 1.1; Z = (9.05, H); boxes('False ceiling', [(x0, x1, y0, y0+e)+Z, (x0, x1, y1-e, y1)+Z, (x0, x0+e, y0+e, y1-e)+Z, (x1-e, x1, y0+e, y1-e)+Z], 'ceiling'); boxes('Cove light', [(x0+e, x1-e, y0+e, y0+e+.05, 9.32, 9.38), (x0+e, x1-e, y1-e-.05, y1-e, 9.32, 9.38)], 'led')
fan(39.7, 7.4, 'DOOR_PFANHALL'); fan(25.6, 20.4, 'DOOR_PFANBED'); fan(26.6, 5.4, 'DOOR_PFANKIT')
for x, y in ((37, 3), (42.5, 3), (37, 12.5), (42.5, 12.5), (22, 17), (28.5, 17), (22, 24), (28.5, 24), (23.5, 2.6), (28.4, 2.6), (32.5, 6), (32.4, 12.5), (32.4, 16.3), (32.4, 20.0), (21.8, 12.2), (25.4, 12.2), (28.8, 12.2), (32.4, 23.9)): cyl('Downlight', x, y, .22, H-.04, H-.01, 'glow', 20)

# ================= PARENTS' HALL =================
group('P_HALL')
box('Hall rug', 35.2, 40.6, 2.5, 7.6, 0, .06, 'rug', .03)
# sofa on the main-door wall, in the style of a chunky ivory velvet sectional: lounger on the inner side, ribbed seat, walnut box as the arm. 6 ft wide, 6.1 ft lounger
SX, SM, SE = 34.8, 37.5, 40.85
boxes('Sofa base', [(SX, SM, .06, 6.1, .25, .74), (SM, SE, .06, 2.73, .25, .74)], 'cream', bev=.05)
box('Sofa back frame', SX, SE, .06, .5, .25, 2.05, 'cream', .09); box('Sofa arm', SX, SX+.42, .06, 2.73, .25, 1.8, 'cream', .09)
box('Lounger cushion back', SX+.42, SM-.01, .48, 2.76, .72, 1.36, 'cream', .12); box('Lounger cushion', SX+.02, SM-.01, 2.74, 6.08, .72, 1.36, 'cream', .15)
for i in range(7): box('Seat rib', SM+.01+i*.386, SM+.01+(i+1)*.386, .48, 2.74, .72, 1.36, 'cream', .09)
for x0, x1 in ((SX+.42, SM), (SM, 40.2)): box('Sofa back cushion', x0+.01, x1-.01, .45, 1.12, 1.3, 2.5, 'cream', .2)
box('Sofa wooden box', 40.21, SE, .5, 2.73, .74, 1.95, 'walnut', .02); boxes('Sofa feet', [(x, x+.5, y, y+.3, 0, .26) for x, y in ((34.95, .2), (34.95, 5.6), (36.85, 5.6), (36.9, 2.3), (40.2, .2), (40.2, 2.3))], 'black', bev=.02)
sim('Cushion', 'square', 'sofa', (36.0, 1.45, 1.92), (68, 0, 194)); sim('Cushion', 'square', 'mustard', (39.5, 1.42, 1.92), (68, 0, 168))
lathe('Round table', 39.0, 4.8, [(0, .06), (.62, .06), (.62, .95), (.95, .98), (1.0, 1.02), (1.0, 1.2), (.97, 1.24), (0, 1.24)], 'concrete', 48); lathe('Table bowl', 39.25, 4.65, [(0, 1.25), (.13, 1.25), (.3, 1.42), (.28, 1.43), (.12, 1.28), (0, 1.28)], 'brass', 28)
asset('modern_arm_chair_01', 42.45, 9.1, 0, -120, .95); sim('Chair cushion', 'square', 'terra', (42.96, 8.8, 2.15), (62, 0, -120), (.9, .9, .8))
asset('side_table_01', 43.7, 11.8, 0, 0, .8); asset('potted_plant_02', 44.0, 13.75, 0, 0, .9, [('', .3)], nolm=True)
TM, TW = 39.7, 14.5   # the TV wall is the west wall, shared with the parking
box('TV wall panel', TM-3.7, TM+3.7, TW-.08, TW, 0, 7.4, 'walnut'); boxes('TV wall flutes', [(TM+s+i*.2, TM+s+i*.2+.12, TW-.16, TW-.08, 1.8, 7.4) for s in (-3.7, 2.3) for i in range(7)], 'walnut', bev=.02)
box('TV unit', TM-3.6, TM+3.6, TW-1.4, TW-.08, .55, 1.7, 'lam', .02); box('TV unit top', TM-3.65, TM+3.65, TW-1.45, TW-.08, 1.7, 1.78, 'stone', .01); boxes('TV unit gaps', [(TM-3.6+k*1.8-.01, TM-3.6+k*1.8+.01, TW-1.41, TW-1.4, .55, 1.7) for k in (1, 2, 3)], 'black')
screen('55 in TV', TM, TW-.24, 4.1, 4.0, 2.25, 'tvpic', -90); box('Soundbar', TM-1.4, TM+1.4, TW-.8, TW-.5, 1.78, 1.98, 'black', .04); box('TV glow', TM-2.1, TM+2.1, TW-.12, TW-.09, 1.85, 1.9, 'led')
asset('ceramic_vase_03', TM+2.8, TW-.7, 1.78, 0, .9); books(TM-3.2, TM-2.4, TW-.95, TW-.35, 1.78, 'x', 5)
frame('Art 1', XH+.03, 5.0, 5.4, 2.0, 2.7, 'art1', 0); frame('Art 2', XH+.03, 7.7, 5.4, 1.7, 2.4, 'art2', 0)
curtain('Road curtain', 'y', XE-.2, 3.95, 5.1, .1, 7.7, 'linen'); curtain('Road curtain', 'y', XE-.2, 9.9, 11.05, .1, 7.7, 'linen'); tube('Curtain rod', (XE-.2, 3.8, 7.75), (XE-.2, 11.2, 7.75), .05, 'brass')
box('Side window blind roll', 35.3, 39.5, .02, .27, 7.02, 7.27, 'cream', .08); box('Side window blind', 35.4, 39.4, .1, .125, 6.2, 7.1, 'linen'); box('Side window blind bar', 35.4, 39.4, .08, .145, 6.14, 6.21, 'oak', .01); box('Side window sill', 35.35, 39.45, -.1, .16, 3.33, 3.41, 'stone', .01)
box('Hall AC', 38.6, 41.6, 13.8, 14.5, 7.6, 8.5, 'white', .06)

# ================= KITCHEN AND DINING =================
group('P_KIT'); KZ = 2.75
boxes('Kitchen base', [(XB, XK, .02, 1.95, .35, KZ-.12), (XB, XB+1.95, 1.95, 7.4, .35, KZ-.12)], 'sofa' if 0 else 'green'); boxes('Kitchen plinth', [(XB, XK, .02, 1.75, 0, .35), (XB, XB+1.75, 1.75, 7.4, 0, .35)], 'black')
boxes('Kitchen counter', [(XB, XK+.05, 0, 2.08, KZ-.12, KZ), (XB, XB+2.08, 2.08, 7.45, KZ-.12, KZ)], 'stone', bev=.012)
boxes('Kitchen splashback', [(XB, 23.2, .0, .03, KZ, 5.2), (23.2, 26.6, 0, .03, KZ, 3.4), (26.6, XK, 0, .03, KZ, 5.2), (XB, XB+.03, 0, 7.45, KZ, 5.2)], 'tileg')
for i in range(4): a = 22.3+i*1.96; box('Kitchen front', a, a+1.92, 1.95, 2.02, .42, KZ-.18, 'green', .012); tube('Kitchen handle', (a+.55, 2.07, KZ-.42), (a+1.37, 2.07, KZ-.42), .025, 'brass', 8)
for i in range(3): a = 2.1+i*1.76; box('Kitchen front', XB+1.95, XB+2.02, a, a+1.72, .42, KZ-.18, 'green', .012); tube('Kitchen handle', (XB+2.07, a+.4, KZ-.42), (XB+2.07, a+1.16, KZ-.42), .025, 'brass', 8)
boxes('Kitchen upper', [(XB, 23.0, .02, 1.15, 5.2, 8.6), (26.8, 27.35, .02, 1.15, 5.2, 8.6), (29.45, XK, .02, 1.15, 5.2, 8.6), (XB, XB+1.15, 1.15, 7.45, 5.2, 8.6)], 'lam', bev=.01); boxes('Kitchen upper gaps', [(XB+1.15, XB+1.16, 1.2+k*1.56-.01, 1.2+k*1.56+.01, 5.2, 8.6) for k in range(1, 4)], 'black'); boxes('Under cabinet light', [(XB+.2, 22.9, .5, .6, 5.17, 5.2), (XB+.5, XB+.6, 1.3, 7.3, 5.17, 5.2)], 'led')
box('Steel sink', 24.0, 25.8, .4, 1.65, KZ-.01, KZ+.02, 'steel', .01); box('Sink bowl', 24.12, 25.68, .5, 1.55, KZ+.02, KZ+.025, 'metal'); tube('Kitchen tap', (24.9, .28, KZ), (24.9, .28, KZ+1.1), .045, 'brass'); tube('Kitchen tap', (24.9, .28, KZ+1.08), (24.9, .95, KZ+1.0), .04, 'brass')
box('Gas hob', 27.35, 29.45, .35, 1.7, KZ, KZ+.05, 'black', .01)
for x in (27.9, 28.9): cyl('Burner', x, 1.05, .28, KZ+.05, KZ+.11, 'metal', 24); boxes('Pan support', [(x-.4, x+.4, 1.02, 1.08, KZ+.11, KZ+.16), (x-.03, x+.03, .65, 1.45, KZ+.11, KZ+.16)], 'black')
lathe('Steel pot', 27.9, 1.05, [(0, KZ+.16), (.42, KZ+.16), (.42, KZ+.7), (.46, KZ+.72), (.3, KZ+.86), (0, KZ+.9)], 'steel', 32)
box('Chimney hood', 27.4, 29.4, .02, 1.5, 5.4, 5.65, 'black', .02); box('Chimney duct', 27.95, 28.85, .02, .85, 5.65, H, 'steel', .01)
box('Pantry unit', XB, XB+2.0, 7.85, 10.3, 0, 8.6, 'lam', .02); boxes('Pantry gaps', [(XB+2.0, XB+2.01, 9.07, 9.08, .3, 8.6), (XB+2.0, XB+2.01, 7.9, 10.25, 6.4, 6.42)], 'black'); [box('Pantry handle', XB+2.0, XB+2.06, y-.03, y+.03, 2.8, 4.6, 'brass') for y in (8.93, 9.22)]
FX = 24.8; box('Refrigerator', FX, FX+2.45, 7.95, 10.25, .1, 6.1, 'steel', .06); box('Fridge split', FX-.01, FX+2.46, 7.94, 7.95, 4.2, 4.23, 'black'); boxes('Fridge handles', [(FX+.3, FX+.38, 7.85, 7.94, 2.9, 4.05), (FX+.3, FX+.38, 7.85, 7.94, 4.4, 5.3)], 'metal', bev=.01)
frame('Art 2', 29.0, 10.3, 5.4, 1.5, 2.1, 'art2', -90)
for i, m in enumerate(('terra', 'paper', 'mustard')): cyl('Kitchen jar', XB+.6, 3.0+i*.5, .19, KZ, KZ+.55, m, 18); cyl('Jar lid', XB+.6, 3.0+i*.5, .2, KZ+.55, KZ+.62, 'walnut', 18)
box('Water purifier', XB+.03, XB+.85, 4.9, 5.8, 3.4, 4.9, 'white', .04); tube('Corridor hand rail', (XC-.18, 14.6, 2.9), (XC-.18, 16.9, 2.9), .06, 'walnut')

# ================= POOJA GHAR, on the east wall so you face east while praying =================
group('P_POOJA'); QA, QB, QC, QY = 30.45, 34.15, 32.3, 1.15
def facing(o, x, y, z): o.rotation_euler = (math.pi/2, 0, 0); o.location = (x*F, y*F, z*F); return o   # turn a flat round thing to face the room (+y)
box('Pooja plinth', QA, QB, .02, 2.45, 0, .28, 'stone', .02); box('Pooja cabinet', QA+.05, QB-.05, .02, 2.15, .28, 1.68, 'walnut')
for k in range(2): a = QA+.1+k*1.76; box('Pooja drawer', a, a+1.72, 2.15, 2.21, .36, 1.6, 'lam', .012); tube('Pooja handle', (a+.55, 2.27, 1.38), (a+1.17, 2.27, 1.38), .025, 'brass', 8)
box('Pooja platform', QA, QB, .02, 2.4, 1.68, 1.86, 'stone', .025); boxes('Pooja steps', [(30.95, 33.65, .05, 1.2, 1.86, 2.24), (31.4, 33.2, .05, .72, 2.24, 2.62)], 'stone', bev=.02)
box('Pooja back', QA, QB, .02, .06, 1.86, 7.2, 'stone'); box('Pooja side panel', QA, QA+.09, .02, 2.35, 1.86, 7.2, 'walnut')
facing(cyl('Pooja halo', 0, 0, 1.08, -.03, .03, 'led', 64), QC, .13, 4.75); facing(cyl('Pooja disc', 0, 0, .98, -.05, .05, 'walnut', 64), QC, .2, 4.75)
def om(x, y, z, h, m):   # the Om sign as a solid brass letter, h feet tall
    c = bpy.data.curves.new('om', 'FONT'); c.font = bpy.data.fonts.load('C:/Windows/Fonts/Nirmala.ttc', check_existing=True); c.body = chr(0x950); c.extrude = .03; c.resolution_u = 6; t = bpy.data.objects.new('om', c); cur.objects.link(t); bpy.context.view_layer.update()
    me = t.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = np.array([q.co[:] for q in me.vertices]); f = [tuple(p.vertices) for p in me.polygons]; t.to_mesh_clear(); bpy.data.objects.remove(t); bpy.data.curves.remove(c)
    lo, hi = v.min(0), v.max(0); k = h*F/(hi[1]-lo[1]); v = v-(lo+hi)/2; P = [(-a*k, d, b*k) for a, b, d in v]
    return mk('Om sign', P, f, [(0, 0)]*sum(map(len, f)), m, (x*F, y*F, z*F))
om(QC, .3, 4.75, 1.15, 'brass')
for x in (QA+.3, QB-.22): lathe('Pooja pillar', x, 2.1, [(0, 1.86), (.2, 1.86), (.2, 2.1), (.13, 2.16), (.11, 2.5), (.13, 3.2), (.16, 3.6), (.1, 3.72), (.1, 5.6), (.17, 5.72), (.12, 5.84), (.2, 6.1), (.2, 6.3), (0, 6.3)], 'walnut', 20)
def arch(x0, x1, y0, y1, zs, za, zt, n, lobes, m):   # board with a scalloped arch cut out of it
    U = [i/n for i in range(n+1)]; c = [(x0+(x1-x0)*u, zs+(za-zs)*math.sin(math.pi*u)**.62+.14*abs(math.sin(math.pi*lobes*u))) for u in U]; vs, fs, uv = [], [], []; t = MAT[m][1]
    for y in (y1, y0): vs += [(x*F, y*F, z*F) for x, z in c]+[(x*F, y*F, zt*F) for x, z in c]
    q = n+1
    for i in range(n): fs += [(i+1, i, q+i, q+i+1), (2*q+i, 2*q+i+1, 3*q+i+1, 3*q+i), (i, i+1, 2*q+i+1, 2*q+i)]
    for f in fs: uv += [((vs[k][2])/t, (vs[k][0]+vs[k][1])/t) for k in f]
    return mk('Pooja arch', vs, fs, uv, m)
arch(QA+.42, QB-.34, 2.02, 2.16, 5.4, 6.42, 7.2, 98, 7, 'walnut'); boxes('Pooja arch ends', [(QA, QA+.42, 2.02, 2.16, 6.2, 7.2), (QB-.34, QB, 2.02, 2.16, 6.2, 7.2)], 'walnut')
boxes('Pooja cornice', [(QA-.05, QB, .02, 2.42, 7.2, 7.36)], 'walnut', bev=.02); boxes('Pooja cornice top', [(QA+.15, QB-.15, .02, 2.2, 7.36, 7.5), (QC-1.25, QC+1.25, .1, 2.1, 7.5, 7.62)], 'stone', bev=.02)
def spire(x, y, z, r, h): lathe('Pooja dome', x, y, [(0, z), (r*.92, z), (r, z+h*.1), (r*.97, z+h*.26), (r*.84, z+h*.46), (r*.6, z+h*.65), (r*.32, z+h*.79), (r*.34, z+h*.83), (0, z+h*.84)], 'stone', 32); lathe('Dome kalash', x, y, [(0, z+h*.83), (r*.2, z+h*.84), (r*.1, z+h*.87), (r*.19, z+h*.91), (r*.06, z+h*.95), (0, z+h)], 'brass', 18)
spire(QC, QY, 7.62, .88, 1.6); [spire(x, QY, 7.5, .36, .8) for x in (QA+.55, QB-.55)]
box('Pooja light', QA+.5, QB-.5, 1.86, 1.94, 7.1, 7.16, 'led')
for x in (31.35, 33.25): tube('Bell cord', (x, 1.6, 5.95), (x, 1.6, 7.2), .015, 'brass', 6); lathe('Pooja bell', x, 1.6, [(0, 5.95), (.07, 5.95), (.12, 5.82), (.15, 5.62), (.23, 5.48), (.21, 5.48), (0, 5.6)], 'brass', 20); soft('Bell clapper', x-.04, x+.04, 1.56, 1.64, 5.4, 5.5, 'brass', 1, nu=8, nv=6)
for i in range(37):   # marigold garland under the cornice, in four swags
    u = i/36; x = QA+.2+(QB-QA-.4)*u; z = 7.12-.34*abs(math.sin(math.pi*4*u)); d = .085; soft('Marigold', x-d, x+d, 2.18, 2.18+2*d, z-d, z+d, 'mustard' if i % 3 else 'terra', 1, nu=8, nv=6)
for x in (31.05, 33.55): lathe('Samai lamp', x, 1.75, [(0, 1.86), (.26, 1.86), (.24, 1.92), (.06, 2.0), (.05, 2.35), (.1, 2.42), (.05, 2.5), (.05, 2.85), (.08, 2.9), (.24, 2.98), (.25, 3.03), (.05, 3.0), (.04, 3.12), (.07, 3.2), (0, 3.32)], 'brass', 24); [soft('Lamp flame', x+a-.03, x+a+.03, 1.92, 1.98, 3.03, 3.17, 'glow', 1, nu=8, nv=6) for a in (-.12, .12)]
lathe('Kalash', QC, .4, [(0, 2.62), (.13, 2.62), (.26, 2.78), (.27, 2.9), (.14, 3.04), (.2, 3.12), (0, 3.1)], 'brass', 28); soft('Coconut', QC-.14, QC+.14, .26, .54, 3.08, 3.44, 'walnut', 1, nu=14, nv=10); leaves('Mango leaves', [(QC+.1*math.cos(a*.9), .4+.1*math.sin(a*.9), 3.08) for a in range(7)], .3, 'leaf', 5)
lathe('Pooja thali', QC, 1.75, [(0, 1.87), (.4, 1.87), (.46, 1.95), (.44, 1.95), (.38, 1.89), (0, 1.89)], 'brass', 32); [soft('Flower', QC+a-.07, QC+a+.07, 1.75+b-.07, 1.75+b+.07, 1.89, 2.01, m, 1, nu=8, nv=6) for a, b, m in ((-.2, .1, 'terra'), (.2, .08, 'mustard'), (.02, .24, 'mustard'), (-.08, -.2, 'terra'))]; lathe('Diya', QC, 1.75, [(0, 1.89), (.1, 1.9), (.15, 1.99), (.13, 1.99), (0, 1.94)], 'brass', 18); soft('Diya flame', QC-.03, QC+.03, 1.72, 1.78, 1.97, 2.12, 'glow', 1, nu=8, nv=6)
box('Pooja mat', 31.1, 33.5, 2.95, 4.75, 0, .05, 'terra', .02)

# ================= PARENTS' BEDROOM =================
group('P_BED'); by = 23.4; BX0 = XB   # the long side of the bed touches the window wall
box('Parents headboard', XB, XB+.25, by-3.1, by+2.6, .3, 4.1, 'oak', .03); boxes('Headboard pads', [(XB+.25, XB+.42, by-3.0+i*1.4+.02, by-3.0+(i+1)*1.4-.02, 1.7, 3.9) for i in range(4)], 'terra', bev=.06)
box('Bed frame', XB+.4, XB+6.95, by-2.6, by+2.6, .35, 1.15, 'oak', .05); box('Mattress', XB+.4, XB+6.8, by-2.5, by+2.5, 1.1, 1.95, 'linen', .13); boxes('Bed feet', [(XB+a, XB+a+.2, b, b+.2, 0, .4) for a in (.7, 6.5) for b in (by-2.4, by+2.2)], 'walnut')
S = (1, .84, 1); dy = by-20*.84
sim('Duvet', 'duvet', 'linen', (XB+.1, dy, .12), sc=S, thick=.09); sim('Duvet fold', 'duvet', 'sofa', (XB+.1, dy, .22), sc=S, sel=lambda c: (c[:, 0] > 4.6) & (c[:, 0] < 6.4), thick=.06)
for k, y in enumerate((by-1.25, by+1.25)): sim('Pillow', 'pillow', 'linen', (XB+1.1, y, 2.47), (44, 0, 90), (.98, 1, .92)); sim('Pillow front', 'pillow', 'cream', (XB+1.65, y+.05, 2.36), (32, 0, 90), (.9, .95, .85))
T1, T2 = 19.15, 20.2   # bedside table with a drawer that slides out
boxes('Bedside table', [(XB+.05, XB+1.45, T1, T2, 1.85, 1.95), (XB+.05, XB+1.45, T1, T2, .6, 1.2), (XB+.05, XB+1.45, T1, T1+.05, 1.2, 1.85), (XB+.05, XB+1.45, T2-.05, T2, 1.2, 1.85), (XB+.05, XB+.1, T1, T2, 1.2, 1.85)], 'oak'); tablelamp(XB+.6, 19.5, 1.95); cyl('Water jug', XB+.55, 19.98, .13, 1.95, 2.5, 'glass', 18)
# wardrobe: the middle part is hollow, its shutter slides over the left one
WA, WB = XB+2.067, XB+4.134; box('Wardrobe plinth', XB, 26.4, 14, 15.8, 0, .25, 'oak')
boxes('Parents wardrobe', [(XB, WA, 14, 15.95, .25, 9.0), (WB, 26.4, 14, 15.95, .25, 9.0), (WA, WB, 14, 15.95, 7.03, 9.0), (WA, WB, 14, 14.08, .25, 7.03), (WA, WB, 14, 15.95, .25, .33), (WA, WB, 14.08, 15.8, 1.9, 1.97), (WA, WB, 14.08, 15.8, 6.1, 6.17)], 'oak')
tube('Wardrobe rail', (WA, 15.0, 5.8), (WB, 15.0, 5.8), .04, 'steel'); box('Wardrobe light', WA+.05, WB-.05, 15.7, 15.75, 6.05, 6.1, 'led')
for i, (m, l) in enumerate((('linen', 2.5), ('terra', 3.1), ('sofa', 2.4), ('cream', 3.3), ('mustard', 2.7), ('graphcloth', 2.5), ('knit', 3.2))): x = WA+.24+i*.265; box('Hanging clothes', x-.07, x+.07, 14.3, 15.6, 5.62-l, 5.62, m, .06); tube('Hanger', (x, 15.0, 5.6), (x, 15.0, 5.84), .018, 'steel')
for j, (x, z, n) in enumerate(((WA+.12, .33, 5), (WA+1.1, .33, 4), (WA+.12, 6.17, 3), (WA+1.1, 6.17, 4))): [box('Folded clothes', x, x+.82, 14.5, 15.6, z+k*.17, z+.16+k*.17, ('linen', 'graphcloth', 'terra', 'cream', 'sofa')[(j+k) % 5], .05) for k in range(n)]
for i in range(3):
    a = XB+i*2.067; box('Wardrobe loft', a+.02, a+2.04, 15.95, 16.03, 7.05, 8.95, 'oak', .01)
    if i != 1: box('Wardrobe shutter', a+.02, a+2.04, 15.95, 16.03, .3, 7.0, 'mirror' if i == 2 else 'cream', .01); box('Wardrobe handle', a+.12, a+.18, 16.03, 16.075, 2.6, 4.2, 'brass')
# chest of drawers: the top drawer by the door side slides out
boxes('Chest of drawers', [(28.85, 30.15, 21.6, 25.2, .3, 1.94), (28.85, 30.15, 23.39, 25.2, 1.94, 2.8), (28.85, 30.15, 21.6, 23.39, 2.74, 2.8), (28.85, 30.15, 21.6, 21.65, 1.94, 2.74), (30.1, 30.15, 21.65, 23.39, 1.94, 2.74)], 'oak')
D6 = [(i, j) for i in range(2) for j in range(3) if (i, j) != (0, 2)]; boxes('Chest fronts', [(28.81, 28.85, 21.65+i*1.76, 23.37+i*1.76, .36+j*.8, 1.12+j*.8) for i, j in D6], 'cream', bev=.01); [cyl('Chest knob', 28.76, 22.5+i*1.76, .06, .72+j*.8, .8+j*.8, 'brass', 12) for i, j in D6]
asset('ceramic_vase_01', 29.5, 22.2, 2.8, 0, .7); books(29.2, 29.8, 24.0, 24.9, 2.8, 'y', 6); frame('Art 1', XK-.03, 23.4, 5.4, 1.9, 2.6, 'art1', 180)
box('Bedroom rug', 21.9, 26.9, 17.3, 20.3, 0, .05, 'rug', .02)
tube('Curtain rod', (21.3, 25.8, 7.22), (28.7, 25.8, 7.22), .045, 'brass'); box('Bedroom AC', XB, XB+.7, 19.6, 22.6, 7.6, 8.5, 'white', .06)
# loft cupboard on the shelf above the window, wall to wall: suitcases and blankets go here, so the wardrobe keeps the daily clothes
LY, LZ, LT = 24.4, 7.35, 9.05; boxes('Loft cupboard', [(XB, XK, LY+.04, 26, LZ, LZ+.08), (XB, XK, LY+.04, 26, LT-.05, LT)]+[(min(XB+i*2, XK-.05), min(XB+i*2, XK-.05)+.05, LY+.04, 26, LZ+.08, LT-.05) for i in range(6)], 'oak'); box('Loft light', XB+.3, XK-.3, LY+.16, LY+.21, LZ-.03, LZ, 'led')
for i, m in ((0, 'terra'), (3, 'graph')): a = XB+i*2+.2; box('Suitcase', a, a+1.6, 24.62, 25.85, LZ+.08, LZ+.86, m, .09); tube('Suitcase handle', (a+.5, 24.57, LZ+.47), (a+1.1, 24.57, LZ+.47), .035, 'black'); boxes('Suitcase strap', [(a+x, a+x+.09, 24.6, 25.87, LZ+.08, LZ+.875) for x in (.25, 1.26)], 'black')
box('Travel bag', XB+.35, XB+1.7, 24.7, 25.7, LZ+.88, LZ+1.42, 'graphcloth', .14)
for i, C3 in ((1, ('linen', 'mustard', 'cream', 'terra')), (4, ('cream', 'knit', 'linen'))): [box('Folded blanket', XB+i*2+.2, XB+i*2+1.8, 24.65, 25.8, LZ+.08+k*.33, LZ+.39+k*.33, m, .1) for k, m in enumerate(C3)]
for k in range(2): box('Storage box', XB+4.2+k*.82, XB+4.95+k*.82, 24.65, 25.7, LZ+.08, LZ+.95, 'cream' if k else 'linen', .03); box('Storage box lid', XB+4.18+k*.82, XB+4.97+k*.82, 24.63, 25.72, LZ+.95, LZ+1.03, 'oak', .01)
# switch board between the door and the drawers: three switches, the fan regulator and a covered 16 A socket with USB
SY, SZ = 19.0, 4.3; box('Switch board frame', XK-.035, XK, SY-.62, SY+.62, SZ-.21, SZ+.21, 'white', .012); box('Switch board plate', XK-.05, XK-.03, SY-.585, SY+.585, SZ-.175, SZ+.175, 'graph', .008)
box('Regulator base', XK-.06, XK-.045, SY-.17, SY+.05, SZ-.13, SZ+.13, 'white', .006)
box('Socket base', XK-.06, XK-.045, SY-.555, SY-.2, SZ-.13, SZ+.13, 'white', .006); boxes('Socket holes', [(XK-.064, XK-.058, SY-.345+y-r, SY-.345+y+r, SZ+z-r, SZ+z+r) for y, z, r in ((0, .065, .022), (-.055, -.03, .017), (.055, -.03, .017))]+[(XK-.064, XK-.058, SY-.49, SY-.465, SZ+z-.035, SZ+z+.035) for z in (-.06, .06)], 'black')
# moving parts: sliding shutter, two drawers, curtains, the three switches
group('DOOR_PBEDW'); a = WA; box('Sliding shutter', a+.02, a+2.04, 16.0, 16.08, .3, 7.0, 'cream', .01); box('Sliding shutter handle', a+.12, a+.18, 16.08, 16.18, 2.6, 4.2, 'brass')
def drawer(g, x0, x1, y0, y1, z0, z1, s, cl):   # open box with a cream front on the side s of x
    group(g); f = x1 if s > 0 else x0
    boxes('Drawer box', [(x0, x1, y0, y1, z0, z0+.04), (x0, x1, y0, y0+.04, z0, z1-.1), (x0, x1, y1-.04, y1, z0, z1-.1), ((x0, x0+.04) if s > 0 else (x1-.04, x1))+(y0, y1, z0, z1-.1)], 'oak'); box('Drawer front', *sorted((f, f+s*.04)), y0-.02, y1+.02, z0-.02, z1, 'cream', .01); q = f+s*.09; box('Drawer pull', q-.03, q+.03, (y0+y1)/2-.2, (y0+y1)/2+.2, z1-.22, z1-.17, 'brass')
    n = len(cl); w = (y1-y0-.12)/n; [box('Drawer clothes', x0+.1, x1-.1, y0+.07+i*w, y0+.04+(i+1)*w, z0+.04, z1-.18, m, .05) for i, m in enumerate(cl)]
drawer('DOOR_PBEDD', 28.85, 30.05, 21.68, 23.35, 1.97, 2.72, -1, ('linen', 'terra', 'graphcloth', 'cream')); drawer('DOOR_PBEDN', XB+.15, XB+1.45, T1+.07, T2-.07, 1.23, 1.82, 1, ('paper', 'green'))
group('DOOR_PBEDC1'); curtain('Parents curtain', 'x', 25.8, 21.5, 22.7, 2.72, 7.18, 'linen'); group('DOOR_PBEDC2'); curtain('Parents curtain', 'x', 25.8, 27.3, 28.5, 2.72, 7.18, 'linen')
group('DOOR_PBEDL'); boxes('Loft flap', [(XB+i*2+.02, XB+i*2+1.98, LY, LY+.04, LZ+.01, LT-.05) for i in range(5)], 'oak', bev=.008); [tube('Loft pull', (XB+i*2+.75, LY-.04, LZ+.12), (XB+i*2+1.25, LY-.04, LZ+.12), .025, 'brass', 8) for i in range(5)]
group('DOOR_PBEDK'); tube('Regulator knob', (XK-.115, SY-.06, SZ), (XK-.055, SY-.06, SZ), .075, 'white', 24); box('Regulator mark', XK-.12, XK-.112, SY-.066, SY-.054, SZ+.01, SZ+.065, 'black')
for i in range(3): y = SY+.16+i*.16; group('DOOR_PBEDS%d' % i); box('Switch rocker', XK-.075, XK-.045, y-.065, y+.065, SZ-.13, SZ+.13, 'white', .008)

# ================= BATHROOM (10 x 3 ft: dry end by the door, shower, washing machine at the far end) AND THE SEPARATE TOILET (3.7 x 4 ft), WASHBASIN OUTSIDE IT ON THE BEDROOM'S WALL =================
group('P_BATH'); YB = 13.67; YW = 10.71; Y2 = YB-.04   # graphite tiles, brushed steel fittings, walnut-look cabinet for the washing machine; no basin (it is in the corridor, outside the toilet)
def blk(n, *p, r=.04): [tube(n, a, b, r, 'metal') for a, b in zip(p, p[1:])]; [ball(n+' joint', *q, r, 'metal') for q in p[1:-1]]
# 1 x 1 ft anti-skid floor tiles, ten by three, all whole
box('Bath floor tiles', XB+.04, XK, YW, Y2, -.02, -.012, 'tilebf')
# rain shower, hand shower, bottle ledge, a low tap for the bucket
blk('Shower column', (25.05, YB-.14, 3.5), (25.05, YB-.14, 7.1), (25.05, 12.5, 7.1), (25.05, 12.5, 6.95)); cyl('Rain shower', 25.05, 12.5, .4, 6.9, 6.95, 'metal', 40); box('Shower mixer', 24.73, 25.37, YB-.24, Y2, 3.4, 3.56, 'metal', .03)
blk('Hand shower', (25.4, YB-.14, 4.9), (25.4, YB-.3, 5.35), r=.03); cyl('Hand shower head', 25.4, YB-.32, .14, 5.33, 5.4, 'metal', 24); blk('Hand shower hose', (25.4, YB-.14, 4.9), (25.45, YB-.14, 3.9), (25.25, YB-.14, 3.3), r=.018)
box('Bottle ledge', 25.75, 26.75, 13.3, Y2, 4.1, 4.15, 'metal', .01); [cyl('Bottle', 25.92+i*.21, 13.47, .075, 4.15, 4.15+h, m, 16) for i, (h, m) in enumerate(((.55, 'cream'), (.45, 'white'), (.6, 'terra')))]
blk('Bucket tap', (26.4, Y2, 2.0), (26.4, 13.2, 2.0), (26.4, 13.2, 1.85))
lathe('Bucket', 26.4, 13.12, [(0, 0), (.33, 0), (.43, 1.02), (.46, 1.02), (.46, 1.07), (.41, 1.07), (.31, .05), (0, .05)], 'cream', 32); lathe('Bucket water', 26.4, 13.12, [(0, .8), (.38, .8), (.38, .81), (0, .81)], 'glass', 24); lathe('Mug', 27.05, 13.38, [(0, 0), (.15, 0), (.19, .4), (.17, .4), (.13, .03), (0, .03)], 'cream', 20)
box('Shower seat', 24.4, 25.7, 10.73, 11.65, 1.5, 1.62, 'walnut', .02); boxes('Shower seat bracket', [(x, x+.08, 10.73, 11.45, 1.2, 1.5) for x in (24.6, 25.42)], 'metal')
blk('Grab bar', (25.85, YW, 2.8), (25.85, 10.86, 2.8), (26.8, 10.86, 2.8), (26.8, YW, 2.8), r=.05); blk('Grab bar', (27.3, Y2, 2.8), (27.3, YB-.19, 2.8), (28.4, YB-.19, 2.8), (28.4, Y2, 2.8), r=.05)
box('Water heater', 23.6, 25.4, YW, 11.6, 7.7, 8.65, 'white', .12); box('Water heater panel', 24.2, 24.8, 11.6, 11.61, 7.95, 8.15, 'black'); [tube('Heater pipe', (x, 10.8, 7.72), (x, 10.8, 7.3), .03, 'metal') for x in (24.3, 24.7)]
blk('Towel rail', (26.2, YW, 4.7), (26.2, 10.86, 4.7), (27.5, 10.86, 4.7), (27.5, YW, 4.7), r=.03); box('Towel', 26.35, 26.9, 10.79, 10.93, 3.0, 4.75, 'linen', .04); box('Hand towel', 27.0, 27.4, 10.8, 10.92, 3.6, 4.74, 'terra', .035)
box('Hook rail', 28.0, 29.6, YB-.08, Y2, 5.55, 5.75, 'walnut', .01); [blk('Hook', (28.2+i*.4, YB-.08, 5.65), (28.2+i*.4, YB-.24, 5.62), (28.2+i*.4, YB-.24, 5.72), r=.025) for i in range(4)]
box('Bath drain', 23.0, 23.12, 10.9, 13.4, -.02, -.005, 'metal'); boxes('Ceiling light strip', [(20.6, 29.8, y, y+.06, 9.3, 9.36) for y in (YW, Y2-.06)], 'led')
# washing machine: 60 x 60 x 85 cm front loader on a 4 in base, 9 cm free behind it for the hoses, inside a cabinet with two doors
WY = 12.17; box('Washer base', XB+.04, 22.6, 10.71, 13.63, -.02, .33, 'stone', .02); box('Washing machine', 20.5, 22.45, WY-.985, WY+.985, .36, 3.14, 'white', .04); box('Washer panel', 22.45, 22.47, WY-.93, WY+.93, 2.72, 3.06, 'metal'); box('Washer display', 22.47, 22.48, WY+.05, WY+.5, 2.82, 2.96, 'black')
for r, d, m in ((.68, .03, 'metal'), (.56, .07, 'carglass')): o = cyl('Washer door', 0, 0, r, 0, d, m, 40); o.rotation_euler = (0, math.pi/2, 0); o.location = (22.45*F, WY*F, 1.62*F)
o = cyl('Washer knob', 0, 0, .11, 0, .06, 'steel', 24); o.rotation_euler = (0, math.pi/2, 0); o.location = (22.47*F, (WY-.3)*F, 2.89*F)
# low cabinet just over the machine, its top is a folding counter; open shelf above
boxes('Washer cabinet', [(XB+.04, 22.62, YW, YW+.05, .33, 3.28), (XB+.04, 22.62, Y2-.05, Y2, .33, 3.28)], 'walnut'); box('Washer counter', XB+.04, 22.7, YW, Y2, 3.28, 3.38, 'walnut', .01)
box('Laundry shelf', XB+.04, 21.2, YW, Y2, 4.88, 4.96, 'walnut', .01); box('Shelf light', XB+.05, XB+.1, YW+.05, Y2-.05, 4.83, 4.87, 'led')
[box('Folded towel', 21.0-i*.02, 21.9+i*.01, 10.95, 11.75, 3.38+i*.15, 3.52+i*.15, m, .05) for i, m in enumerate(('graphcloth', 'linen', 'cream'))]
cyl('Detergent bottle', 20.75, 11.95, .16, 4.96, 5.63, 'terra', 20); cyl('Softener bottle', 20.75, 12.32, .14, 4.96, 5.5, 'white', 20); box('Laundry basket', 20.35, 21.1, 12.6, 13.5, 4.96, 5.55, 'cream', .06)
asset('potted_plant_04', 20.72, 11.2, 4.96, 0, .6)
tube('Washer tap', (20.38, Y2-.05, 2.9), (20.38, YB-.3, 2.9), .05, 'metal'); tube('Washer hose', (20.38, YB-.3, 2.9), (20.38, YB-.4, 2.3), .035, 'metal'); box('Covered socket', 21.7, 22.05, 10.76, 10.85, 2.55, 2.9, 'white', .02)
boxes('Exhaust fan', [(XB+.0, XB+.08, 12.4, 13.05, 6.65, 6.73), (XB, XB+.08, 12.4, 13.05, 7.27, 7.35), (XB, XB+.08, 12.4, 12.48, 6.65, 7.35), (XB, XB+.08, 12.97, 13.05, 6.65, 7.35)]+[(XB+.02, XB+.06, 12.48, 12.97, 6.78+i*.1, 6.82+i*.1) for i in range(5)], 'white')
lathe('WC bowl', 32.36, 24.9, [(0, .55), (.35, .55), (.62, 1.1), (.7, 1.55), (.5, 1.55), (.42, 1.15), (0, 1.05)], 'ceramic', 36, 1, 1.2); lathe('WC seat', 32.36, 24.9, [(0, 1.55), (.72, 1.55), (.72, 1.63), (0, 1.65)], 'white', 36, 1, 1.2); box('WC foot', 31.95, 32.77, 24.5, 25.7, 0, 1.0, 'ceramic', .08); box('WC cistern', 31.65, 33.07, 25.45, 25.95, 1.5, 3.0, 'ceramic', .06)
bar((33.95, 23.8, 2.5), (33.95, 25.4, 2.5)); bar((33.95, 23.8, 2.5), (33.95, 23.8, 3.9)); bar((30.8, 23.8, 2.5), (30.8, 25.4, 2.5)); tube('Health faucet', (33.9, 25.6, 1.6), (33.9, 25.6, 2.2), .05, 'metal'); cyl('Paper roll', 33.98, 23.4, .16, 2.1, 2.5, 'paper', 18)
# washbasin on the bedroom's wall: 3.5 ft of wall after the bedroom door; under 1 ft deep, so the open toilet door (2.4 ft swing) clears it
XV = XK+.33; YV = 19.3; box('Basin splashback', XV, XV+.04, 18.5, 20.1, 1.7, 3.8, 'tileg'); box('Basin unit', XV+.04, 31.47, 18.62, 19.98, 1.72, 2.34, 'oak', .02); box('Basin drawer line', 31.465, 31.475, 18.66, 19.94, 2.2, 2.22, 'black'); box('Basin top', XV+.04, 31.5, 18.6, 20.0, 2.34, 2.42, 'stone', .015)
lathe('Washbasin', 31.05, YV, [(0, 2.42), (.24, 2.42), (.42, 2.8), (.395, 2.8), (.22, 2.5), (0, 2.48)], 'ceramic', 40, 1, 1.32)
tube('Washbasin tap', (XV+.04, YV, 3.12), (XV+.42, YV, 3.12), .035, 'brass'); tube('Washbasin tap', (XV+.4, YV, 3.13), (XV+.4, YV, 3.03), .035, 'brass'); tube('Washbasin tap', (XV+.04, YV+.3, 3.12), (XV+.16, YV+.3, 3.12), .06, 'brass')
box('Basin mirror frame', XV, XV+.05, 18.66, 19.94, 3.92, 6.02, 'walnut', .01); box('Basin mirror', XV+.05, XV+.07, 18.72, 19.88, 3.98, 5.96, 'mirror')
cyl('Soap bottle', 30.8, 19.88, .075, 2.42, 2.86, 'terra', 18); bar((XV+.12, 20.4, 4.2), (XV+.12, 21.2, 4.2)); box('Basin towel', XV+.07, XV+.17, 20.5, 21.1, 2.9, 4.24, 'linen', .035)

# ================= DOORS, all drawn open =================
def leaf(g, b, hd, m='brass'): group(g); box(g, *b, .03, 6.88, 'walnut', .01); [tube('Door handle', a, c, .035, m) for a, c in hd]
leaf('DOOR_PMAIN', (44.0, 44.14, .06, 3.2), [((43.93, 2.9, 3.4), (43.93, 2.9, 4))]); 
leaf('DOOR_PBED', (27.4, 30.15, 15.35, 15.47), [((27.7, 15.54, 3.3), (28.1, 15.54, 3.3))]); leaf('DOOR_PBATH', (27.75, 30.15, 10.95, 11.07), [((28.0, 11.14, 3.3), (28.4, 11.14, 3.3))], 'black'); leaf('DOOR_PWC', (33.44, 33.56, 19.18, 21.55), [((33.37, 19.48, 3.3), (33.37, 19.88, 3.3))])
# washing machine cabinet doors, drawn open flat against the side walls; slatted front, air slots at the top and bottom
for g, hy, s in (('DOOR_PBATHN', 10.75, 1), ('DOOR_PBATHS', 13.59, -1)):
    group(g); yb = lambda a, b: tuple(sorted((hy+s*a, hy+s*b))); X0, X1 = 22.82, 24.21
    boxes('Cabinet door', [(X0, X1, *yb(.09, .16), .68, 2.94), (X0, X1, *yb(.05, .16), .36, .42), (X0, X1, *yb(.05, .16), 3.2, 3.26), (X0, X0+.07, *yb(.05, .16), .36, 3.26), (X1-.07, X1, *yb(.05, .16), .36, 3.26)], 'walnut')
    boxes('Cabinet door slats', [(X0+.1+i*.1, X0+.165+i*.1, *yb(.05, .09), .68, 2.94) for i in range(12)], 'walnut')
    boxes('Cabinet air slots', [(X0+.07, X1-.07, *yb(.06, .15), z, z+.035) for z in (.47, .54, .61, 2.98, 3.05, 3.12)], 'walnut')
    boxes('Cabinet pull', [(X1-.055, X1-.015, *yb(.01, .05), 2.1, 2.85)], 'black')

# ================= OUTDOORS =================
group('O_GROUND')
DR, LV = .46, -.5   # the road lies DR lower, so it is half a foot below the floor and passage; the parking and the whole 3.5 ft front strip lie at road level, LV
NB, NY = 34.7, 43.8   # the west neighbour starts 14 ft back from the road; the open veranda in front of it is 14 x 14.3 ft (200 sq ft) and slopes down from the road
boxes('Land', [(-40, -15, -34, 60, -.4, -.12), (59.2, 86, -34, 60, -.4-DR, -.12-DR), (-15, -4, -34, -6, -.4, -.12), (-15, -4, 26, 60, -.4, -.12)], 'grass'); boxes('Neighbour ground', [(-4, 48.7, -10, -5.5, -.7, -.1), (-4, 48.7, 25.5, 29.5, -.7, -.1), (45.2, 48.7, -34, -10, -.7, -.1), (45.2, 48.7, NY, 60, -.7, -.1), (-4, 45.2, -34, -33, -.4, -.1), (-4, 45.2, 56, 60, -.4, -.1)], 'concrete'); boxes('Lawn', [(-14.5, -.5, -5.5, 25.5, -.3, -.06), (-.5, 4.02, -.5, 25.5, -.3, -.06)], 'grass')
boxes('Passage paving', [(-.5, 45.2, -5.5, -.5, -.8, -.03), (45.2, 48.7, -5.5, 25.5, -.8, LV), (35.1, 45.2, 14.9, 25.1, -.8, LV)], 'paver'); boxes('Void paving', [(14.5, 19.72, 7.2, 16.8, -.3, -.04)], 'paver'); boxes('Stair base', [(14.5, 19.72, -.5, 7.2, -.3, -.03)], 'concrete')
boxes('Kerb', [(48.5, 48.7, -34, -5.5, -.7, -.02), (48.5, 48.7, 25.5, 29.5, -.7, -.02), (48.5, 48.7, NY, 60, -.7, -.02)], 'stone'); boxes('Colony road', [(48.7, 58.7, -34, 60, -.35-DR, -.07-DR)], 'cement'); boxes('Road joints', [(48.95, 58.45, -28+i*11, -27.93+i*11, -.075-DR, -.055-DR) for i in range(8)]+[(53.67, 53.74, -34, 60, -.075-DR, -.056-DR)], 'joint'); boxes('Road edge', [(48.7, 48.95, -34, 60, -.3-DR, -.055-DR), (58.45, 58.7, -34, 60, -.3-DR, -.03-DR)], 'concrete')
boxes('Plinth', [(45.1, 45.23, -.5, 15.03, -.8, .3), (35.2, 45.1, 14.9, 15.03, -.8, .3), (35.1, 35.23, 15.03, 25, -.8, .3), (35.2, 45.2, 24.97, 25.1, -.8, .3), (45.1, 45.23, 25, 25.5, -.8, .3)], 'stone')   # base of the walls, seen now that the ground is lower
for i in range(9): t = i/8; box('Stepping stone', -2.6-5.2*t, -1.2-5.2*t, -2.6+13*t**1.2, -1.2+13*t**1.2, -.08, -.01, 'concrete', .04, 12*i)
group('O_FENCE')
for x, d in ((-15, 0), (58.7, -DR)):
    boxes('Fence base', [(x, x+.5, -34, 60, d-.3, d+1.5)], 'concrete'); boxes('Fence posts', [(x+.1, x+.4, -34+i*6.7, -33.7+i*6.7, d+1.5, d+6) for i in range(15)], 'fence'); boxes('Fence rails', [(x+.18, x+.32, -34, 60, d+z, d+z+.12) for z in (1.8, 3.6, 5.6)], 'fence'); boxes('Fence bars', [(x+.21, x+.29, -34+i*.9, -33.92+i*.9, d+1.8, d+5.7) for i in range(105)], 'fence')
boxes('Boundary wall', [(-14.5, 45.2, -6, -5.5, -.1, 5), (-14.5, 4, 25.5, 26, -.1, 5)], 'wall'); boxes('Boundary coping', [(-14.6, 45.25, -6.08, -5.42, 5, 5.12), (-14.6, 4.1, 25.42, 26.08, 5, 5.12)], 'stone')
group('O_NEIGH')   # full 3-floor buildings, 4 ft beyond the boundary on both sides
def neighbour(y0, y1, s, body, trim, seed, X1=45.2, wall=True, lo=-9):   # s: +1 when our house is towards +y; lo: side windows only from this x on
    X0, FH, TOP = -4, 10.5, 31.5; ys = y1 if s > 0 else y0; q = np.random.default_rng(seed); G, W, S2, B = [], [], [], []
    box('Neighbour body', X0, X1, y0, y1, -1.6 if X1 < 45 else -.3, TOP, body)
    boxes('Neighbour bands', [(X0-.15, X1+.15, y0-.15, y1+.15, z-.35, z+.25) for z in (FH, 2*FH, TOP)], trim)
    boxes('Neighbour parapet', [(X0, X1, y0, y0+.5, TOP, TOP+3.2), (X0, X1, y1-.5, y1, TOP, TOP+3.2), (X0, X0+.5, y0, y1, TOP, TOP+3.2), (X1-.5, X1, y0, y1, TOP, TOP+3.2)], body); boxes('Neighbour coping', [(X0-.1, X1+.1, a, a+.7, TOP+3.2, TOP+3.4) for a in (y0-.1, y1-.6)]+[(a, a+.7, y0, y1, TOP+3.2, TOP+3.4) for a in (X0-.1, X1-.6)], trim)
    c = (y0+y1)/2; box('Stair head room', 8, 20, c-5, c+5, TOP, TOP+8.5, body); box('Stair head slab', 7.5, 20.5, c-5.5, c+5.5, TOP+8.5, TOP+8.9, trim)
    for x in ((28, 33.5) if X1 > 45 else (23.5, 29)): cyl('Water tank', x, c, 2.2, TOP+1, TOP+6, 'black', 24); lathe('Water tank lid', x, c, [(2.2, TOP+6), (1.4, TOP+6.7), (.6, TOP+7), (0, TOP+7)], 'black', 24)
    def side(a, b, lo, hi, shade=1.1):   # window on the wall that faces our house
        f = lambda d0, d1: (ys+min(s*d0, s*d1), ys+max(s*d0, s*d1)); m = (a+b)/2
        W.extend([(a-.18, b+.18)+f(-.05, .1)+(lo-.18, lo), (a-.18, b+.18)+f(-.05, .1)+(hi, hi+.18), (a-.18, a)+f(-.05, .1)+(lo, hi), (b, b+.18)+f(-.05, .1)+(lo, hi), (m-.06, m+.06)+f(-.05, .09)+(lo, hi)]); G.append((a, b)+f(-.05, .04)+(lo, hi)); S2.append((a-.5, b+.5)+f(-.05, shade)+(hi+.35, hi+.6))
    for k in range(3):
        z = k*FH
        for a in (0.5, 13, 28, 37.5):
            if a > lo and a+4.8 < X1: side(a, a+4.2, z+3.2, z+7.4)
        for a in (8.2, 23.4):
            if a > lo: side(a, a+1.6, z+6.6, z+8.2, .7)
    for x in ((10.9, 25.9) if lo < 0 else (44.3,)): tube('Rain pipe', (x, ys+s*.22, 0), (x, ys+s*.22, TOP+1), .14, trim, 10)
    for x, z in (((18.6, 12.6), (33.6, 23.1)) if X1 > 45 and lo < 0 else ((18.6, 12.6),) if lo < 0 else ()): box('AC outdoor unit', x, x+2.6, *(sorted((ys+s*.15, ys+s*1.15))), z, z+1.9, 'white', .05)
    # road front: shop-height ground floor, two balconies above
    for k in range(3):
        z = k*FH; w0 = y0+2.0; w1 = y1-2.0; ww = 4.5 if k or y1-y0 > 18 else 2.4   # narrow fronts leave room for the door
        for a, b in ((w0+.5, w0+.5+ww), (w1-.5-ww, w1-.5)): G.append((X1-.05, X1+.04, a, b, z+(3 if k == 0 else .6), z+7.4)); W.extend([(X1-.05, X1+.1, a-.18, b+.18, z+7.4, z+7.6), (X1-.05, X1+.1, a-.18, a, z+(3 if k == 0 else .6), z+7.4), (X1-.05, X1+.1, b, b+.18, z+(3 if k == 0 else .6), z+7.4), (X1-.05, X1+.09, (a+b)/2-.06, (a+b)/2+.06, z+(3 if k == 0 else .6), z+7.4)])
        if k:
            S2.append((X1, X1+2.6, w0, w1, z-.35, z+.25)); B.extend([(X1+2.45, X1+2.55, w0+.05+i*(w1-w0-.2)/40, w0+.12+i*(w1-w0-.2)/40, z+.25, z+3.4) for i in range(41)]+[(X1+2.4, X1+2.6, w0, w1, z+3.4, z+3.55), (X1, X1+2.6, w0, w0+.1, z+3.4, z+3.55), (X1, X1+2.6, w1-.1, w1, z+3.4, z+3.55), (X1+1.2, X1+1.27, w0, w0+.07, z+.25, z+3.4), (X1+1.2, X1+1.27, w1-.07, w1, z+.25, z+3.4)])
            S2.append((X1, X1+3, w0-.3, w1+.3, z+8.6, z+8.85))
            for y in (w0+1, w1-1): lathe('Balcony pot', X1+1.9, y, [(0, z+.25), (.35, z+.25), (.5, z+1.2), (.42, z+1.2), (0, z+1.1)], 'terra', 18); bush(X1+1.5, X1+2.3, y-.4, y+.4, z+1.2, z+2.0, 60, seed+k, .4)
    box('Neighbour door', X1-.05, X1+.1, c-1.7, c+1.7, 0, 7.2, 'walnut'); box('Neighbour door shade', X1, X1+2.4, c-2.6, c+2.6, 8.0, 8.25, trim); box('Neighbour lamp', X1+.05, X1+.35, c+2.2, c+2.5, 6, 6.7, 'glow', .02)
    for z in (0, FH, 2*FH):   # garden end
        for a in (y0+3, y1-7): G.append((X0-.04, X0+.05, a, a+4, z+3.2, z+7.4)); W.extend([(X0-.1, X0+.05, a-.18, a+4.18, z+3.02, z+3.2), (X0-.1, X0+.05, a-.18, a+4.18, z+7.4, z+7.58), (X0-.1, X0+.05, a-.18, a, z+3.2, z+7.4), (X0-.1, X0+.05, a+4, a+4.18, z+3.2, z+7.4), (X0-.09, X0+.05, a+1.94, a+2.06, z+3.2, z+7.4)]); S2.append((X0-1.1, X0+.05, a-.5, a+4.5, z+7.75, z+8))
    boxes('Neighbour glass', G, 'nbglass'); boxes('Neighbour window frames', W, 'white'); boxes('Neighbour sunshades', S2, trim); boxes('Neighbour railing', B, 'black')
    if wall: boxes('Neighbour front wall', [(48.3, 48.7, y0, c-2.5, -.1, 4.2), (48.3, 48.7, c+2.5, y1, -.1, 4.2)], body); boxes('Neighbour gate', [(48.45, 48.55, c-2.5+i*.25, c-2.42+i*.25, .1, 4.4) for i in range(20)]+[(48.44, 48.56, c-2.5, c+2.5, z, z+.12) for z in (.2, 4.3)], 'black')
neighbour(-33, -10, 1, 'nbsand', 'nbclay', 90); neighbour(29.5, NY, -1, 'nbgrey', 'nbwhite', 95, X1=NB, wall=False); neighbour(NY, 60, -1, 'nbsand', 'nbwhite', 97, lo=NB)
o = box('Neighbour veranda', NB, 48.7, 29.5, NY, -1.7, -.5, 'paver'); bpy.context.view_layer.update(); iw = o.matrix_world.inverted()
for v in o.data.vertices:
    p = o.matrix_world@v.co
    if p.z > -1.0*F and p.x < 40*F: p.z = -1.2*F; v.co = iw@p
boxes('Veranda edge', [(NB, 48.7, 29.2, 29.5, -1.7, .35), (45.2, 48.7, NY-.02, NY+.3, -1.0, 4.2)], 'nbgrey'); boxes('Veranda steps', [(NB, NB+1.3, 34.4, 38.9, -1.7, -.8), (NB, NB+.65, 34.4, 38.9, -.8, -.4)], 'stone')
group('O_BLOCK')   # the same two buildings cut low, only for the views from above
for x1, y0, y1 in ((45.2, -33, -10), (NB, 29.5, NY), (45.2, NY, 60)): o = box('Neighbour block', -4, x1, y0, y1, -.1, 6.3, 'nbcut'); o['nolm'] = 1
group('O_GARDEN')
tree(-11.2, 21.4, 12, 3.4, 51); tree(-11.4, -.2, 10, 2.8, 52)
bush(-14.4, -13.5, 4, 17.5, 0, 2.6, 2600, 60); bush(-9, -1, 24.3, 25.4, 0, 2.2, 1500, 62); q = np.random.default_rng(66)
for k, c in enumerate(('terra', 'mustard', 'cream')): p = q.uniform((-14.2, 4.4, 2.0), (-13.3, 17, 2.7), (130, 3)); leaves('Flowers', p, .26, c, 70+k)
box('Garden bench seat', -9.4, -7.8, 13.0, 17.4, 1.35, 1.5, 'oak', .02); boxes('Garden bench back', [(-9.45, -9.3, 13.0, 17.4, z, z+.3) for z in (1.9, 2.35, 2.8)], 'oak', bev=.02); boxes('Garden bench legs', [(-9.4, -9.25, y, y+.15, 0, 3.1) for y in (13.2, 17.05)]+[(-8.0, -7.85, y, y+.15, 0, 1.35) for y in (13.2, 17.05)], 'black')
cyl('Garden table', -5.4, 15.2, 1.1, 2.0, 2.1, 'stone', 36); cyl('Garden table leg', -5.4, 15.2, .1, 0, 2.0, 'black'); cyl('Garden table foot', -5.4, 15.2, .6, -.05, .05, 'black')
with at(-5.4, 17.2, 180): chair('sofa')
asset('potted_plant_01', -1.4, 11.6, -.05, 0, 1.2, [('leaves', .3), ('pebbles', .04), ('pot', .5), ('stem', .4)], nolm=True)
for x, y in ((-3, 2.5), (-10.5, 9), (-3, 21)): cyl('Garden light post', x, y, .08, -.05, 1.7, 'black', 14); cyl('Garden light', x, y, .16, 1.7, 2.1, 'glow', 18)
group('O_VOID')
for x, y, s, r in ((18.6, 8.5, 1.15, 0), (18.5, 15.5, 1.1, 130)): asset('potted_plant_01', x, y, -.04, r, s, [('leaves', .14), ('pebbles', .03), ('pot', .2), ('stem', .25)], nolm=True)
asset('potted_plant_02', 15.5, 8.3, -.04, 0, 1.1, [('', .3)], nolm=True)
for z in (3.2, 5.0): box('Wall planter', 15.2, 18.8, 16.35, 16.78, z, z+.45, 'terra', .03); bush(15.2, 18.8, 16.2, 16.75, z+.35, z+1.0, 340, int(80+z), .36)
boxes('Pebble strip', [(19.0, 19.7, 9.6, 10.6, -.06, .02)], 'stone'); box('Void wall lamp', 19.55, 19.72, 9.0, 9.4, 6.4, 7.2, 'glow', .03)
group('O_STAIR'); RZ = .7
boxes('Stair flight 1', [(14.52, 17.0, .3+i*.7, 1.0+i*.7, 0 if i < 1 else i*RZ-.35, (i+1)*RZ-.06) for i in range(6)]+[(14.52, 19.7, 4.5, 6.9, 7*RZ-.8, 7*RZ-.06)]+[(17.2, 19.7, 4.5-(i+1)*.7, 4.5-i*.7, (7+i)*RZ-.35, (8+i)*RZ-.06) for i in range(6)], 'concrete')
boxes('Stair treads', [(14.52, 17.05, .24+i*.7, 1.0+i*.7, (i+1)*RZ-.06, (i+1)*RZ) for i in range(6)]+[(14.52, 19.7, 4.45, 6.9, 7*RZ-.06, 7*RZ)]+[(17.15, 19.7, 4.5-(i+1)*.7, 4.56-i*.7, (8+i)*RZ-.06, (8+i)*RZ) for i in range(6)], 'stone')
wall('Stair and void wall', 'x', 6.9, 7.23, 14.5, 19.72, 'wall')
for i in range(7): tube('Stair baluster', (17.08, .6+i*.62, max(.0, i*RZ*.88)+.6), (17.08, .6+i*.62, i*RZ*.88+3.6), .025, 'black', 8)
tube('Stair hand rail', (17.08, .5, 3.5), (17.08, 4.5, 7.4), .05, 'walnut'); box('Stair light', 14.5, 14.62, 5.3, 5.9, 8.0, 8.5, 'glow', .02)
# ================= TERRACE (over both homes and the parking; the viewer uses the same sizes in UPW) =================
mat('tankblue', '#2a6db3', .45); mat('tankblack', '#1d1e20', .5)
group('O_TERR'); RT = H+.3; RP = RT+3.5
boxes('Flight 2 rail posts', [(17.1, 17.18, 4.3-i*.8, 4.38-i*.8, 5.2+i*.8, 8.5+i*.8) for i in range(5)], 'black'); tube('Flight 2 hand rail', (17.14, 4.4, 8.4), (17.14, .3, 12.5), .05, 'walnut')
box('Window wall roof edge', 19.6, 35.3, 25.5, 26.64, H+.3, H+.4, 'concrete'); boxes('Landing slab', [(11, 23.7, -2.5, -.5, H, RT), (14.5, 20.2, -.5, .24, H, RT), (17.15, 19.72, .16, .32, RT-.8, RT)], 'concrete')
UPW = [(4, 4.4, -.5, 25.5), (4, 45.2, 25.1, 25.5), (44.8, 45.2, -.5, 25.5), (4, 11, -.5, -.1), (23.7, 45.2, -.5, -.1),
       (11, 11.4, -2.5, -.1), (23.3, 23.7, -2.5, -.1), (11, 23.7, -2.5, -2.1), (14.1, 17.15, -.5, -.1), (14.1, 14.5, -.5, 17.2), (19.72, 20.2, -.5, 17.2), (14.1, 20.2, 16.8, 17.2)]
boxes('Terrace safety wall', [w+(H if w[0] == 19.72 else RT, RP) for w in UPW], 'wall'); boxes('Terrace wall coping', [(a-.05, b+.05, c-.05, d+.05, RP, RP+.1) for a, b, c, d in UPW], 'stone')
boxes('Terrace floor', [(4.4, 14.1, -.1, 25.1, RT, RT+.06), (14.1, 20.2, 17.2, 25.1, RT, RT+.06), (20.2, 44.8, -.1, 25.1, RT, RT+.06), (11.4, 23.3, -2.1, -.5, RT, RT+.06), (11.4, 14.1, -.5, -.1, RT, RT+.06), (17.15, 19.72, -.5, .34, RT, RT+.06), (20.2, 23.3, -.5, -.1, RT, RT+.06)], 'paver')
boxes('Terrace lamp', [(4.4, 4.5, 11.7, 12.3, RT+2.4, RT+2.7), (44.7, 44.8, 11.7, 12.3, RT+2.4, RT+2.7), (20.2, 20.3, 7.7, 8.3, RT+2.4, RT+2.7), (14, 14.1, 11.7, 12.3, RT+2.4, RT+2.7)], 'glow')
for x, m in ((15.6, 'tankblue'), (20.2, 'tankblack')):
    y, z = 23.1, RT+.41; cyl('Tank base', x, y, 2.0, RT+.02, z, 'concrete', 32)
    ribs = [p for i in range(5) for p in ((1.8, z+.1+i*.74), (1.8, z+.56+i*.74), (1.72, z+.62+i*.74), (1.72, z+.78+i*.74))]
    lathe('Water tank', x, y, [(0, z), (1.74, z)]+ribs+[(1.8, z+3.84), (1.74, z+3.98), (1.2, z+4.4), (.72, z+4.55), (.72, z+4.72), (.66, z+4.8), (0, z+4.84)], m, 40)
    tube('Tank pipe', (x, y-1.75, z+.25), (x, y-2.15, z+.25), .06, 'white', 10); tube('Tank pipe down', (x, y-2.15, z+.3), (x, y-2.15, RT+.05), .06, 'white', 10)
group('O_FRONT')
for x, n in ((9.6, '1RK'), (40.2, '1BHK')): box(n+' wall lamp', x-.15, x+.15, -.72, -.5, 5.6, 6.5, 'glow', .03); box(n+' name plate', x-.6, x+.6, -.55, -.5, 4.6, 5.1, 'brass', .01)
boxes('Door mats', [(10.6, 13.4, -2.2, -.75, -.03, .02), (41.2, 44.0, -2.2, -.75, -.03, .02)], 'terra', bev=.01)
for x in (8.2, 38.6): asset('potted_plant_04', x, -.86, -.03, 0, 1.4)
boxes('Door canopies', [(9.6, 14.4, -2.4, -.5, 7.9, 8.15), (40.2, 45.0, -2.4, -.5, 7.9, 8.15)], 'walnut'); boxes('Parking lights', [(37, 43, 18, 18.2, H-.05, H-.01), (37, 43, 22.4, 22.6, H-.05, H-.01)], 'led'); box('EV charge point', 36.0, 36.8, 24.85, 25, 3.4, 4.8, 'white', .04)

# ---------- hatchback, 11.8 ft ----------
# the car: Tata Nexon Creative+ PS Camo edition in Munnar Mist (dark green, dual tone; the dark roof is my reading of "dual tone"), at real size: 3995 x 1804 x 1620 mm, wheelbase 2498 mm. Drawn parked, nose to the road; the viewer drives it
L, W2, cyc, RAX, WBX, WR = 3.995/F, .902/F, 20.0, .657/F, 2.498/F, 1.09; cx0 = 37.555-RAX; mat('carroof', '#0e1011', .16, .1); mat('sunroof', '#1b2a31', .03)
def loft(name, S, m, sub=2):
    n = len(S[0]); vs = [((cx0+x)*F, (cyc+y)*F, z*F) for s in S for x, y, z in s]; fs = [(a*n+i, a*n+(i+1) % n, (a+1)*n+(i+1) % n, (a+1)*n+i) for a in range(len(S)-1) for i in range(n)]+[tuple(range(n))[::-1], tuple(range((len(S)-1)*n, len(S)*n))]
    ob = mk(name, vs, fs, [(0, 0)]*sum(map(len, fs)), m); ob.data.polygons.foreach_set('use_smooth', [True]*len(fs)); s = ob.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub; bpy.context.view_layer.update(); return ob
def body(x, w, zl, zb): return [(x, -w*.92, zl), (x, -w, zl+.4), (x, -w, zb-.5), (x, -w*.93, zb-.04), (x, -w*.4, zb+.1), (x, w*.4, zb+.1), (x, w*.93, zb-.04), (x, w, zb-.5), (x, w, zl+.4), (x, w*.92, zl)]
def exact(o, x0, x1, half):   # stretch an object to an exact length and width
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q = np.empty(len(e.vertices)*3); e.vertices.foreach_get('co', q); q = q.reshape(-1, 3)/F; a, b, h = q[:, 0].min(), q[:, 0].max(), np.abs(q[:, 1]-cyc).max()
    for v in o.data.vertices: v.co.x = (cx0+x0+(v.co.x/F-a)*(x1-x0)/(b-a))*F; v.co.y = (cyc+(v.co.y/F-cyc)*half/h)*F
group('DOOR_NXBODY')
exact(loft('Car body', [body(*s) for s in ((0, 2.45, 1.35, 3.1), (.12, 2.84, 1.0, 3.6), (.9, 2.95, .95, 3.72), (3, 2.95, .92, 3.66), (7, 2.95, .92, 3.56), (9.6, 2.94, .92, 3.48), (11.6, 2.95, .95, 3.34), (12.6, 2.84, 1.0, 3.12), (13.0, 2.55, 1.15, 2.7))], 'car'), .03, L-.03, W2-.03)
exact(loft('Car skirt', [body(*s) for s in ((0, 2.5, .72, 1.5), (.2, 2.8, .68, 1.6), (3, 2.95, .68, 1.35), (10, 2.95, .68, 1.35), (12.4, 2.8, .68, 1.5), (13.0, 2.5, .74, 1.5))], 'black'), 0, L, W2)
for s in (-1, 1):
    for x in (RAX, RAX+WBX): o = cyl('Wheel arch', 0, 0, 1.28, -.01, .01, 'black', 40); o.rotation_euler = (math.pi/2, 0, 0); o.location = ((cx0+x)*F, (cyc+s*(W2-.035))*F, 1.36*F)
    box('Day lamp', cx0+12.55, cx0+12.9, cyc+s*1.85-.5, cyc+s*1.85+.5, 2.86, 2.95, 'glow', .03, -s*24); box('Head lamp', cx0+12.6, cx0+12.95, cyc+s*2.0-.32, cyc+s*2.0+.32, 2.0, 2.4, 'white', .08, -s*22); box('Tail lamp', cx0+.0, cx0+.2, cyc+s*2.0-.42, cyc+s*2.0+.42, 2.95, 3.25, 'redlamp', .05)
    box('Camo badge', cx0+8.3, cx0+8.92, cyc+s*(W2-.03)-.02, cyc+s*(W2-.03)+.02, 2.72, 2.86, 'alu', .01)
    soft('Wing mirror', cx0+7.95, cx0+8.3, cyc+s*3.02-.26, cyc+s*3.02+.26, 3.5, 3.95, 'carroof', .6); boxes('Door handle', [(cx0+a, cx0+a+.5, cyc+s*(W2-.04)-.02, cyc+s*(W2-.04)+.02, 2.95, 3.03) for a in (3.3, 5.6)], 'metal'); boxes('Door line', [(cx0+a, cx0+a+.03, cyc+s*(W2-.035)-.01, cyc+s*(W2-.035)+.01, 1.35, 3.2) for a in (4.75, 8.1)], 'black')
box('Tail bar', cx0+.0, cx0+.1, cyc-1.7, cyc+1.7, 3.06, 3.14, 'redlamp', .02); box('Car grille', cx0+L-.2, cx0+L-.02, cyc-1.7, cyc+1.7, 1.55, 2.0, 'black', .05); box('Front plate', cx0+L-.03, cx0+L, cyc-.8, cyc+.8, 1.15, 1.45, 'white'); box('Rear plate', cx0, cx0+.05, cyc-.8, cyc+.8, 2.2, 2.55, 'white')
group('DOOR_NXTOP')
def cab(x, w, zb, zt, wt): return [(x, -w, zb), (x, -(w+wt)/2-.03, (zb+zt)/2), (x, -wt, zt), (x, 0, zt+.05), (x, wt, zt), (x, (w+wt)/2+.03, (zb+zt)/2), (x, w, zb), (x, 0, zb)]
loft('Car glass', [cab(*s) for s in ((.25, 2.45, 3.45, 3.75, 2.25), (.75, 2.55, 3.45, 4.8, 2.05), (1.8, 2.6, 3.45, 5.1, 2.1), (4.5, 2.6, 3.45, 5.18, 2.12), (6.6, 2.55, 3.4, 4.98, 2.05), (8.3, 2.5, 3.35, 4.0, 2.15), (9.4, 2.4, 3.3, 3.45, 2.2))], 'carglass')
loft('Car roof', [[(x, -w, z-.08), (x, -w*.7, z+.05), (x, 0, z+.1), (x, w*.7, z+.05), (x, w, z-.08), (x, 0, z-.04)] for x, w, z in ((.25, 2.08, 4.72), (1.2, 2.26, 5.08), (3, 2.28, 5.19), (5.2, 2.28, 5.19), (7.0, 2.2, 4.9))], 'carroof')
loft('Panoramic sunroof', [[(x, -w, z+.05), (x, -w*.5, z+.12), (x, 0, z+.135), (x, w*.5, z+.12), (x, w, z+.05), (x, 0, z)] for x, w, z in ((1.7, 1.45, 5.1), (2.2, 1.6, 5.15), (4, 1.62, 5.2), (5.6, 1.6, 5.15), (6.7, 1.5, 4.95))], 'sunroof')
box('Roof spoiler', cx0-.02, cx0+.75, cyc-2.0, cyc+2.0, 4.78, 4.88, 'carroof', .04); loft('Shark fin', [[(x, -w, 5.12), (x, 0, 5.12+h), (x, w, 5.12)] for x, w, h in ((.75, .03, .08), (.95, .07, .34), (1.4, .06, .1))], 'carroof', 1)
for s in (-1, 1): tube('Roof rail', (cx0+1.4, cyc+s*1.9, 5.2), (cx0+6.0, cyc+s*1.9, 5.22), .045, 'steel', 8); tube('Car pillar', (cx0+4.6, cyc+s*2.13, 5.08), (cx0+4.6, cyc+s*2.6, 3.55), .11, 'black', 8)
group('DOOR_NXIN')   # only shown from the driver's seat
box('Dashboard', cx0+8.0, cx0+9.3, cyc-2.45, cyc+2.45, 3.2, 3.68, 'black', .12); box('Dash trim', cx0+7.95, cx0+8.0, cyc-2.3, cyc+2.3, 3.25, 3.42, 'lam', .02); box('Car screen', cx0+7.9, cx0+7.96, cyc-.45, cyc+.45, 3.5, 4.0, 'glass', .02); box('Car screen back', cx0+7.96, cx0+8.0, cyc-.48, cyc+.48, 3.47, 4.03, 'black', .02); box('Dials', cx0+7.95, cx0+8.05, cyc-1.75, cyc-.75, 3.62, 3.95, 'black', .03)
box('Roof lining', cx0+1.0, cx0+6.5, cyc-2.05, cyc+2.05, 5.0, 5.08, 'cream', .02)
for s in (-1, 1):
    tube('Front pillar', (cx0+9.0, cyc+s*2.42, 3.55), (cx0+6.5, cyc+s*2.06, 5.0), .09, 'black', 8); tube('Middle pillar', (cx0+4.6, cyc+s*2.5, 3.5), (cx0+4.6, cyc+s*2.1, 5.02), .13, 'black', 8); tube('Back pillar', (cx0+.8, cyc+s*2.45, 3.6), (cx0+1.6, cyc+s*2.05, 5.0), .2, 'black', 8); tube('Roof edge', (cx0+1.4, cyc+s*2.08, 5.04), (cx0+6.6, cyc+s*2.08, 5.02), .07, 'black', 8); box('Door top', cx0+1.0, cx0+8.8, cyc+s*2.6-.14, cyc+s*2.6+.14, 3.4, 3.72, 'black', .05)
    box('Seat back', cx0+4.4, cx0+4.8, cyc+s*1.25-.75, cyc+s*1.25+.75, 3.3, 4.1, 'black', .15); box('Head rest', cx0+4.35, cx0+4.65, cyc+s*1.25-.4, cyc+s*1.25+.4, 4.2, 4.65, 'black', .1); box('Rear head rest', cx0+1.9, cx0+2.2, cyc+s*1.2-.4, cyc+s*1.2+.4, 3.8, 4.15, 'black', .1)
box('Windscreen top', cx0+6.4, cx0+6.6, cyc-2.05, cyc+2.05, 4.92, 5.05, 'black', .02); box('Inside mirror', cx0+6.75, cx0+6.8, cyc-.4, cyc+.4, 4.55, 4.75, 'black', .03)
group('DOOR_NXSW'); C = (cx0+7.45, cyc-1.25, 3.62); P8 = [(C[0], C[1]+.6*math.cos(2*math.pi*k/28), C[2]+.6*math.sin(2*math.pi*k/28)) for k in range(29)]
for a, b in zip(P8, P8[1:]): tube('Steering rim', a, b, .055, 'black', 8)
for k in (0, 14, 21): tube('Steering spoke', C, P8[k], .05, 'black', 8)
o = cyl('Steering hub', 0, 0, .17, -.05, .05, 'black', 24); o.rotation_euler = (0, math.pi/2, 0); o.location = tuple(v*F for v in C)
for n, x, s in (('DOOR_NXFL', RAX+WBX, 1), ('DOOR_NXFR', RAX+WBX, -1), ('DOOR_NXRL', RAX, 1), ('DOOR_NXRR', RAX, -1)):
    group(n); yo = cyc+s*(W2-.38)
    for r, d, t, mm in ((WR, 0, .34, 'tyre'), (.74, .02, .335, 'alu'), (.6, .035, .33, 'black')): o = cyl('Wheel', 0, 0, r, -t, t, mm, 40); o.rotation_euler = (math.pi/2, 0, 0); o.location = ((cx0+x)*F, (yo+s*d)*F, WR*F)
    for k in range(5): a = 2*math.pi*k/5; tube('Wheel spoke', (cx0+x, yo+s*.365, WR), (cx0+x+.7*math.cos(a), yo+s*.365, WR+.7*math.sin(a)), .075, 'alu', 6)

# the neighbour's two parked cars: smaller, plainer copies of the car above, tilted with their sloping floor
mat('ncarsilver', '#b9bdc0', .28, .3); mat('ncarred', '#7d1f1c', .25, .15); bpy.context.view_layer.update()
src = [o for n in ('BODY', 'TOP', 'FL', 'FR', 'RL', 'RR') for o in bpy.data.collections['DOOR_NX'+n].objects if o.type == 'MESH' and not o.name.startswith(('Camo badge', 'Panoramic', 'Roof rail', 'Shark'))]
group('O_CARS'); SL = math.atan(.7/14)
for yc, paint, out in ((33.15, 'ncarsilver', 1), (40.15, 'ncarred', -1)):
    T = Matrix.Translation((42.25*F, yc*F, -.85*F))@Matrix.Rotation(-SL, 4, 'Y')@Matrix.Diagonal((out*12.1/L, out*5.5/(2*W2), .95, 1))@Matrix.Translation((-(cx0+L/2)*F, -cyc*F, 0))
    for o in src:
        n = o.copy(); n.data = o.data.copy(); cur.objects.link(n); n.matrix_world = T@o.matrix_world; n['nolm'] = 1
        for k, m in enumerate(n.data.materials):
            if m and m.name.split('.')[0] in ('car', 'carroof'): n.data.materials[k] = MAT[paint][0]
group('VIEW')
for x, y, w, rz in ((-39.8, 13, 94, 0), (85.8, 13, 94, 180), (23, -33.8, 126, 90), (23, 59.8, 126, -90)): pic('Outside', x, y, 16, w, 34, 'outside', rz)
for o in cur.objects: o.visible_shadow = o.visible_diffuse = False
