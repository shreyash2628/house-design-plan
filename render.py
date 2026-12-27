import bpy, os
def render(out, names=None, samples=96, px=(1600, 1000)):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; dev = 'CPU'
    for t in ('OPTIX', 'CUDA'):
        try:
            p.compute_device_type = t; p.get_devices()
            if any(d.type == t for d in p.devices):
                for d in p.devices: d.use = d.type == t
                sc.cycles.device = 'GPU'; dev = t; break
        except Exception: pass
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .3
    sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = px; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    C = bpy.data.collections
    for n in names:
        top = n[:2] in ('1_', '6_')
        for g in ('CEIL', 'CEIL_A', 'CEIL2', 'P_CEIL'): C[g].hide_render = top
        for o in C['RIG'].objects:
            if o.type == 'LIGHT': o.hide_render = top and o.name != 'Sun'
        sc.render.resolution_x, sc.render.resolution_y = px; sc.camera = bpy.data.objects[n]; sc.camera.data.clip_start = .02; sc.camera.data.clip_end = 200; sc.render.filepath = os.path.join(out, n+'.jpg'); bpy.ops.render.render(write_still=True)
    for c in C: c.hide_render = False
    return dev
