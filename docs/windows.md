# Windows version: DirectX 12 with ray tracing

Handover, 2026-12-24. Everything needed to continue is in this repository; nothing depends on the Mac it came from.

## Goal

The owner's words: "prepare the windows release to use direct x to make the same quality or better as on mac. Full raytracing etc." The target PC has an NVIDIA RTX card. The result is a zip that a player unpacks and starts.

## Where it stands

| Part | State |
| --- | --- |
| Basic version on Direct3D 11 (`src/renderer_basic.cpp`, `shaders/basic.hlsl`) | Works as a program: builds and packs. No ray tracing, simpler picture. **Never started on real Windows so far.** |
| `tools/hlsl.py`: Metal shaders to HLSL | Done. All 32 entry points compile with Microsoft's dxc 1.10 (shader model 6.5). **What they draw has not been seen yet.** |
| DirectX 12 renderer | Not begun. This is the next piece of work. |
| Upscaling, HDR, fallback for cards without ray tracing, new release | Not begun. |

Proven with a small test program through Apple's Game Porting Toolkit on the Mac: device, bottom and top level structures, and `RayQuery` in a compute shader return correct hits. That says nothing yet about a real NVIDIA driver.

## Set up the PC

Tools, all free. Ask the owner before downloading.

- Git, CMake 3.24 or newer, Ninja, Python 3.
- The compiler this was built with: llvm-mingw 20261215 (clang 23, `ucrt`, x86_64), from github.com/mstorsjo/llvm-mingw. The Mac used the macOS archive; take the Windows one. clang-cl with Visual Studio's build tools should also work (`CMakeLists.txt` insists on clang), but that has never been tried.
- Microsoft's shader compiler: `dxc_2026_11_26.zip` (v1.10.2611, 33 MB) from github.com/microsoft/DirectXShaderCompiler. SHA-256 `c3a3a2ae487b80907671eb2b141749a875fe316f50de228d1bf20eb96374f113`.
- A current NVIDIA driver. For the debug layer: Windows' optional feature "Graphics Tools". PIX helps.

With llvm-mingw's `bin` in `PATH`, in PowerShell:

    git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
    cd Racing-Game
    cmake -S . -B build/windows -G Ninja -DCMAKE_CXX_COMPILER=x86_64-w64-mingw32-clang++ -DCMAKE_RC_COMPILER=x86_64-w64-mingw32-windres -DCMAKE_EXE_LINKER_FLAGS=-static
    cmake --build build/windows
    ctest --test-dir build/windows
    & "build/windows/Neon Shuto.exe"

The build puts the game's files in `build/windows/data`, so the program runs from there. `cmake --build build/windows --target pack` makes the zip for players. The log is `%LOCALAPPDATA%\Neon Shuto\log.txt`. These commands were tested as a cross build on the Mac (without `-G Ninja`, with `-DCMAKE_SYSTEM_NAME=Windows`), not on Windows.

Shaders:

    python tools/hlsl.py build/game.hlsl build/game.txt
    dxc -T ps_6_5 -E gFS -HV 2021 -Zpr -O3 -Wno-conversion -Wno-parentheses-equality -Fo gFS.cso build/game.hlsl

Use `cs_6_5`, `vs_6_5` or `ps_6_5` as `game.txt` says. `-Zpr` is required: Metal's matrix columns are HLSL's rows here. Most entries compile in 1 to 3 s.

## Next steps

1. **Start the present version on the PC.** It is the first run on real Windows. Fix what stops it; window, input and sound (`src/main_win.cpp`) are reused by the new renderer.
2. **DirectX 12 renderer**: class `Renderer` (`src/renderer.h`) a second time, following `src/renderer.mm` pass by pass. Advice: write a thin layer with the same calls as Metal's encoders (set buffer, set texture, dispatch, draw) and carry `renderer.mm` over on top of it, instead of designing anew.
3. Look at one pass after another (debug views exist, key B) and compare with `docs/reference/mac`.
4. **Upscaling** in place of MetalFX: FSR from AMD's FidelityFX SDK, DLSS (licence is the owner's decision), or an own temporal upscaler. **HDR** through DXGI (`Q_HDR`, `FrameInput::headroom`).
5. At launch: ray tracing tier 1.1 and shader model 6.5 present, then DirectX 12, otherwise the Direct3D 11 version.
6. All settings (`src/settings.cpp`) must act; then test, independent review, measure frame times, pack, update `tools/windows/READ ME.txt`, `README.md` and the release (only with the owner's yes).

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

- `assets/baked/world.nsl` is light baked on the Mac. The game accepts it only if the fingerprint of the mesh matches (`src/bake.h`). Whether a Windows build produces the identical mesh is unknown; check early. If not, the light is baked while playing, or a file is baked on Windows.
- `assets/windows/art.zip` holds `art.bin`: signs, lettering, map picture and small surfaces, exported by the Mac version (`"Neon Shuto" --export art.bin`, format at `Renderer::exportArt` in `renderer.mm`). It has to be made again on a Mac if signs, fonts or the map picture change.
- The full surfaces are the JPEGs in `assets/surfaces`. `renderer.mm` shows how they become `texA` and `texN`; Windows can decode them with WIC.

## Pictures to compare with

`docs/reference/mac/1.jpg` to `6.jpg`, 1600 x 900, default settings, made on the Mac with `--shot out.png --size 1600 900` and:

1. `--roam 0 --hour 22 --t 7`
2. `--roam 0 --hour 22 --t 7 --set sky 3`
3. `--roam 4 --hour 11 --t 7`
4. `--roam 5 --hour 15 --t 9`
5. `--roam 2 --hour 12 --t 5`
6. `--roam 3 --hour 17.3 --t 7`

`tool()` in `src/main.mm` implements this. The Windows version needs the same options, also for `--bench`, to compare properly; two runs on one machine agree to about 58 dB. Never start the game with an unknown option such as `--help`: it opens the window.
