# Neon Shuto: state

Racing game for Apple Silicon Macs. Own engine in C++20 / Objective-C++ on Metal, no game engine. Surfaces, clouds and a few street objects are scans, see Scans.
Roads and land come from `assets/map/map.bin`, compiled from the drawn plan (see Map). Signs and audio are generated at launch. Models come from
`assets/models.nsm` (`tools/make_assets.py`) and `assets/packs/` (`tools/world/*.py`), all built in Blender. Needs macOS 15 or later and a GPU with ray tracing.

## Run

    cmake -S . -B build && cmake --build build -j8
    open "build/Neon Shuto.app"

The app is self-contained and runs from any drive. Only the settings (a small text file in Application Support) are stored on the internal drive.

Default controls: the table in [README](../README.md). `src/controls.*` holds them: the window code of each system only reports codes (`Devices::key`, `set`, `stick`, `move`), and `Devices::read` turns them into `Input` with the player's bindings and dead zones. Menu navigation is fixed.
F9 shows debug views. The Mac reads every controller through Game Controller and shakes it through Core Haptics; Windows uses XInput for Xbox and Raw Input with `readSony` for PlayStation controllers (no vibration there).
Steering wheels: `Wheeling` in `controls.*` learns which axis is what (`wheel_axis.*` in the settings file, `--ui wheel` shows the screen); the window code delivers raw axes, IOKit HID on the Mac, DirectInput 8 on Windows. Force comes from `Car::align` (the pull of the front tyres). On the Mac the older Logitech wheels and the T300 take force commands. A T300 without a driver is `T_ASLEEP`: `wake` in `main.mm` switches it over, and if that fails `readT300` still finds the pedals. Written from the sources of Linux's drivers, not yet tried on a real T300. `--pads 60` prints what a connected wheel sends.
The title screen offers Shuto Circuit (3 laps), Bayshore Expressway (1 lap), free roam, the garage (10 cars, 9 paints, 8 colours of underglow; `CarType::paint` is the colour a car is put in when it is chosen, `Game::wore` the one to go back to), the map and settings.

## Layout

- `src/geometry`, `track`, `physics`, `synth`, `settings`, `controls`, `nav`: portable simulation (480 or 960 Hz), engine and effect sounds, settings table, keys and controllers, route finding.
- Driving in `physics.cpp`: two modes, `Car::assist` 0 simulation (default) and 1 assisted (the old Sport mode is gone); ABS in both (setting), clutch open while the handbrake is pulled so the revs follow the throttle, manual gearbox (gear 0 neutral, -1 reverse), nitro (`Car::nitro`), slipstream (`World::draught`).
- In simulation the handbrake locks the rear wheels, harder the further it is pulled (`Controls::pull`), and nothing helps the slide. Drift setup (`Car::drift`): rear drive, a third more lock, a stronger differential. Every car but the KOBAKO then holds a slide on the throttle. H-shifter and clutch: `gate`, `footClutch`.
- In assisted driving the handbrake drags the rear tyres instead of locking them, and in that slide the wheel sets how far the tail hangs out: the block `if (!sim && hb && nc >= 3 ...)` in `stepCar`. `physics_test` steers such slides with every car. For four seconds after it (`slideT`) the steering help also works against the growth of the angle; without that, holding opposite lock spun the car the other way. `Car::carry` keeps the car going the way it went when the slide began and only then lets the path bend towards the nose.
- Computer drivers never break guard rails (`World::smash`) and slow down when they run wide (`aiDrive`).
- Arrows on the road: `nav.cpp` `ahead()` plans the speed for the bends and closed crossings from the car's real brakes; other cars do not count, on the owner's wish; `life.cpp` draws them. They know nothing of red traffic lights. Settings `road_arrows` and `road_guide`: arrows, or one thin white line made of the same arrow model, squeezed and laid end to end (instance `color.w` 1 makes it white), so the world mesh and its baked light stay as they are.
- Underglow (`S_GLOW`): eight small moving lamps under the player's car in `Game::fill`.
- Slipstream: `Game::particles` lets white wisps (particle kind 1.3, drawn out along their way) stream off the edges of the car in `Car::towBy`.
- Hard crashes: `Car::crash` is the speed lost into a wall in one step. Over 100 G, or over 34 m/s lost within moments of driving 55 m/s, `Game::wrecked` runs for four real seconds: fireball, sparks and wreckage in `Game::particles` (particle kind 1.1 is fire, in `partVS`/`partFS` and `basic.hlsl`), slow motion, its own branch in `Game::camera`, then `rescue` and `heal`.
- Nitro: flame streaks and a weak lamp at the exhaust, a little more edge blur.
- Pedals: `Wheeling::press` learns one axis at a time (`--ui pedals` shows the page); `any()` is true for pedals without a wheel.
- Tunnel portals: `portal()` in `world.cpp` looks for a road overhead and keeps wall, frame and sign under it; `mouths` in `terrain()` closes the ground beside the tube.
- Rain on glass: `glassFS` asks the rain map whether the car stands in the open; for the player's car also `Game::roofed`, faded in `Frame.loose.w`, which dries the lens and the dashcam as well.
- The map: `aimAt` is the marker, `aimed` means it is on no place but at the nearest road point `aimP`. Only the player closes the map.
- Sense of speed: settings `speed_shake`, `speed_blur`, `speed_view`, `speed_wind`.
- `CARS` in `physics.cpp`: every car's name, body, engine note, weight, wheelbase and drive split. Their models: see Cars.
- `src/track.cpp`: loads the map file (roads, land, regions) and works out rails, road ends and the ground under a wheel.
- `src/world.cpp` (land, roads, bridges, water, rail lines), `src/places.cpp` (buildings, plants, furniture, landmarks), both on `builder.h`; `src/life.cpp` (traffic, trains, level crossings, turbines); `models.cpp`, `atlas.mm`: cars, signs. `scene.cpp` loads models,
  splits the world into clusters and sorts placed props into tiles.
- `tools/make_assets.py`: `Blender -b --factory-startup --python tools/make_assets.py [-- --preview out.png name1,name2]`. Material numbers must match `enum Mat`.
- `src/renderer.mm`, `shaders/`: the frame. `src/shared.h` is included by both C++ and Metal.
- `src/game.cpp`: rules, cameras, particles, weather, HUD, menus, map, garage. `src/cinema.cpp`: race intro, replays, photo camera. `src/audio.mm`: sends `synth` to the speakers. `src/main.mm`: window, display modes, input, tools.

## Profile, overtaking, online

- `src/profile.*`: experience, levels, roads found (pieces of 50 m), best times, achievements, and `Overtaking`, the points for close and fast passes: every pass raises the multiplier, the run is banked after 7 s without one and lost in a crash. Drifts count the same way: over 12 degrees of slip and 32 km/h, from 0.6 s on, and only over ground not already drifted over in the same run, so circles are worth nothing. `S_POINTS` and `S_VPOINTS` switch the points and their sound off; achievements still count. The profile is text, one fact a line. Two versions always merge: totals count per copy of the game and only grow, bests only get better, unknown lines are kept. New facts must be of the kinds `sum`, `low`, `high` or `done`, or old games and servers cannot merge them.
- Achievements are `Profile::goals()`, repeated in `online/lib/game.ts` (a test compares them). `secret` ones show as HIDDEN until done; `Game::feat` measures what goes on for a while (pushed by a train, in the air, on the roof, backwards).
- `src/badges.*`: the pictures and banners, drawn by code as triangles. A badge's place in its list is its number for other players and the server: new ones only at the end. What is worn is the fact `high wear`. After a change: `build/game_test --badges online/public/badges`, and the lists in `online/lib/game.ts`. All of a page of banners needs up to 130000 corners (`MAX_UI`, `MAX_MARKS`).
- `look` carries car, paint, glow, picture and banner; games before 0.2.0 send and read three. Others on the map come from `Online::rivals`, not from the cars, so they show in every menu. `Game::chase` keeps a route to one of them up to date.
- `src/online.*`: account, rankings, other players, races. The system's part is behind `Link`: `net.mm` on the Mac, `net_win.cpp` on Windows. The game never sees a password: it shows a code that is approved on the website. `src/together.cpp` ties this to `Game`.
- The other players stand in slots of `World` like any car. Who is in a menu, in photo mode or away is a ghost: no collisions, drawn with 42 % of its pixels (`gFSGhost`).
- `Online::SERVER` names the test server. `NS_SERVER` and `NS_LIVE` name one for tests; `--online folder` takes the profile and sign-in from that folder.
- `online/`: the website and the live server, see `online/README.md`.
- Anonymous statistics: `Tally` in `src/online.*` keeps sums in `statistics.txt` beside the settings and sends them every 10 minutes, without the sign-in. The file remembers the last day it counted, so the server is told "first start this week" and never who it was. Only a real window counts (`Game::intros`), no tool or test. New names go into `online/lib/tally.ts` too, and what is sent must match the privacy page.

## Scans

- `scans/` (620 MB, needed only to rebuild): 39 scans from Poly Haven and ambientCG, all CC0: free for commercial use, no credit needed. The game itself needs only `assets/surfaces` (92 MB) and `assets/models.nsm`.
- `tools/make_surfaces.py [-- layer numbers]` (in Blender, needs ffmpeg) evens out brightness and colour cast and packs each scan into three pictures. 90 to 93 are the skies. Layer numbers are `enum Layer` in `shared.h`; layers 3, 4, 6 and 7 are still drawn by `genTex`.
- `texA` stores the square root of colour (use `triA`, `ground` or `unroot`), except layers 6 and 7, which are plain noise. `ground()` hides repeats by blending two shifted copies.
- `scanned()` in `make_assets.py` thins out a scanned object; it is drawn with `M_SCAN`, whose parameter is the layer. The fern's outline comes from its roughness picture, because the JPG has no transparency.
- Skies are maps of cloud thickness and shade (`cloudMap`), lit by the game's own sun. Cloud shadows on the ground still use noise and do not match the picture.
- The plaster scan peels badly, so only one house in six wears it.
- Wear (layers 31 to 39): `facade()` faces one block of flats in six with brick, SIDING kind 5 is brick (30 % old brick), `cracks()` flakes concrete walls, `rust()` peels and rusts sheet metal, METAL with param 0 has chips and scratches, guard rails are brushed and rust in places, clear coat has hairlines. `brickTone()` keeps the colour of the wall and takes only light and dark from the scan, unless the wall is red.

## Grass and undergrowth

- `src/grass.h`, class `Meadow`: worker threads scatter plants over the triangles of `M_TERRAIN`, square by square as the camera comes near, always the same in the same place. Nothing is stored in the map, and nothing collides. Not on roads, paving, plots (`Scene::lots`), colliders, gravel, rock, snow or sand.
- Tufts: squares of 16 m, drawn as instances by `grassVS` and `gFSGrass` in three levels of detail (`makeTuft`, 30 to 7 blades). They thin out and shrink with distance by rank; `Meadow::keep` and `grassVS` must use the same curve. They bend in the wind and lie flat under the player's car.
- Undergrowth: squares of 32 m up to 150 m away: ferns, bushes, broad leaves and tall grass from `nature.nsm`, dense where the ground says forest. They join the lists of the props.
- Neither takes part in ray tracing: no shadows or reflections of their own.
- Setting "grass" (`S_GRASS`, off, near, normal, far: 0, 45, 70, 100 m), part of the presets; Low has none. The basic Windows renderer has no grass.
- `World::still` is read by those threads: never change the grid of the colliders while driving. `--bench` measures "grass" and "undergrowth" on their own.

## Frame

Acceleration structure, fog, G-buffer, direct light with a shadow and an occlusion ray, one reflection ray, temporal and
spatial denoise, composite, rain, MetalFX temporal upscale, motion blur and depth of field, bloom, tone map and HUD.
Occlusion is traced on alternating pixels and fog on alternating cells; history fills the gaps.

Dynamic resolution reacts to missed refreshes, not GPU timestamps. Timestamps include other apps and clock scaling and misled it.

## Map

7 x 7 km, drawn after `docs/reference` (region sketch and road sketch, 5 m per pixel). To change it, edit `tools/world/roads.txt`, then:

    PY=<Blender's python>; $PY tools/world/mapfile.py [picture.png]   # about 6 minutes, writes assets/map/map.bin
    build/map_test assets/map/map.bin && cmake --build build && ctest --test-dir build

- `biome.py` regions, `plan.py`/`net.py` roads, junctions, interchanges and side streets, `height.py` land and road heights, `mapfile.py` everything into one file.
- Road kinds: autobahn, highway (both without any level junction), main, small, ramp, ring (roundabout), rail, river. Main and small roads reach a motorway only by ramp.
- `height.solve` keeps roads apart in height, within a grade and within a crest radius for their speed. The `far` rules hold the same limits over 24, 72 and 216 m; without them it never converges and cars take off over motorway bridges.
- `height.erode` cuts gullies into the high mountains; it leaves 45 m around every road alone.
- `courses.py`: the two places made for driving. The oval speedway (2,165 m round, banked bends) and the drift road Tsuzura Touge with its hairpins. It clears the streets and houses in the way, lays the roads and seats the land under them; `flatten()` turns the ground in and round the oval to grass.
- `net.connect` leads blind side streets on: in a bend into another blind one, or square into a road nearby, never tighter than 15 m, steeper than the land allows or close to a motorway. Of 311 blind ends 30 are left: map edges and streets shut in by a motorway, water or a slope. Main and mountain roads that ended blind (`[late]` in `roads.txt`) are joined last, along a path searched on a 10 m grid in 16 directions (`wind`) that keeps to land, to the slope and clear of itself.
- The Coast Line merges into the Loop Line at ground level under the West Kaigan Highway (`net.build`); its far end has buffer stops (`railway()` in `world.cpp`). Where the two lines come together they share one enclosure: fences inside the other line's fence are left out, and a mast that would stand in the other tracks becomes a wide one over both lines (`portal(h, id)`). Bridge piers keep off railways. Stations (`places.cpp`) climb with their line and stand where it swings 60 cm at most over their length. A road that crosses a railway right beside a motorway goes over both.
- Regions: neon city (neon signs in about a third of it), modern houses, suburbs, coast, nature, traditional, hills, high mountains, lake. `Game::daylight` grades each one.
- Edges: sea in the west, mountains elsewhere, continued 5.6 km beyond the map.

## Open world

- 530,000 props are drawn instanced with up to three levels of detail. Only props near the camera (at most 700) take part in ray tracing.
- Leaves are cut out in `gFSLeaf`; rays still see whole cards.
- Rain cover is a 1024 m map that wraps around and traces only the strips that come into view.
- Baked light: a fine probe grid in the city, a coarse one that follows the terrain (and the road inside the tunnel) elsewhere.
- Barriers are chains of rails, not boxes: separate boxes made cars stop dead at their joints.
- The ground beside a road is one line, `Track::beside()`, used by both the drawn strips (`road()` in `world.cpp`) and the physics (`Net::ground`). Asphalt wins over shoulders, shoulders of neighbouring roads blend, land counts where it is higher. `track.cpp` shapes the land to match: `press()` under the roads, then banks and embankments, then `decks()` marks what now hangs in the air as bridge. `map_test` counts steps beside the roads, `physics_test` drives along the verges.
- Tunnel mouths (`portal()` in `world.cpp`): the wing walls go on the side away from the twin carriageway.
- Town streets climb and fall with low hills made in `height.py` (kept flat round the interchange at (-765, -413), whose ramps would get too steep). `net.py` adds roads on another level: Ginza, Harbour and Museum Flyover, Central and Akiba Tunnel. `structures()` in `mapfile.py` decides what is bridge and what is tunnel.
- Car parks (`Scene::carParks`): `siteCarParks()` in `places.cpp` finds the sites and levels the land before the mesh is built, `carPark()` builds them in five kinds: RAMPS (straight ramps between floors), DRUM (one spiral tower), DRUMS (one tower up, one down), ROUND (the floor itself winds up), HALL (wide underground hall with several ways in and out). Six looks set walls, colours, pillars, lamps and the front. Few stalls are taken, so that one can drive fast. Each kind writes the routes a car should manage into `CarPark::ways`; `--check` drives them. Floors are `Net::paved` entries with a slope (`g`), or a ring piece (`r` > 0, `holds()`): `deck` has others above or below it, `pit` lies under the land, which `Ground::terrain()` cuts open above it. `Net::ground` gives the highest floor not above the asker, so always ask with the height you are at; `Net::ceiling` gives the underside of the next one. `Game::indoors` keeps the outside cameras on the car's own floor, in replays too.
- Speedway: `Track::bowl` says on which side the outside of a banked oval lies. Its height at a point is `p.y + r.y * d`, not the height of the middle: anything that compares heights with a road (`ground`, `covers`, `shuts`) must use it, or the wall 4.5 m up is lost. The wall stands only outside, an apron (`APRON`) runs inside.
- `Track::quiet`: no traffic, no houses, no wires. Used by the speedway, its drag strip and the drift road.
- Bonnet camera: `loadCars` measures each car's bonnet and nose (`CarModel::bonnet`, `nose`), the camera is placed from those, not from one fixed offset.
- Faces of thin walls must lie apart, because nothing is culled in the G-buffer: `apart()` in `tools/make_assets.py` moves faces that share a plane, `jamb()` in `tools/world/midrise.py` gives openings a real depth.
- Level crossings: the barriers stand square to the road, as far back as every part of them, raised or lowered, needs to clear the trains (at least 2 m of air). An arm is not a placed prop: its collider (`Crossing::arm`) lies far above the world while the arm is up, its break has `Stuff` ARM and an id below -1 (`Scene::armId`), `snapped` hides it.
- Traffic follows its lane without tyre physics until something hits it, then it becomes a free body. `World::clearOf` finds how far aside it must keep to pass parked cars and wrecks; it slows down to be across in time, lets oncoming cars go first, and stops where there is no way past. `turnAt` knows the next turn before the car gets there, so it signals (`Car::signal`, 1 left, 2 right; `Game::winks`).

- Unpaved paths: roads whose name ends in " Path" (`Track::dirt`), 34 of them, 15 km, in the woods, the old town and the hills (`wild` in `net.connect`). `road()` in `world.cpp` draws them as terrain (`M_TERRAIN` with 8 added to its parameter) with two wheel tracks and a grass strip. Grip is .80 of the road's, no traffic starts there, routes avoid them, both maps draw them brown.
- `World::nearby` knows what lies up to 3 m outside a cell of its grid. Whoever looks further has to ask at more than one point.

## Districts

`places.cpp` decides by region and place which style a street has (`style()`): modern, Heisei suburb (`h`), older mixed suburb, fishing village, villas, old town, farms. Each house of the pack `homes` gets a plot of its own (`home()`, `plot()`): fence, drive, garden and what belongs to that style. `tint()` keeps the colours of a district to one main colour (60%), a second (30%) and an accent (10%). `fresh()` prevents the same house nearby, `shop()` keeps shops of one kind apart and beach bars at the sea.
A house family has 5 or 6 variants (letters a to f): mirrored, one storey more or less, other porch, roof or windows.
The Heisei suburb has six families of six (`hohs1` to `hohs6`): hipped roof with a lower roof over the entrance, gable to the street, two wings, one storey with a veranda, late cube under a single slope, two generations. All use the same ivory, brown tiles, dark roofs, bronze frames and a little wood.
The brick quarter is off the map but kept: source `tools/world/brick.py`, models `assets/shelf/brick.*`, which the game does not load.
`BLEND=build/heisei.blend tools/world/build.sh homes hohs` saves the 36 houses as a Blender file for texturing: one named material per surface and colour, 1 UV unit = 1 m on walls, wood, concrete and slates (roof tiles 0.78). In the game slates are brick tiles stretched by `shingle()`; the file undoes that.
`turns()` reserves what a long vehicle sweeps over at each street end before anything is placed, along the curve of `World::leave`; change both together.

## Cars

`tools/cars/<car>.py` describes a car as a distance field with drawn outlines for windows, lamps and gaps; `kit.py` turns it into a mesh with three detail levels, `cabin.py` furnishes the inside. `tools/cars/build.py [names]` (Blender's Python, no Blender) writes `assets/cars.nsm` and `assets/cars.txt`; the text file holds the seat, dashboard, axles and wheels of each car, read by `scene.cpp`. `look.py` renders one.

- A car faces -z in the game and +z in `tools/cars`, where x still points to its right: pictures on displays run from right to left there.
- `Part` in `shared.h` numbers the materials, `carPart()` in `1_common.metal` draws them. The body needs its real size in `CARS` (`physics.cpp`).
- The makes are invented: no badge or name of a real one. The pictures they were drawn after are not in the repository.

## Light, wreckage and film

- `Game::daylight` puts the sun and moon where they stand over Tokyo in late October; `Frame.key` is whichever lights the scene. The daytime sky is a small lookup table (`skyLut`). Daylight probes are baked once as sky visibility and scaled by the sky, so the clock can run freely.
- Grading follows the light (`Frame.grade`), setting "Colour style". Lamps switch on by dusk (`lampOn`).
- What can break has a `Stuff` and a `strength` (closing speed in m/s). Bridge and tunnel walls and buildings are SOLID; utility poles shear off and their cables vanish with them (`Scene::ties`); small rocks burst (ROCK), bamboo fences shatter (PANEL), traffic lights and sign masts shear off like lamps (POLE; their lenses belong to the prop and go dark with it); every tree breaks, thicker trunks needing more speed (`TREES` in `physics.h`, about 15 to 50 km/h). Street lamps break and go out (`Scene::lampLog` links a lamp to its lights); lamps on bridges stay. `World::mend` puts things back after ten minutes (`MEND`), once they are out of sight.
- Water (`World::waterAt`, step of `Car` in physics.cpp): the car wades (`Car::wade`, share of its height under water), floats, paddles on at up to 19 km/h, fills up (`Car::soak`) and sinks after about 8 s. Covered for .3 s, `Game::update` fades to black over a second, puts it on the nearest road and fades in (`drown`).
- F1 (`A_HIDE`) hides the interface and the road arrows (`Game::bare`), but not the white line; menus, replays and the finish still show.
- A `Model` starts with its pure window triangles (`solid`), which are left out of the G-buffer and ray tracing; `glassFS` lays the panes over the picture.
- Replays store 30 poses a second for 55 s and the moments things broke. They never touch the simulation: cars, wreckage and damage are restored afterwards, and `--soak` checks it. Traffic cones are not replayed.
- Pictures from the photo camera go to `Pictures/Neon Shuto`.
- `Music` in `synth.cpp` is generated; `AudioParams.mood` decides how many instruments play.

## Settings

"Dashcam" (`S_DASHCAM`, off by default, `Frame.loose.z` in the shaders): `dashcam()` in 5_post.metal replaces the last pass: lens distortion, soft smeared picture, glow, stars and wiper smears round lamps, crushed blacks, sodium tint at night, black shade and a burnt-out sky by day. `dashGrade()` turns light into screen values; the picture is then diffused: neighbours that look alike flow into each other, strong edges stay, colour spreads wider than brightness. No blocks: the owner found them far too pixelated. By day `composite` also takes 45% off the light in the shade and half off signs, and `Game::fill` nearly switches off headlights outside tunnels (`sunk`). `Game::applySettings` also draws at 64% of the resolution and caps shadows, reflections, fog and detail, whatever the other settings say. The basic version has a shorter one in basic.hlsl.
Texture filter, shadow, occlusion, reflection, fog and water levels are compiled into the shaders; a change rebuilds them in the background and swaps them in.
Not built: tessellation and texture streaming. Surfaces are computed from small tiling textures, so everything fits in about 1 GB and there is nothing to stream.
NVIDIA Reflex and DLSS (in the Windows version) and exclusive full screen do not exist on a Mac; "Low latency: on + boost" starts each frame as late as possible instead.

## Windows

DirectX 12 with ray tracing, the same picture as here, and a basic version on Direct3D 11 for cards that cannot do that. State, setup, measurements and what was not tested: [windows.md](windows.md). `Build for Windows.cmd` in the main folder fetches the tools and builds it on any PC.

- On a Mac: llvm-mingw, `T` is its folder. `cmake -S . -B build/windows -DNS_PORTABLE=ON -DCMAKE_SYSTEM_NAME=Windows -DCMAKE_CXX_COMPILER=$T/bin/x86_64-w64-mingw32-clang++ -DCMAKE_RC_COMPILER=$T/bin/x86_64-w64-mingw32-windres -DCMAKE_EXE_LINKER_FLAGS=-static -DNS_DXC=<folder with dxcompiler.dll> && cmake --build build/windows -j8 --target pack` makes `build/windows/Neon Shuto Windows.zip`.
- `src/main_win.cpp`: window, keys, mouse, XInput, WASAPI, settings, log (`%LOCALAPPDATA%\Neon Shuto\log.txt`, shown in a message box when it stops).
- `src/renderer_basic.cpp` + `shaders/basic.hlsl`: class `Renderer` without ray tracing: 4x MSAA, three shadow cascades, lamp grid, fog, particles, interface. It draws only through `src/gpu.h`; `src/gpu_d3d11.cpp` is that on Direct3D 11.
- Missing in the basic version: ray-traced and wet reflections, baked light, HDR, upscaling; their settings are shown but do nothing.
- `cmake -S . -B build/portable -DNS_PORTABLE=ON` on the Mac runs the same tests with `src/vec.h` instead of Apple's simd.

## Tools (no window needed)

- `--check`: finds anything solid standing on a road or in the space of a train, then drives every road in the middle and along both edges looking for sudden stops. Run it after every map change. It also drives 540 cars of traffic for two minutes, with the level crossings closing, and one car along every route of every car park, and every car flat out round the speedway. `NS_TRAFFIC=1` does only traffic and car parks, `NS_GARAGES=1` only the car parks (3 s), `NS_LAPS=1` only the speedway, `NS_SPACE=1` only the search for things in the way (6 s); `NS_WHY=1` lists what stands near a car that got stuck. The app reads its own copy of `map.bin`: build before you check or bake.
- `--intro` films the start, `--replay s` plays the last stretch back for s seconds, `--hour h` sets the clock, `--steer s t` drives by hand from second t, `--from x z degrees km/h` starts on open ground there, at full throttle straight on; `NS_UP=m` starts on the first floor or road below that many metres above the land.
- `--pads [s]`: every button of an imaginary controller through the whole input code, then live values of connected ones. `--press action s` (names as in the settings file) holds an action from second s in a `--shot`, `--drag x y` turns the camera with the right mouse button.
- `--soak`: replays, a finished race, then ten simulated minutes of random driving and menu keys; fails on NaN, falling out of the world or too many instances.
- `--roam 0-11` or `--course 0-1` with `--shot` and `--pace` picks the place.

- `--shot out.png [--t s] [--cam 0-6] [--at x y z tx ty tz] [--title] [--finish] [--size w h] [--debug n] [--set key value] [--ui map|pause|photo|garage|binds|settings0..6] [--go place] [--scratch] [--near model n distance angle] [--cloud 0-1]`
- `--bench [--t s]`: time per pass. "undisturbed" is the fastest tenth of each pass; the MetalFX line reads too high (idle clocks). Then ten stretches at full load, and whole frames with one pass after the other left out (`Renderer::skip`), turn by turn: what a pass really costs, whatever else the computer does.
- `--pace [--t s]`: 60 Hz deadline test with dynamic resolution on.
- `NS_AUTOSTART=1 NS_LOG=1 NS_MUTE=1`: the real window with the AI driving. It renders nothing while hidden or on another Space, unless `NS_HIDDEN=1` and VSync is off. `NS_SETTINGS=file` uses another settings file.

## Learned the hard way

- MetalFX wants `jitterOffset = +jitter` here. The other sign still looks plausible but leaves edges jagged.
- `visRaw` is 8-bit unsigned: 0 marks "no occlusion sample", values are stored as `ao * .9 + .1`.
- Skipping work on every second pixel saves almost nothing by itself: the idle threads wait for their neighbours in the SIMD group. Run the two halves of the chessboard as separate, packed dispatches (`chess()` in `4_light.metal`, `dispatchHalves`).
- The same program measured seven times in a row gave 4.5 to 9.3 ms for one pass (heat, other programs). To judge a change, switch it on and off from frame to frame inside one run.
- The stored light (`assets/baked/world.nsl`) belongs to a fingerprint of the mesh, index order included. The cars are loaded last and do not count (`Scene::fixedV`, `fixedI`). Reorder anything else and the game falls back to rougher light, saying "no baked light for this world".
- More early-outs in the light loop made it slower (SIMD divergence).
- The MacBook Air throttles: the same frame went from 17 to 29 ms after a few minutes of benchmarks. Test with a long `--pace`.

## Performance

- Hidden by buildings: up to 24 nearby buildings (`Scene::occluders`, exact boxes) hide clusters and prop tiles when all eight corners of a box lie behind one and the same block (tested with up to nine planes per building). City: 968 clusters drawn becomes 320, about 13% less G-buffer time. `--no-occlusion` turns it off; seven views were compared, six identical, one within normal run-to-run noise.
- Also in: instanced props with up to three detail levels, frustum culling per cluster and tile, baked light probes, dynamic resolution with MetalFX, sun rays of 140 m for reflections and 180 m for haze, window reflections traced only within 45 m, lossy GPU compression of the surface textures (63 MB less in all), particle and debris pools reserved once (3000 and 320).
- Measured and left alone: simulation, AI included, is 0.07 ms per frame; far props are 0.01M triangles in the city and 0.02M in the forest, so impostors would save almost nothing; everything fits in 900 MB, so nothing is streamed.
- Mirrors (setting `mirrors`): the glass (M_GALV, param 1 + car) is aimed at the driver's eye in `mirrors()` in models.cpp and lies at the end of a high car model (`Model::mirror`). It is drawn last in the G-buffer by a pipeline of its own (`gFSMirror`): inside the car shader the ray code made every car pixel slower. It traces one ray (RAY TRACED) or two (HIGH) per pixel and stores the result as light the surface gives off, so no denoiser touches it, with the motion of the mirrored image. SIMPLE shows sky, road and the lamps of the cars behind without rays.
- Exposure: a car right in front (2 to 16 m) hardly counts in `autoExposure` and holds the exposure the more of the picture it covers; the own cabin counts 12%. The player's headlights also dim towards such a car (`dip` in `Game::fill`).
- Reflections (setting "ray traced"): every second pixel per frame, cars every pixel; `temporal` fills the gaps (alpha -1 in `reflRaw`).
- Tried on the big map and dropped, no measurable gain: thinning distant trees (0.7M triangles fewer), drawing only the painted marks in view, 48 or 96 hiding buildings. The G-buffer has no single expensive group: buildings, props, leaves and cars cost about the same each.
- `--bench` also prints simulation and encoding time, triangles per detail level and how many boxes buildings hid. The chip has no fan: compare versions by alternating runs, never one after the other.

- What is automatic follows the preset (`Settings::level()`, the nearest one if single options were changed): the 3D resolution (`AUTO` in `applySettings()`, Mac .50 .54 .56 .56, Windows .67 .80 1 1) and on the Mac the size of the finished picture (1, 1.1, 1.25, 1.25 times the points of the window). Where no option traces rays (`Quality::rays()`, `Q_RAYS`), as on Low, the structure for them is not built, and panes and haze do without.

## Versions and releases

One number: `project(NeonShuto VERSION ...)` in `CMakeLists.txt`. The menus (`Game::VERSION`), the Mac bundle, the properties of the Windows program and the release take it from there. 0.x is the open beta: the last figure for repairs, the middle one for something new.

To release, with the owner's yes: raise that number, write a section `## <version>, <date>` in `CHANGELOG.md`, push, start the workflow "Release" by hand once and try its two zips, then push the tag `v<version>`. The workflow builds both downloads, tests them and publishes them with that section as text. Their names never change, so the links in the README (`releases/latest/download/...`) always lead to the newest. A release marked as a pre-release would not count as the latest there.

Microsoft Store: the job `store` of the same workflow turns the Windows zip into `NeonShuto-Store.msix` with `tools/windows/store.ps1`, installs it on GitHub's machine and starts the game from it. The Store signs it, so players get no SmartScreen warning; it is uploaded by hand in Partner Center. The repository variables `STORE_NAME`, `STORE_PUBLISHER` and `STORE_PUBLISHER_SHOWN` hold the three values of its "Product identity"; without them the package is for tests only. The Store takes no version starting with 0: 0.2.0 is package 1.2.0.0. Windows keeps new files of the packaged game in `%LOCALAPPDATA%\Packages\<package>\LocalCache\Local\Neon Shuto` and deletes them when the game is uninstalled; files the zip version left are read and written where they are.

Reports: `Game::report()` builds the link to the form `.github/ISSUE_TEMPLATE/bug.yml`; its parameters are the ids of the fields (`version`, `system`, `place`), so keep them the same. The window code opens `Game::link`. `docs/images/social.jpg` is the picture for shared links; it only counts once it is uploaded in the settings of the repository on GitHub.

## Status, 2026-12-28 (test server, statistics, released with 0.2.0)

- New: a test server with Docker and Caddy runs, and `online_test` passed against it over the internet, with a restart of the live server. Anonymous statistics with a page for the owner at `/stats` (`OWNER` in `.env`).
- Passed: the four tests, 20 server tests, type check, lint, and the statistics from the game's own code to the page on a local server.
- An independent review of the statistics found eight defects, all fixed. The Windows version links.
- The T300 changes were reviewed independently (six defects, all fixed), but no real T300 has been connected on either system.
- Not tested: mail, Windows on a real PC, several people on connections of their own.

## Status, 2026-12-29 (profile screen, pictures and banners, drifts, players on the map, released with 0.2.0)

- New: everything about these under "Profile, overtaking, online". The test server runs it.
- Passed: the four tests on the Mac, the portable tests, 22 server tests, type check, lint, `online_test` with five players, `--soak`. `--soak` now also lets a train push a car for over a kilometre (`NS_TRAIN=1`: only up to that part).
- An independent review found nine defects, all fixed.
- Not tested: the profile screen with a real controller, the new screens on a real Windows PC, and whether `air2`, `roof3` and `g200` come up in ordinary play.

## Status, 2026-12-27 (overtaking, profiles, online, released with 0.2.0)

- New: everything under "Profile, overtaking, online". Two independent reviews (game and server) found 12 and 21 defects. All 12 are fixed; of the server's the points below are left.
- Passed: map, physics, audio and game tests in the dev build, game and physics tests in the portable one, `--check` (0 of 233,199 blocked, 0 sudden stops), Metal API validation with four others on the road, type check, lint (13 warnings), 16 server tests, the website build, `online_test` with five players and a restart of the live server, the attacks of the review repeated against the fixed server, 429 from the seventh wrong password on. The Windows version links.
- Left as they are: signing up tells whether an email address has an account; guesses at one password from many addresses are not counted together; a flood of false sign-ins also shuts out honest players behind the same address, not others; five real accounts can fill the server; the sign-in on the Mac is a file only the user can read, not in the Keychain.
- Not tested: a real server (Docker, Caddy, a domain, mail), delays of a real network, Windows on a real PC, the online menu with a controller only, whether an update of a live database works beyond the one step tried.

## Status, 2026-12-26, late night (grass, wear, grading, released with 0.2.0)

- New: instanced grass and undergrowth, nine scans for bricks, rust, scratches and cracks, a new grade: pale colours gain more than strong ones, half of the contrast on brightness alone, a soft glow in forests (`Look::glow`, `gradeMid.w`). By day the exposure also looks at the mean, so driving into the sun burns out less; some white haze is left.
- Cost, whole frames with a part left out (`--bench --t 3`, busy computer): grass about 1 ms, undergrowth 4 to 7 ms of 42 to 57 ms. `--pace --t 12` in the old forest: median 30.6 ms without, 33.5 ms with, no slow frames in either.
- `tools/hlsl.py` allows one `gradient2d` a statement, called G; it now stops at anything else. `art.zip` was exported again: it must hold every layer, and `renderer_basic.cpp` checks that.
- Passed: the four tests in both builds, `--check` (0 of 233,199 samples blocked, 0 sudden stops), `--soak`, Metal API validation, the Windows cross-build. Microsoft's shader compiler takes the changed shaders. An independent review found eight defects, all fixed. The chips in METAL were made stronger after these runs; that shader was only looked at.
- Not tested: Windows on a real PC, driving by a person.

## Status, 2026-12-26, night (three cars, released with 0.2.0)

- New: SHIROGANE (saloon), HAYATE 1.7 (hatchback) and TSUBAME C (seven-seater), `tools/cars/{saloon,hatch,van}.py`. Their shapes were fitted to photographs of real cars from the side, front and rear; badges, names and grille bars are our own. HAYATE and TSUBAME are as quick as the MIKAZUKI RS (0 to 100 in 5.0 s). A car can have a colour of its own (`CarType::paint`); Such a car keeps its paint to itself, the others share one (`Settings::choose`, `Settings::worn`, saved as `worn.N`). The race grid stays the first six.
- Lamps: `BOWL` glows with the lights, so use it for reflectors only and `BRUSHED` for the housing, or the whole lamp turns white by day.
- `road_arrows` is "on a route" by default. Files of 0.1.0, which have no line `file 2`, are switched over once.
- Two guard rails 1.9 m apart (motorways) threw a car to and fro when it changed carriageways (issue 1 on GitHub). `collideStatic` now lets the rail give way that the car is steered towards, at most 4 cm a step. `physics_test` covers it.
- The cars no longer count for the fingerprint of the stored light. The light in `world.nsl` is the old one, only the fingerprint in its header was replaced; a fresh bake differed from it by 2 bytes in size (random samples).
- Passed: the four tests in both builds, `--check` (0 of 233,199 samples blocked, 0 sudden stops, 540 traffic cars, all ten cars hold the banking), `--soak`, `--pads`, Metal API validation at night.
- Not tested: how the new cars sound (nobody has listened), Windows on a real PC.

## Status, 2026-12-26, later (explosions, pedals, portals)

- New: explosion and respawn after hard crashes, less bounce off walls at speed, pedals bound one by one and without a wheel, a fainter slipstream, a visible nitro. The portals under the Shuto Ring and the Museum Flyover no longer reach into the road above.
- `--soak` now drives 24 cars into houses at 230 km/h: all blew up and all stood upright on a road afterwards (`NS_POINTS=1` runs the map and this).
- Passed: the four tests in both builds, `--soak`, `--check` with all its parts, Metal validation on a picture of the explosion, the Windows cross-build.
- The mesh changed and `assets/baked/world.nsl` was baked again. `assets/windows/light.nsl` was not: that needs a Windows PC.
- Not tested: real pedals or a real wheel, how the explosion sounds (nobody has listened to it), Windows on a real PC. No independent review of this part.

## Status, 2026-12-26 (simulation, steering wheel, map marker)

- New: simulation as the default with a locking handbrake and a drift setup, Sport removed; steering wheels with force; dashboard camera; underglow; smaller arrows or a white line; a map marker for the controller; visible slipstream; dry glass under roofs. Settings pages longer than the screen scroll. How each works stands under Layout.
- `--soak` now also drives the map with a controller: 40 points, a route from each, trips to free points must end on that road (`NS_POINTS=1` runs only this). It found that `rescue` put a car on the verge where a road narrows; fixed.
- An independent review found ten faults, among them force on a wheel nobody was steering with and old pedal values after the finish. All fixed; the input ones have tests.
- `--ui aim` shows the map with a simulated stick, `--ui settings5-14` page 5 at line 14.
- `--bench` could not be compared: the owner was playing at the same time and the readings scattered from 16 to 84 ms.
- Not simulated: tyre temperature and wear, stalling the engine.
- Not tested: a real steering wheel (which way the force pulls can be turned round in the settings), a real controller, Windows on a real PC including DirectInput and the simple renderer's picture.

## Status, 2026-12-25 (rail fork, faster low presets)

- The fork of the Loop Line and the Coast Line has no fences or masts in the tracks any more. The new search along the railways also found a motorway pier on the Coast Line, two that reached into the Loop Line, and platforms up to 40 cm inside the coaches. All fixed; 12 stations instead of 13.
- Low on the High Pass (`--bench --roam 4 --set preset 0`, window of 1440x932 points, alternated twice with the version before, other programs running): 17 to 22 ms per frame before in most stretches, now 6 to 8 ms in one run and 8 to 15 ms (one stretch 25) in the other, on a hotter chip. Ultra is meant to be unchanged: 32 to 61 ms now, 38 to 72 before, too scattered to compare closely. Medium was measured once, 12.6 ms.
- Low draws 720x466 instead of 1008x650 pixels and is a little softer for it.
- Passed: the four tests in both builds, `--check` (0 of 233,199 samples blocked, 0 sudden stops, 540 traffic cars, 5 left the map as before), `--soak`, Metal API validation on Low in two scenes, the Windows cross-build. `world.nsl` baked again, reference pictures made again.
- Not tested: Windows on a real PC, the new shader lines in Microsoft's compiler, frame rates in the window itself while a person drives. Not reviewed independently.

## Status, 2026-12-25 (speedway, drift road, new car parks)

- New: Shiosai Speedway with stands, pits and a drag strip in the infield, in place of similar suburb streets; Tsuzura Touge in the mountains; six car parks of five kinds; framed mirrors and a bonnet camera fitted to each car; thin walls in the city given depth. The airport and the port are gone. Both new places are in the list of places in free roam.
- `--check`: 0 of 222,548 road samples blocked, 0 sudden stops, 540 traffic cars without a collision or standstill (5 left the map, as before), all seven car park routes driven without a knock above 0.4 km/h, all seven cars hold the banking flat out (166 to 288 km/h).
- `physics_test` found that the speedway's outer wall had no collision; fixed, see Speedway above.
- `--bench` on a hot chip, once each, not compared with the version before: speedway 21.6 ms, drift road 34.9, city at night 35.5.
- Passed: the four tests in both builds, `--soak`, the Windows cross-build. `world.nsl` baked again, `assets/windows/art.zip` and the reference pictures made again; `assets/windows/light.nsl` is not: that needs a Windows PC.
- An independent review found invisible ground outside the speedway's wall, two walls without collision in the garage with straight ramps, and the driving line in the middle of a street with traffic both ways. All fixed and tried again with its own probes.
- The models of the airport and the port are still in the packs (`landmarks.py`, `coast.py`), unused, in case the owner finds a place for them.
- Not tested: driving by a person, a real controller, Windows on a real PC. City buildings other than those on the owner's pictures were checked by a script, not by eye.

## Status, 2026-12-25 (Heisei suburb)

- The brick houses gave way to 36 Heisei houses, 2,200 to 3,800 triangles near, up to 850 at middle distance, up to 60 far, with walls, gate posts, carports, drives and vegetable beds of their own; electricity poles stand there too.
- `--check`: 0 of 223,005 road samples blocked, 540 cars without a collision. Before `turns()` one to four of them clipped a fence or hedge at a corner, depending on where the houses fell.
- The full map shows the car parks at every zoom (`badge` in `drawMap`), with an arrow down where they go below the ground, and a legend. In free roam it opens on the car instead of the north coast.
- Passed: the four tests in both builds, `--soak`, the Windows cross-build. `world.nsl` baked again; `assets/windows/light.nsl` and the reference pictures in `docs/reference/mac` still show the world before.
- `--bench` in the suburb at 21:00, five runs each, alternated: before 22.4 to 30.7 ms (median 24.3), now 22.8 to 39.0 ms (median 31.0). The runs scatter too much to say how much is the houses and how much a warm chip; the view draws 1.33M instead of 0.87M triangles, so some cost is likely. Measure again on a cool machine.
- Not tested: Windows on a real PC, driving by a person. Not reviewed independently.

## Status, 2026-12-25 (snowy trees, arrows)

- The arrows on the road no longer count other cars, only bends and closed crossings.
- The snowy mountains have new trees, all made by `tools/world/nature.py`: four firs, two pines, two birches in hoarfrost, a creeping pine. Their boughs are bent cards from which the shader cuts side twigs and needles (`firAt`, LEAF kind 7; kind 8 is the leaf cluster). It lays snow on every face that is seen from above, so one card is white on top and green below. Near trees also carry rolls of snow (`pillow`, `mound`), far ones are 15 large boughs.
- Cost on the High Pass, `--bench --roam 4` alternated with the version before: about 1.2 ms more per frame (24.8 and 26.1 against 24.0 and 24.6 ms on a warm chip), nearly all in `gbuffer`.
- Passed: the four tests in both builds, `--check` (0 of 222,548 samples blocked, 0 sudden stops, 540 traffic cars), `--soak`, the Windows cross-build. Not tested: the new HLSL (`firAt` in `basic.hlsl` and in the translated file) in Microsoft's shader compiler, and the trees in the simple renderer.

## Status, 2026-12-25 (seven modelled cars, districts, nature)

- New: seven cars with full interiors, working mirrors and three levels of detail (`tools/cars`, 10 MB in all), 114 houses in families of one style (`tools/world/homes.py`), plots with gardens, 96 new trees, plants and rocks, 34 unpaved paths without traffic. Colours follow one palette per district (see Districts).
- `--check`: 0 of 223,005 road samples blocked, 0 sudden stops, 540 traffic cars for two minutes without a collision or a standstill (5 left the map), all four garages driven through.
- Junctions: the twist of a mouth was applied twice (219 of 1,221 had an edge step above 20 cm, now none), two streets ended up to 1.2 m above the road they join (`fine()` in `mapfile.py`), and the gap between the square end of a street and an edge that runs at an angle or in a curve is paved. One table per street end (`RoadEnd::wedge`) serves drawing, ground, rails and placing: of 24,206 points at 237 ends all count as road, 91 differ from the drawn surface by more than 6 cm, 20 cm at worst. In a tight bend the inner edge of a road runs backwards, so its normals come from the track, not from the corners.
- `--bench` against the version before, alternated: city at night 19.0 and 25.7 ms with and without the dashcam look (before 18.9 and 25.5), cockpit 24.4 (26.1), beach 23.2 (23.8), temples 28.0 (27.2), garden city 23.0 (22.2). The old forest costs more, 34.8 against 28.7 ms, because about 0.8 instead of 0.46 million far triangles are drawn; once the chip is warm both settle at 35 to 37 ms.
- Passed: the four tests in both builds, `--soak`, `--pads`, Metal API validation in a cockpit scene, the Windows cross-build and the HLSL translation. Two independent reviews were worked in; the last rewrite of the wedge came after the second and was only measured as above.
- The mesh changed and `assets/baked/world.nsl` was baked again. `assets/windows/art.zip` and the reference pictures are new; `assets/windows/light.nsl` is not: that needs a Windows PC.
- Known: the traffic's vans, taxis and lorries are still the old, simpler models. The third level of the V10 is uneven at nose and tail, and at that level no car has brake or indicator lamps. A saved choice of the KOBAKO now selects the HOKUTO X9, because cars were added before it.
- Not tested: driving by a person, a real controller, sound by ear (new: the electric car), the simple renderer's picture, Windows on a real PC.

## Status, 2026-12-25 (levels, garages, considerate traffic)

- New: everything above about hills, flyovers, road tunnels, car parks, traffic, poles, the longer slide, the diffused dashcam look; the chase cameras climb and look down on a descent (`fall` in `Game::camera`); blue P markers on both maps.
- Town streets: mean slope 3.0% (before 2.1%), median 2.2% (0.7%). `map_test`: 0 problems.
- `--check`: 212,756 samples, 2 blocked (the bridge railing at the start of Suburb Avenue), 0 sudden stops. Traffic: 0 of 540 cars stuck, 3 long buses clip a bicycle, a vending machine and a signal post at tight corners. All four car parks driven through on every floor.
- Passed: the four tests in both builds, `--soak`, `--pads`, Metal API and shader validation with the look on and off. The Windows version compiles and links with MinGW, nothing of it was run.
- `physics_test` now asks for 20 instead of 30 degrees between the paths of full and opposite lock with steering help, because the path bends later on purpose.
- `--bench`, rain at night, 2136x1340, sustained at full load, two runs alternating with the version before, on a hot machine with macOS indexing files: without the dashcam look 28 to 29 ms (before 28 to 30), with it 21 to 22 ms (before 24).
- `assets/baked/world.nsl` was baked again, `assets/windows/light.nsl` was not (needs a Windows PC).
- An independent review found traffic steering round lowered barriers, driving into wrecks in a turn (196 of 200 junctions, now 0) and dodging one wreck into another; also replays inside garages and indicators in replays. All fixed.

## Status, 2026-12-24 (dashcam look, water, more to break)

- `--bench` in rain at night, 2136x1340, baked light, alternated twice: 14.3 and 14.6 ms sustained without the dashcam look, 9.9 and 10.2 ms with it (about 43% more frames). After the sharpening and the blocks were added (2026-12-25, sum of the fastest tenth of each pass, because other programs were busy): 16.1 ms without and 10.8 ms with it at night, 21.5 and 10.2 ms at 13 h; the last pass takes 2.8 to 3.5 ms of that.
- Speed lost: a small rock 4 to 5 km/h, a bamboo fence 1.4 km/h, whatever the speed (18 to 144 km/h). Driving into the sea or the lake never brakes harder than 1.5 g; 24 of 24 drives end under water after 7 s or more. All in `physics_test`.
- `--check`: 210,413 samples, 1 blocked (as before, Suburb Avenue s 3), 0 sudden stops.
- Passed: the four tests in both builds, `--soak`, `--pads`, Metal API and shader validation with the look on and off.
- The mesh changed and `assets/baked/world.nsl` was baked again. `assets/windows/light.nsl` was not: that needs a Windows PC.
- An independent review found the dashcam look switching from day to night at one moment, long after dusk, and replays showing the bow wave in the wrong places; both fixed, with four smaller ones (photo during the fade, replay cameras under water, paddling in neutral, rescue of a car that got out).
- Still blind: South Avenue at (2276, 691) and about ten short side streets in the city.
- Not tested: driving by a person, Windows (syntax check only; the HLSL was never compiled).

## Status, 2026-12-24 (feel of speed, handbrake, through streets)

- Top speeds 289, 298, 260, 288 and 167 km/h (before 311, 311, 286, 310, 186); 200 to 0 km/h on a dry road in 95 to 100 m (before 107 to 118).
- `--check`: 205,245 samples, 1 blocked (the bridge railing at Suburb Avenue s 3, at the very edge), 0 sudden stops on every road, new streets included.
- Computer drivers no longer slide wide: in 765 km on the Shuto Ring at most 0.5 m past the edge.
- Passed: the four tests in both builds, `--soak`, `--pads`, Metal API validation in a night scene. The verge test now slows down for street corners, as any driver must; its limits are the same.
- `--bench`, alternated with the version before: 27.8 and 29.4 ms before, 27.7 and 29.5 ms now.
- The mesh changed and `assets/baked/world.nsl` was baked again. `assets/windows/light.nsl` was not: that needs a Windows PC.
- An independent review found one real fault, the spin after letting go of the handbrake (fixed and tested), and a street that could end on itself in a future map (fixed, the present map is the same without it).
- Known: a guard rail the player breaks stays open for ten minutes, for the other racers too.
- Not tested: driving by a person, a real controller, sound by ear, Windows (syntax check only).

## Status, 2026-12-24 (controllers, driving, roads, mirrors)

- `--check`: 61 blocked samples and 4 sudden stops became 1 and 0. The blocked one is a bridge railing in a flared corner (Suburb Avenue s 3).
- The limited-slip differential no longer pushes harder in one step than evens the wheels out. Before, rounding alone decided whether a start spun its wheels, and Mac and Windows builds started differently.
- Waterfalls: `shadeG` tells the temporal filters how fast the water falls (`FALL` in `1_common.metal`); the layers in `falls()` must keep close to that speed.
- The mesh changed and `assets/baked/world.nsl` was baked again for it. `assets/windows/light.nsl` was not: that needs a Windows PC.
- `--bench`, alternated with the version before: G-buffer about 0.1 to 0.2 ms more, everything else equal.
- Passed: the four tests in both builds, `--soak`, `--pads`, Metal API validation in nine scenes. An independent review found 13 defects and four on Windows, all of them fixed; the fixes in the photo mode, replay, camera and key menu were not tested on their own.
- Not tested: a real controller, driving by a person, sound by ear, mirrors in rain, Windows.

## Status, 2026-12-24 (speed on the big map)

- Against the version before, alternated, render scale 0.5, undisturbed GPU time: city at night 14.4 to 13.4 ms (reflections 3.0 to 1.9, direct light and occlusion 1.6 to 1.3); mountains 10.9 and 11.2 ms, no difference beyond noise. Encoding on the CPU about 4% less.
- Pictures: six places compared, 45 to 52 dB against the version before (two runs of one version: about 60 dB). Reflections other than on cars settle a little slower.
- Passed: the four tests in both builds, `--soak`, all 61 setting values. `--check` finds the same 61 blocked samples and 7 sudden stops as before.
- Under full load on a warm chip with other programs running, the city still takes 24 to 32 ms per frame at scale 0.5; dynamic resolution then goes to its floor. Next gains must come from the G-buffer (4 ms) or from lower default settings.
- Not tested: driving by a person, gamepad, sound by ear, HDR, Windows.

## Status, 2026-12-23 (scans built in)

- Passed on this version: the three tests in both builds, `--check` (0 of 15,866 blocked, 0 sudden stops), `--soak`, all 61 setting values, Metal API validation in four scenes.
- `--pace` against the version before (`build/backup4`), 5 s each, alternated: city at night 1.7 to 2.0% missed at scale 0.51 (before 1.3% at 0.52), forest 0.7% at 0.44 (before 1.0% at 0.45), suburb 0% for both. GPU memory 908 MB (before 755), launch about 0.7 s longer, app 78 MB (before 15).
- NOT DONE: the independent code review of the scan changes was stopped before it reported. Check first: square-root colour in `texA`, texture bindings in every encoder, changing the texture setting while the game runs, colliders of the new street objects.

## Status, 2026-12-22 (before the scans)

- `physics_test`, `audio_test`, `game_test`: 0 failures, normal and portable build. `--check`: 0 of 15,866 road samples blocked, 0 sudden stops. `--soak`: ok, six replays put every broken thing back, a finished race starts its replay and ENTER races again.
- All 61 setting values render. Metal API validation clean in four scenes.
- `--pace` on a warm chip, 3 s each, alternated with the version before: city 3 to 7% missed refreshes at scale 0.37 to 0.45 (before: 6 to 25% at 0.37 to 0.52); forest in low sun 6 to 14% at 0.37 to 0.40 (before, at night: 1 to 5% at 0.49). At night the two sustain about the same frame time; sunlight itself costs roughly 1.5 to 2 ms.
- Not tested: a visible window (switching display modes, HDR on screen, measured latency), driving by a person, gamepad, sound by ear, live resize, Windows.
- Known: traffic cars can pass through each other; race opponents do not see traffic, and share one performance level whatever their body; cones are not replayed; utility poles and buildings do not break.
- Ideas next: better car models, lamp depth and badges, Windows renderer, pedestrians, races on the pass.
