# Neon Shuto

An open-world racing game set in Japan, with its own engine written from scratch in C++ and Metal: no Unity, no Unreal.

![Four places on the map: the neon city at night, a mountain village at sunset, the snowy pass and the lake road](docs/images/overview.jpg)

## Play on Windows (test version)

1. Download **Neon.Shuto.Windows.zip** from [Releases](https://github.com/JanPernal/Racing-Game/releases).
2. Right-click it, choose **Extract All**, open the new folder and start **Neon Shuto.exe**.
3. If Windows says "Windows protected your PC", choose **More info**, then **Run anyway**. The program is not signed.

Needs 64-bit Windows 10 (1903 or newer) or 11. With a graphics card that traces rays (NVIDIA RTX, AMD RX 6000 or Intel Arc and newer, 4 GB or more) the picture is the Mac's; other cards get a simpler one without ray tracing or wet reflections. Tested on an RTX 4070 SUPER only. If it stops, a window shows the reason; please send that text or `%LOCALAPPDATA%\Neon Shuto\log.txt`.

## Build and play on a Mac

Needs an Apple Silicon Mac with macOS 15 or later, Xcode's command line tools and CMake.

```bash
git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
cd Racing-Game
cmake -S . -B build && cmake --build build -j8
open "build/Neon Shuto.app"
```

The download is about 530 MB. An M3 or newer is recommended, because the game traces rays for reflections and shadows. On a MacBook Air M4 it does not hold 60 frames a second everywhere yet; that is being worked on.

## Controls

| Key | Action | Xbox controller |
| --- | --- | --- |
| WASD or arrows | Drive | Triggers, left stick |
| Space | Handbrake | A |
| C / V | Camera / look back | Y / LB |
| R | Back to the road | B |
| M / T | Map / travel | View / D-pad left |
| X | Driving help | D-pad right |
| P | Photo camera | |
| Esc | Pause | Menu |

## What is inside

- A 7 x 7 km map drawn from [two sketches](docs/reference): neon city, suburbs, fishing villages, forest temples, wind farms, a lake and a snowy pass, with about 300 km of roads and railways.
- Ray-traced reflections, shadows and occlusion, day and night, weather, MetalFX upscaling.
- Car physics at 480 Hz or more, traffic, trains with level crossings, breakable rails, races against AI, replays, photo mode.
- Engine and effect sounds made by a synthesizer, not recordings.

| Folder | Contents |
| --- | --- |
| `src/`, `shaders/` | The game and its engine |
| `tools/` | Blender and Python scripts that make the models and the map |
| `assets/` | Finished models, map and surfaces the game loads |
| `scans/` | Original scans, needed only to rebuild the assets |
| `tests/` | Map, physics, game and sound tests: `ctest --test-dir build` |

[docs/state.md](docs/state.md) explains how everything works.

Scanned surfaces, skies and a few objects come from [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com) (CC0).
