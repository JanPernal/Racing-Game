# Neon Shuto

An open-world racing game set in Japan, with its own engine written from scratch in C++ and Metal: no Unity, no Unreal.

![Four places on the map: the neon city at night, a mountain village at sunset, the snowy pass and the lake road](docs/images/overview.jpg)

## Quick start on a Mac

Needs an Apple Silicon Mac with macOS 15 or later, Xcode's command line tools (`xcode-select --install`) and [CMake](https://cmake.org/download/) (or `brew install cmake`). Paste this into Terminal:

```bash
git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
cd Racing-Game
cmake -S . -B build && cmake --build build -j8
open "build/Neon Shuto.app"
```

The download is about 700 MB. An M3 or newer is recommended, because the game traces rays for reflections and shadows. On a MacBook Air M4 it does not hold 60 frames a second everywhere yet; that is being worked on. The setting "Dashcam" (Settings, camera page) turns the picture into that of a cheap dashboard camera and draws faster.

## Quick start on Windows

Needs 64-bit Windows 10 (1903 or newer) or 11, 4 GB of free space and, for the commands below, [Git](https://git-scm.com/downloads/win). Paste this into PowerShell:

```powershell
git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
cd Racing-Game
& ".\Build for Windows.cmd"
```

Without Git: choose **Code, Download ZIP** on this page, then **Extract All**, and double-click **Build for Windows.cmd**.

The script lists the tools it is missing and, if you agree, downloads them (at most 294 MB). It installs nothing in Windows and needs no administrator rights: everything goes into `build\tools`, and deleting that folder removes it. When it is done it offers to start the game, which is `build\windows\Neon Shuto.exe`. On a PC with an NVIDIA RTX card it also offers DLSS (276 MB more).

With a graphics card that traces rays (NVIDIA RTX, AMD RX 6000 or Intel Arc and newer, 4 GB or more) the picture is the Mac's; other cards get a simpler one without ray tracing or wet reflections. Tested on an RTX 4070 SUPER only. If it stops, a window shows the reason; please send that text or `%LOCALAPPDATA%\Neon Shuto\log.txt`.

**Without building:** [Releases](https://github.com/JanPernal/Racing-Game/releases) has a ready-made test version, **Neon.Shuto.Windows.zip**, from 23 December 2026. It is older than the code here. Extract it and start **Neon Shuto.exe**; if Windows says "Windows protected your PC", choose **More info**, then **Run anyway**, because the program is not signed.

## Update to the latest version

Close the game first. Your settings are kept.

On a Mac, in Terminal, inside the `Racing-Game` folder:

```bash
git pull && cmake -S . -B build && cmake --build build -j8
open "build/Neon Shuto.app"
```

On Windows, in PowerShell, inside the `Racing-Game` folder:

```powershell
git pull
& ".\Build for Windows.cmd"
```

Only what changed is downloaded and built, so this is quicker than the first time. If you used **Download ZIP**, download and extract the new ZIP and run **Build for Windows.cmd** in it; move the old `build\tools` folder into the new `build` folder first to avoid downloading the tools again.

## Controls

Xbox, PlayStation 5 and PlayStation 4 controllers work by cable or Bluetooth. Every key, mouse button and controller button below can be changed in Settings, Controls, "Buttons and keys"; dead zones, steering curve, gearbox (automatic, manual or manual with clutch), ABS and vibration are on the same page.

Steering wheels and pedals: plug them in and choose Settings, Controls, "Wheel and pedals". Pick a row and press that pedal, or let "Set up everything" ask for each in turn, so any make can be set up. Pedals work without a wheel too: steer with the keyboard or a controller. A clutch, an H-shifter and an analogue handbrake work as well. Force feedback: on Windows through DirectInput; on the Mac only for the older Logitech wheels (G25, G27, G29, Driving Force GT), other wheels steer there without force.

Driving is a simulation: nothing but the tyres holds the car, and the handbrake locks the rear wheels. "Assisted" adds traction and stability control. "Drift setup" sends all power to the rear wheels and gives more steering lock.

Hitting something solid at about 200 km/h or more blows the car up. After four seconds it stands repaired on the nearest road; Enter or R shortens the wait.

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
| Simulation or assisted, next place, telemetry | X, T, Tab | not set | not set |
| Hide the interface | F1 | not set | not set |
| Garage: underglow colour | Q, E | LB, RB | L1, R1 |
| Map: move the marker, set a route, travel there, close | Click, Enter, T, M | Left stick, A, X, B | Left stick, Cross, Square, Circle |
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
