# Windows version: DirectX 12 with ray tracing

State of 2026-12-24, first worked on and run on a real Windows PC that day.

## Goal

The owner's words: "prepare the windows release to use direct x to make the same quality or better as on mac. Full raytracing etc." The target PC has an NVIDIA RTX card. The result is a zip that a player unpacks and starts.

## Where it stands

| Part | State |
| --- | --- |
| DirectX 12 renderer with ray tracing (`src/renderer_d3d12.cpp`, thin layer `src/gpu_d3d12.h`, extra passes `shaders/windows.hlsl`) | Works: every pass of `renderer.mm`, own temporal upscaler in place of MetalFX, HDR, baked light |
| Basic version on Direct3D 11 (`src/renderer_basic.cpp`, `shaders/basic.hlsl`) | Works. Used when ray tracing tier 1.1 or shader model 6.5 is missing, or with `--basic` |
| Settings only Windows has | DLSS Super Resolution and Frame Generation, NVIDIA Reflex, FidelityFX CAS, HDR brightness, 3D resolution above 100 % |
| DLSS (`src/streamline.h`) | Works, through NVIDIA's Streamline. The owner agreed to its download and licence on 2026-12-24. All are off until the player chooses them |
| FSR | Not in. AMD's SDK would be another download for the owner to decide on |

`src/renderer_win.h` is what both renderers share. No setting of these changes the simulation.

Measured on an RTX 4070 SUPER with a Ryzen 7 9700X, night in the city, graphics time per frame:

| Settings | Time |
| --- | --- |
| High, 1080p output, 56 % 3D resolution (the Mac's automatic), dry | 1.5 ms |
| High, 1080p, 100 %, dry / rain | 3.0 / 3.2 ms |
| Ultra, 1440p, 100 %, rain | 7.8 ms |
| Ultra, 4K, 67 % / 100 %, rain | 8.5 / 16.6 ms |
| Ultra, 1440p, DLSS: DLAA / Quality / Performance / Ultra Performance | 8.6 / 5.1 / 4.1 / 3.0 ms |
| Ultra, 4K, DLSS: the same four | 18.2 / 10.5 / 8.7 / 5.8 ms |

Start: 2.5 s (4.5 s with Streamline), the first one about 3 s longer because the shaders are compiled. 1.5 GB of graphics memory at 1080p High, 3.5 GB at 4K Ultra.

**Not tested:** Microsoft's debug layer (Windows' optional feature "Graphics Tools" was not installed; `NS_DEBUG=1` or `2` uses it), AMD and Intel graphics cards, a controller, a real HDR display (HDR with frame generation ran with HDR forced on a normal display), frame generation above 2x (needs an RTX 50), DLSS on a PC without the plugins that the NVIDIA driver keeps in `C:\ProgramData\NVIDIA\NGX` (on the test PC Streamline took those, same version, instead of the ones shipped), VSync itself (the test PC's driver turns it off for every program), and the Mac build after these changes.

## Set up the PC

The short way: double-click `Build for Windows.cmd`. It runs `tools/windows/build.ps1`, which fetches what is missing into `build/tools` after a question (exact versions, SHA-256 checked), builds into `build/windows` and offers to start the game. `-Yes` (put it first) asks nothing, `-Test` runs the tests, `-Dlss` adds NVIDIA's kit. CMake, Ninja and Python are taken from the PC if new enough; the compiler never is, because another version may round differently and the baked light then no longer fits. To move to a newer tool, change its address, checksum and size at the top of that file.

GitHub runs it on two of its Windows machines (`.github/workflows/windows.yml`) after each push that touches the game, once with none of the tools and once with CMake, Ninja and Python already there: download, build, the four tests, and a second run. Both passed on 2026-12-25 (Windows Server 2025, PowerShell 5.1). On the Mac, with stand-ins for the Windows programs: downloads that fail or are damaged, "no", a moved folder, a mistake in the code. **Not tested:** the questions on a real PC, `-Dlss` with the real kit, Windows 10 and 11 themselves, and the picture, because GitHub's machines have no graphics card.

By hand:

Tools, all free. Ask the owner before downloading.

- Git, CMake 3.24 or newer, Ninja, Python 3.
- The compiler this was built with: llvm-mingw 20261215 (clang 23, `ucrt`, x86_64), from github.com/mstorsjo/llvm-mingw. The Mac used the macOS archive; take the Windows one. clang-cl with Visual Studio's build tools should also work (`CMakeLists.txt` insists on clang), but that has never been tried.
- Microsoft's shader compiler: `dxc_2026_11_26.zip` (v1.10.2611, 33 MB) from github.com/microsoft/DirectXShaderCompiler. SHA-256 `c3a3a2ae487b80907671eb2b141749a875fe316f50de228d1bf20eb96374f113`.
- For DLSS: `streamline-sdk-v2.14.16.zip` (276 MB) from github.com/NVIDIA-RTX/Streamline. SHA-256 `32041e51db0cab709a271b72a352281b690c2abbd669a827809401a5dd23956b`. Unpack it and add `"-DNS_STREAMLINE=<its folder>"` to the first cmake command. Without it everything builds and runs, only without DLSS.
- A current NVIDIA driver. For the debug layer: Windows' optional feature "Graphics Tools". PIX helps.

With llvm-mingw's `bin` in `PATH`, in PowerShell:

    git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
    cd Racing-Game
    cmake -S . -B build/windows -G Ninja -DCMAKE_CXX_COMPILER=x86_64-w64-mingw32-clang++ -DCMAKE_RC_COMPILER=x86_64-w64-mingw32-windres -DCMAKE_EXE_LINKER_FLAGS=-static "-DNS_DXC=<folder of the shader compiler>/bin/x64"
    cmake --build build/windows
    ctest --test-dir build/windows
    & "build/windows/Neon Shuto.exe"

The build puts the game's files in `build/windows/data`, so the program runs from there. `cmake --build build/windows --target pack` makes the zip for players. The log is `%LOCALAPPDATA%\Neon Shuto\log.txt`. `NS_DXC` must hold `dxcompiler.dll`, which goes into the zip; Python must be in `PATH`.

Shaders:

    python tools/hlsl.py build/game.hlsl build/game.txt
    dxc -T ps_6_5 -E gFS -HV 2021 -Zpr -O3 -Wno-conversion -Wno-parentheses-equality -Fo gFS.cso build/game.hlsl

Use `cs_6_5`, `vs_6_5` or `ps_6_5` as `game.txt` says. `-Zpr` is required: Metal's matrix columns are HLSL's rows here. Most entries compile in 1 to 3 s.

## Next steps

1. Before a release with DLSS, the owner: approval of NVIDIA's marks, see "DLSS" below.
2. FSR through AMD's SDK, once the owner has agreed to the download and licence. It takes what `deep` in `renderer_d3d12.cpp` takes. DLSS 5 (neural rendering) had no public SDK in December 2026.
3. Run once with the debug layer, and on an AMD or Intel card.
4. Build and look at the Mac version: `bake.h`, `settings.*`, `game.cpp` and `renderer.h` were changed behind `_WIN32` or `NS_PORTABLE`.
5. `--pace`, `--soak`, `--near` and `--check` exist only on the Mac.
6. A new release, with the owner's yes.
7. Written on the Mac, never run here (the C++ passes a syntax check with MinGW, the HLSL was only generated): the mirrors (`gFSMirror`, drawn by `pMirror` in the G-buffer pass; `glimpse()` in `basic.hlsl`), the exposure that ignores a car right in front (it now reads depth and normals, textures 1 and 2) and the new dials in the cars. Look at `--cam 6` with a car behind, with every value of `mirrors`. Also the indicators on the car body, the motion of waterfalls, and all of the new input in `main_win.cpp`: XInput and PlayStation controllers side by side (the one last pressed counts), number pad and shift keys, mouse buttons let go outside the window. Also the dashcam look (setting `dashcam`; `dashcam()` in `5_post.metal`, which reads the half-size picture at texture 3 of `finalFS`, and the short one in `basic.hlsl`, switched by `gradeMid.w`; both diffuse the picture, and both darken the shade by day), F1, and broken traffic lights, whose lenses must go dark in both versions. Since 2026-12-25 also the amber indicators of the traffic, garages and basements (look for light or rain coming through the floors) and the holes in the land above basements. Since 2026-12-26 also: steering wheels through DirectInput 8 with force feedback (`readRigs`, `push` in `main_win.cpp`), and in `basic.hlsl` the white guide line (`M_EMISSIVE`, param 265), the wisps of the slipstream and the fire of an explosion (both in `puff` and `puffPixel`).
8. The world changed (last on 2026-12-26: tunnel portals under other roads): bake `assets/windows/light.nsl` again, see "The world is not quite the Mac's". Until then the game works out rougher light. The cars do not count for the fingerprint any more (`fixedV`, `fixedI` in `renderer_d3d12.cpp`), so new cars no longer ask for this.
9. Written on the Mac, compiled for Windows there but never run: the ten cars (`assets/cars.nsm`, read by `scene.cpp`; `carPart` in the shaders, `car` in `basic.hlsl`), leaves cut by `crown()` in `basic.hlsl`, snowy fir boughs cut by `firAt()` (not even compiled for Windows yet), unpaved paths. Compare `--near`, `--cam 6` and `--roam 7` with the Mac. The pictures 1 to 6 below show them.
10. Written on the Mac, never run here: Low and Medium draw at 67 and 80 % when the 3D resolution is automatic, and Low builds no ray tracing structure (`Quality::rays()`). Look at Low by day, with haze and with panes near the camera, switch between Low and Ultra while driving, and measure both.
11. Written on the Mac: grass and undergrowth (`grassVS`, `gFSGrass`), the layers 31 to 39 and the new grade. The changed shaders compile with dxc, and the program runs on a Mac under Apple's Game Porting Toolkit, where the grass is drawn in the right place but the world mesh is missing, before this change as well. So compare the picture and the frame time on a real PC. The basic version shows bricks and rust but no grass; its shader compiles with dxc as shader model 6, not tried with the compiler of Direct3D 11.
12. Written on the Mac, compiled for Windows there but never run: online play (`net_win.cpp`: HTTPS and WebSocket through WinHTTP, the sign-in file), ghosts (`gFSGhost`, and its counterpart in `basic.hlsl`; the DirectX 12 one has not been through dxc), overtaking and drift points, the profile screen with its pictures and banners (up to 130000 corners of interface in one picture), other players on the map. Start the servers as in `online/README.md`, sign in, and look at a player who is in a menu.

## How it works

- Shaders: the build writes `data/game.hlsl` from the Metal files. The game appends `windows.hlsl`, compiles with `dxcompiler.dll` for the chosen quality and keeps the results in `%LOCALAPPDATA%\Neon Shuto\shaders`. Changing a setting compiles in the background.
- Options of the program for measuring are those of `tool()` in `main.mm`: `--shot`, `--bench`, `--bake`, `--size`, `--scale`, `--roam`, `--course`, `--hour`, `--t`, `--cam`, `--at`, `--debug`, `--ui`, `--set`, `--go`, `--title`, `--cloud`, `--scratch`, `--no-occlusion`, and `--basic`. `NS_TIMES=1` prints what the start spends its time on.
- Reflex talks to the driver's `nvapi64.dll` directly; the declarations follow github.com/NVIDIA/nvapi. While it is on it also does the frame limit and replaces "just in time".
- `NS_DEBUG=1` also makes Streamline say everything it does; `NS_NO_STREAMLINE=1` leaves it out.
- Automatic 3D resolution starts at 100 % and gives way when a frame takes longer than the display's refresh, 120 a second at most.

## DLSS

- The game loads `nvidia/sl.interposer.dll` next to the program, only on an NVIDIA card and only if it carries NVIDIA's signature. If anything is missing, the game's own upscaler and Reflex do the work. `src/streamline.h` declares what is needed of the interface by hand; `tools/windows/streamline_check.cpp` is compiled with the build and fails if that differs from the kit.
- DLSS stands in for `upscale`. It gets the colour in linear light, depth, `moved` (motion, with the camera's for the sky, pass `allMotion`) and the jitter. The setting also chooses the size drawn. Ultra performance takes exactly one size, hence `drawn`; a size DLSS does not take would fail without an error code, so `fits` asks first.
- Frame generation owns the swap chain, so switching it makes a new one. It gets the picture without the interface (`plain`) and how much the interface covers (`mask`). It works only while driving, not in menus. HDR goes out as HDR10 instead of linear light then. Before pictures are freed or the window changes, `quiet` turns it off and waits.
- The device and queue given to Streamline are its own objects (`maker`, `shows`). The queue points at the device without holding it: `maker` must live as long.
- A frame limit counts displayed pictures: 60 with 2x means 30 drawn. "Controls to screen" is not shown with frame generation, because Windows counts the generated pictures too.
- Licence (NVIDIA RTX SDKs License, 14 March 2024), the points that bind the owner: the files may go to players only as part of the game and must not come under an open source licence, so they stay out of this repository; NVIDIA has to be credited, and the use of its marks needs a sample sent for approval two weeks ahead; NVIDIA must be told before a commercial release. The kit gathers usage data (card, driver, name of the program); whether it sends it was not examined.

## How the translated shaders expect to be bound

Slot numbers are Metal's.

| HLSL | What |
| --- | --- |
| `b0` | `Frame` (`src/shared.h`) |
| `b1`, `b8` | small constants of single passes (`BakeJob`, `part`, `origin`, `first`, `size`) |
| `b9` | `g_draw`, four uints. Compute: size of the grid in threads (threads outside it return, like Metal's `dispatchThreads`). Vertex: x first instance, y first vertex, because DirectX leaves both out of its counters |
| `t0`–`t9`, space 1 | buffers: 1 vertices, 2 indices, 3 instances, 4 lamps, 5 lamp cells (as plain uints), 6 moving lamps, 7 top level structure, 8 and 9 per pass. `uiVS` has its vertices at 0 |
| `u1`, space 1 | `ExposureState`; `finalFS` reads it as `t1`, space 1 |
| `t0`–`t31`, space 0 | textures: 0 to 7 and 24 to 30 are the scene's, the rest per pass |
| `u0`–`u31`, space 0 | textures a pass writes. `game.txt` lists them for each entry: `lightDirect cs 12,13` |
| `s0`–`s7` | samplers, described at the end of `game.txt`; good as static samplers |

A root signature with root descriptors for the buffers and two tables of 32 textures fits well inside the 64 words. Thread groups are 8 x 8 x 1 (1 x 1 x 1 for `skySum` and `autoExposure`), so the number of groups is the grid divided by 8, rounded up.

- The quality settings are the `Q_...` macros at the top of `1_common.metal` and `FROX_X/Y/Z`; `renderer.mm` shows how it sets them. Pass them to dxc with `-D`. There are too many combinations to ship them all: ship `dxcompiler.dll`, compile when a setting changes, keep the results on disk, and put the usual ones in the zip.
- `InstanceID` of each instance in the top level structure must be its index in the instance buffer (instance 0 is the static world). Instance mask 1 is the static world, 2 is everything that moves; rain cover rays look only at 1. Everything is treated as opaque.
- Depth is reversed with an infinite far plane; its texture is read as one float.
- `traceClosest`, `occluded`, `dropTo` and `cellAt` are written by hand in HLSL inside `tools/hlsl.py`.
- To check first if a picture is wrong: truncating casts such as `(float3)x`, resource states between passes, `SV_Position.w` in `glassFS`, reads outside a texture.
- To keep the translator simple, the Metal files avoid lambdas and braces after `return`, and multiply matrices with `MUL(M, v)`.

## Data

- **The world is not quite the Mac's.** The code of roads, cars and physics is the same and the roads look the same in all six pictures, but the last digit of `sinf` and the like differs, which now and then flips a random choice, and trees, signs and street furniture after it stand elsewhere, together with what the car can hit there. So `assets/baked/world.nsl` does not fit, and Windows has its own light, `assets/windows/light.nsl`.
- `src/math_win.cpp` replaces the system's maths functions, so that every Windows PC gets the same world whatever its processor or version. Changing it, or the world, means baking again (20 s): `"Neon Shuto.exe" --bake light.nsl`, then copy the file to `assets/windows`. If it does not fit, the game says "no baked light for this world" in the log and works out rougher light.
- `assets/windows/art.zip` holds `art.bin`: signs, lettering, map picture and small surfaces, exported by the Mac version (`"Neon Shuto" --export art.bin`, format at `Renderer::exportArt` in `renderer.mm`). It has to be made again on a Mac if signs, fonts or the map picture change.
- The full surfaces are the JPEGs in `assets/surfaces`. `renderer.mm` shows how they become `texA` and `texN`; Windows can decode them with WIC.

## Pictures to compare with

`docs/reference/mac/1.jpg` to `6.jpg`, 1600 x 900, default settings, made on the Mac with `--shot out.png --size 1600 900` and:

1. `--roam 0 --hour 22 --t 5`
2. `--roam 0 --hour 22 --t 5 --set sky 3`
3. `--roam 4 --hour 11 --t 7`
4. `--roam 5 --hour 15 --t 9`
5. `--roam 2 --hour 12 --t 5`
6. `--roam 3 --hour 17.3 --t 7`

The pictures were taken again on 2026-12-25 after the rail fork and stations were changed and have not been compared with Windows yet. `assets/windows/light.nsl` belongs to an older world and has to be baked again on a PC. The six before them were, by eye: colours, light, shadows, reflections and interface match; trees and signs differ as described under Data. Never start the game with an unknown option such as `--help`: it opens the window.
