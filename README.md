# House design plan

A 3D plan of our whole home that you can walk through in the browser: our 1RK (hall, workstation, bedroom, washroom), the parents' 1BHK (hall, kitchen, pooja ghar, bedroom, bath, toilet), parking, garden, open void and side passage.

![Plan from above](renders/6_plan.jpg)

## Open the walkthrough

You need [Node.js](https://nodejs.org) and an internet connection (three.js loads from a CDN).

```
node serve.mjs
```

Then open http://localhost:4178. Opening `index.html` by double-click won't work.

Walk with W A S D or the arrow keys, click the view once to look around with the mouse (Esc frees it), and click a door to open it. Press G near the desk to change its lights. Walk up to the car and press E to enter it, then drive with W A S D: every size is real, so you can test whether a Nexon-sized car fits the parking.

## What is where

| Path | What it is |
|---|---|
| `index.html`, `web/` | The finished walkthrough: page, 3D model and lighting |
| `viewer.src.html` | Source of the page. Edit this one, not `index.html` |
| `room_design.blend` | The Blender scene |
| `build_room.py`, `house.py` | Build the 1RK, and the rest of the property |
| `sim_soft.py` | Makes the cushion and bedding shapes in `assets/sim.npz` |
| `bake.py`, `render.py` | Lighting for the walkthrough, and still pictures |
| `assets/` | Furniture models and textures from [Poly Haven](https://polyhaven.com) (CC0) |
| `renders/` | Still pictures of every room |

## Change the design

Made with Blender 5.3 on Windows. The lighting step uses an NVIDIA graphics card, and the Om sign uses the Windows font Nirmala UI.

1. In Blender, run `build_room.py` with `ROOT` set to this folder's path, ending in `/`. It runs `house.py` too.
2. Run `prep(ROOT)` and then `start(ROOT, ["A_day","B_day","C_day","A_eve","B_eve","C_eve"], 64, True)` from `bake.py`. This writes to `web_next/`.
3. Run `node pack_glb.mjs`.
4. When the lighting is finished, run `node go_live.mjs`. It moves everything into `web/` and rebuilds `index.html`.

If you only changed `viewer.src.html`, run `node build_viewer.mjs`.

## Check before building

Sizes come from a hand-drawn sketch. The parking is set to 10 × 10 ft plus a 100 cm strip to a 10 ft road, which leaves 14.5 ft for the hall. Ceiling height, 1BHK window sizes, the neighbouring buildings and the fence across the road are assumptions. Measure on site and ask a structural engineer before breaking any wall.
