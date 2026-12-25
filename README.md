# Neon Shuto

An open-world racing game set in Japan, with its own engine written from scratch in C++ and Metal: no Unity, no Unreal.

![Four places on the map: the neon city at night, a mountain village at sunset, the snowy pass and the lake road](docs/images/overview.jpg)

## Play on Windows (test version)

1. Download **Neon.Shuto.Windows.zip** from [Releases](https://github.com/JanPernal/Racing-Game/releases).
2. Right-click it, choose **Extract All**, open the new folder and start **Neon Shuto.exe**.
3. If Windows says "Windows protected your PC", choose **More info**, then **Run anyway**. The program is not signed.

Needs 64-bit Windows 10 (1903 or newer) or 11. With a graphics card that traces rays (NVIDIA RTX, AMD RX 6000 or Intel Arc and newer, 4 GB or more) the picture is the Mac's; other cards get a simpler one without ray tracing or wet reflections. Tested on an RTX 4070 SUPER only. If it stops, a window shows the reason; please send that text or `%LOCALAPPDATA%\Neon Shuto\log.txt`.

## Build it yourself on Windows

Clone the repository, or choose **Code, Download ZIP** and **Extract All**, then double-click **Build for Windows.cmd**.

```powershell
git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
cd Racing-Game
& ".\Build for Windows.cmd"
```

It looks for the compiler, CMake, Ninja, Python and Microsoft's shader compiler, lists what is missing and, if you agree, downloads it (at most 294 MB). It installs nothing in Windows and needs no administrator rights: everything goes into `build\tools`, and deleting that folder removes it. The finished game is `build\windows\Neon Shuto.exe`. After a `git pull`, run the same file again. On a PC with an NVIDIA RTX card it also offers DLSS (276 MB more). Allow 4 GB of free space.

## Build and play on a Mac

Needs an Apple Silicon Mac with macOS 15 or later, Xcode's command line tools and CMake.

```bash
git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
cd Racing-Game
cmake -S . -B build && cmake --build build -j8
open "build/Neon Shuto.app"
```

The download is about 530 MB. An M3 or newer is recommended, because the game traces rays for reflections and shadows. On a MacBook Air M4 it does not hold 60 frames a second everywhere yet; that is being worked on.

The setting "Dashcam" (Settings, camera page) turns the picture into that of a cheap dashboard camera and draws faster.

## Controls

Xbox, PlayStation 5 and PlayStation 4 controllers work by cable or Bluetooth. Every key, mouse button and controller button below can be changed in Settings, Controls, "Buttons and keys"; dead zones, steering curve, gearbox (automatic or manual), ABS and vibration are on the same page.

| Action | Key | Xbox | PlayStation |
| --- | --- | --- | --- |
| Steer | A D or left, right | Left stick | Left stick |
| Accelerate, brake | W S or up, down | RT, LT | R2, L2 |
| Handbrake | Space | A | Cross |
| Gear up, down (manual gearbox) | E, Q | B, X | Circle, Square |
| Nitro | Shift | RB | R1 |
| Look around | Hold the right mouse button and drag, or I J K L | Right stick | Right stick |
| Look back | V | LB | L1 |
| Camera | C | Y | Triangle |
| Horn | H | Press the right stick | R3 |
| High beam | B | Press the left stick | L3 |
| Indicators, hazard lights | , . / | D-pad left, right, up | D-pad left, right, up |
| Back to the road | R | D-pad down | D-pad down |
| Map | M | View | Create or Share |
| Photo mode | P | not set | Touchpad |
| Driving help, next place, telemetry | X, T, Tab | not set | not set |
| Hide the interface | F1 | not set | not set |
| Pause | Esc | Menu | Options |
| Full screen, graphics preset | F or F11, G | | |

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
