# House design plan

A 3D plan of our whole home that you can walk through in the browser: our 1RK (hall, workstation, bedroom, washroom), the parents' 1BHK (hall, kitchen, pooja ghar, bedroom, bathroom, toilet), parking, garden, open void, side passage and a terrace you can climb to.

![Plan from above](renders/6_plan.jpg)

![Workstation](renders/2_workstation.jpg)

**Live site:** https://shreyash2628.github.io/house-design-plan/

## Open the walkthrough

You need [Node.js](https://nodejs.org) and an internet connection (three.js loads from a CDN).

```
node serve.mjs
```

Then open http://localhost:4178. Opening `index.html` by double-click won't work.

Walk with W A S D or the arrow keys, drag to look around, and click a door to open it. Press L for evening, Q for the lights of the room you are in and Z for its ceiling fan. Click fans, ACs, TVs, the washing machine and the switchboards to use them, or press **Switches** for the whole list and the main switch. In the parents' bedroom the wardrobe, loft cupboard, drawers and curtains open and close, and every switch on the board by the door works. Press G near the desk to change its colours. The 65 inch screen plays a film; **Play my movie** shows a video file from your own computer (it is not uploaded). At the sofa, E sits, F pulls out the bed and R folds it back. Take the stairs from the side passage to walk on the terrace. Walk up to the car and press E to enter it, then drive with W A S D: every size is real, so you can test whether a Tata Nexon sized car fits the parking. In the car, press P to watch how to park it and T to try it with a coach, arriving from the left and ending with the nose to the road.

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
| `assets/gen/` | Pictures made for the film screen, ticker, clock and prints |
| `evening.py` | Evening light for the still pictures |
| `renders/` | Still pictures of every room |

## Change the design

Made with Blender 5.3 on Windows. The lighting step uses an NVIDIA graphics card, and the Om sign uses the Windows font Nirmala UI.

1. In Blender, run `build_room.py` with `ROOT` set to this folder's path, ending in `/`. It runs `house.py` too.
2. Day maps hold daylight only and the page adds the lamps from the evening maps, so redo both together. Run `prep(ROOT)` and then `start(ROOT, ["A_day","B_day","C_day","A_eve","B_eve","C_eve"], 64, True)` from `bake.py`. This writes to `web_next/`.
3. Run `node pack_glb.mjs`.
4. When the lighting is finished, run `node go_live.mjs`. It moves everything into `web/`.
5. Run `npm i --no-save @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 draco3dgltf sharp` once, then `node shrink.mjs` and `node build_viewer.mjs`. This makes the small files the page loads: it opens with `web/home.glb` and small pictures, and the sharp ones follow in the background.

If you only changed `viewer.src.html`, run `node build_viewer.mjs`.

## Check before building

Sizes come from a hand-drawn sketch and a few measured rooms. The 1RK is 9.5 ft wide with a 9.5 × 9.5 ft bedroom; its hall (15.2 ft long) and the 18.5 ft garden are worked out from that, not measured. The parents' bedroom is 10 × 12 ft, so its window wall stands 1 ft further out and leaves about 3 ft to the neighbour's building. The parking is 10 × 10 ft, and the 3.5 ft strip in front of it lies level with the 10 ft road. A Nexon (399.5 cm) fits with about 12 cm to spare, standing partly on the strip. The parents' bathroom is 10 × 3 ft, including the small void behind it. Their washbasin is on the 3.5 ft of wall between the bedroom door and the toilet, which is 3.7 × 4 ft; both sizes are estimates. The terrace landing, its safety wall and the spot for the two water tanks (about 1,000 litres each, over 2 tonnes when full) are only drawn for looks. The parents' hall is 10 × 14.5 ft. The market ticker shows sample names, not live prices. Ceiling height, 1BHK window sizes, the neighbouring buildings with their veranda and the fence across the road are assumptions. Measure on site and ask a structural engineer before breaking any wall.
