def evening():
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            if 'window' in o.name or o.name == 'Sun': o.hide_render = True
            else: o.data.energy *= .3 if o.name == 'Hall light' else .7
    w = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND'); w.inputs[1].default_value = .012
    P = lambda n: next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
    P('led').default_value = 13; P('outside').default_value = .02
    for n, e, c in (('rgb1', 4.2, (.45, .12, 1, 1)), ('rgb2', 3, (.08, .3, 1, 1)), ('rgb3', 3.2, (1, .12, .55, 1))):
        P(n).default_value = e; next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Color'].default_value = c
