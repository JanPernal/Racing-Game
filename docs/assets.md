# Model packs of the big map

Every building, landmark and object of the map is an instanced model from a pack: one Python file `tools/world/<pack>.py`, built with Blender into `assets/packs/<pack>.nsm` + `.txt`.
The world builder picks models by *kind*, *tags* and footprint, so the numbers given to `model()` must be true.

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kit import *
    def teahouse(lod): m = M(); ...; return m
    model('teahouse', teahouse, 'trad', hx=4.2, hz=3.5, h=6, lights=[(0, 2.2, .6, 14, 8, 3.5, 9, .3)], tags='wood,small', bevel=.01)
    done()

`tools/world/build.sh <pack>` builds everything; `tools/world/build.sh <pack> name1,name2` builds only these into `build/try`.
`tools/world/look.sh <pack> <model> <out.png> [distance] [angle] [hour] [flags]` renders one in the game's real renderer (`TRY=1` in front uses `build/try`). Hour 13 = day, 18 = low sun, 21.5 = night. A negative distance looks at the foot from eye height. `--set detail 0..3` changes the detail distance. Both commands queue for a free place; never start Blender or the game another way.

## Rules
- Axes: x right, y up, +z front. Metres, real proportions (a storey is 2.8–3.2 m in houses, 3.6–4.2 m in offices, a door 2.0 m). Counter-clockwise faces seen from outside.
- Buildings: origin in the middle of the front wall at ground level, body reaches back to z = −2·hz, x from −hx to hx, foundation down to y = −2.5 (the ground may slope). Eaves, steps, awnings and balconies may reach 1.5 m over the footprint. Props, plants, vehicles and free-standing landmarks: `centre=True`, origin in the middle at ground level.
- `boxes`: solid parts for collisions in the model's space; keep them to 1–6 simple boxes that match what a car would touch. Gates and arches must be drivable where they look drivable.
- `lights`: real lamps (the ray-traced renderer lights the street with them): 0–4 per building, colour × strength like `(14, 8, 3.5)` for a porch lamp, radius 8–20 m, 60 for a big flood light. Emissive surfaces glow but cast no light.
- Detail levels: `make(lod)`; 0 = seen from the road at 5–50 m, 1 = up to ~250 m, 2 = to the horizon. Triangles (hard limits): house 7,000 / 1,200 / 60; mid-rise building 9,000 / 1,500 / 80; skyscraper 14,000 / 2,500 / 300; big landmark 30,000 / 5,000 / 600; prop 2,500 / 300 / –; tree 4,000 / 700 / 12. All levels must have the same silhouette, colours and window pattern, so that switching is not seen. Level 2 must not lose roof shape.
- Flat walls are two triangles: windows, floors and panels of high buildings come from the materials, not from geometry. Spend triangles on what breaks the silhouette and what is near the street: ledges, balconies, canopies, roof edges, stairs, railings, pipes, air conditioners, signs.
- No two models may be the same box with another texture: vary plan, height, roof, setbacks, entrance, balconies, colour. The colour given per vertex multiplies the material; SIDING kinds 0, 1, 3, 5 and VPAINT are also multiplied by a random colour per placed copy (the wall tint), so give those near-white vertex colours.
- Seeds: use your own `random.Random(n)`; results must be the same on every build. Names: lower case letters and digits, ≤ 20 characters, unique over all packs: start them with your pack's prefix.
- Reality first: weathering, clutter, slight irregularity; nothing floating, no gaps between parts, no faces in the same plane (they flicker: keep ≥ 1.5 cm apart), no back faces visible.
- Only invented brands. No copied pictures. No downloads.

## Materials (`MAT` in tools/make_assets.py; shaders/1_common.metal shows each one). uv is in metres unless noted; `par` is the parameter
| name | par | what |
|---|---|---|
| CONCRETE, ROOF | – | cast concrete, flat roof felt |
| SIDING | 0 horizontal boards, 1/3 render, 2 vertical timber, 4 metal sheet, 5 brick tiles, 6 stucco | house walls |
| WOOD | 0 any timber (colour), 1 vermilion lacquer | beams, posts |
| KAWARA | 1 tiles with courses (uv along the slope), 0 plain ridge | roofs, any colour |
| THATCH | – | thick straw roof |
| STONE | 0 castle wall of big fitted stones, 1 squared ashlar, 2 paving slabs, 3 rubble river wall, 4 cobbles | |
| SHOJI | glow strength 0–60 | paper screens and lanterns: warm, with a wooden lattice every 0.3 m when uv is in metres; vertex colour tints |
| HOUSEWIN | `housewin(w, h, seed)` | one window pane with a lit or dark room behind it, uv from its lower left corner |
| SHOP | seed | shop front 4.4 m high with goods, uv y from the ground |
| OFFICE, APARTMENT | seed | older concrete buildings; rows of 3.5 m from y = 4.4 |
| CURTAIN | `curtain(style, seed, tone)` | futuristic glass front, uv in metres, y from the ground. Floors are 4.0 m, bays 1.5 m; keep heights and widths to multiples. Styles: 0 flush glass, thin joints; 1 ribbon windows between metal bands; 2 vertical fins; 3 diagonal grid (bays of 6 × 8 m); 4 cyber: dark glass with glowing lines between floors; 5 screen of small dots; 6 hotel: one window per 3 m bay; 7 deep concrete grid. Tone of the light at night: 0 blue, 1 cool white, 2 warm, 3 mostly dark. Vertex colour tints glass and metal |
| METAL, GALV, VPAINT, RUST (0 flat, 1 corrugated) | METAL: glow | painted metal, galvanised steel, gloss paint, rusted steel |
| GLASS, EMISSIVE (par = brightness 10–120, vertex colour), LAMP | | clear dark pane, light source |
| SIGN | brightness 20–60 | picture from the sign atlas: `uv=sign_uv(kind, i)` with kind 0 vertical neon 1:4 (16), 1 horizontal 4:1 (16), 2 billboard 1:1 (4), 3 road sign 2:1 (4) |
| BARK, LEAF (0 plain, 1 needles, 3 leaf cluster; far silhouettes cut out of one card: 4 conifer, 5 broad crown, 6 pine; under snow: 7 a fir bough with side twigs and needles, 8 leaf cluster. On 7 and 8 the shader lays snow wherever a face is seen from above) | | plants, see `cedar`, `broad` in tools/make_assets.py |
| ROCK, SAND, SNOW, BALLAST, WATER, FALLS (uv.y runs down the fall in metres) | | nature |
| RUBBER, PLASTIC, SIDEWALK, SCAN (layer) | | |

Useful parts in tools/make_assets.py (`A.window`, `A.window_flat`, `A.walls`, `A.roof`, `A.gable`, `A.slab`, `A.vehicle`…) may be used, not edited. tools/world/kit.py is shared: do not edit it either.
Look at your work: build, render from several sides by day and by night, all three detail levels, and correct what looks wrong or toy-like before you report.
