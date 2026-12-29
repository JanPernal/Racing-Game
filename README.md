# Neon Shuto

**Free open-world racing in Japan, for Mac and Windows. Now in open beta: play it, break it, tell me what is wrong.**

![A blue sports car on a wet neon street at night](docs/images/city.jpg)

Drive from a neon city through fishing villages and forest temples up to a snowy mountain pass. Race five opponents, or just explore. The game runs on its own engine, written from scratch in C++ with real ray tracing: no Unity, no Unreal. All pictures here are from the game.

## Download and play

| | Download | Needs |
| --- | --- | --- |
| **Windows** | [**NeonShuto-Windows.zip**](https://github.com/JanPernal/Racing-Game/releases/latest/download/NeonShuto-Windows.zip) | 64-bit Windows 10 (1903 or newer) or 11, 8 GB of memory. For ray tracing: NVIDIA RTX, AMD RX 6000, Intel Arc or newer. Other cards get a simpler picture |
| **Mac** | [**NeonShuto-Mac.zip**](https://github.com/JanPernal/Racing-Game/releases/latest/download/NeonShuto-Mac.zip) | Apple silicon (M1 or newer, M3 or newer recommended), macOS 15 or later |

**On Windows:** right-click the zip, choose **Extract All**, open the new folder and start **Neon Shuto.exe**. If Windows says "Windows protected your PC", choose **More info**, then **Run anyway**.

**On a Mac:** double-click the zip, then **Neon Shuto**. macOS will refuse the first time. Open **System Settings, Privacy & Security**, scroll down and choose **Open Anyway**.

Both warnings appear because the game is not signed with a paid developer certificate. If you would rather not trust a download, you can [build it yourself](#build-it-yourself) from the code on this page.

If it runs slowly, press **G** for the next graphics preset.

<table>
<tr><td><img src="docs/images/race.jpg" alt="Race on the Shuto Ring expressway"></td><td><img src="docs/images/mountains.jpg" alt="Mountain village in the evening sun"></td></tr>
<tr><td><img src="docs/images/snow.jpg" alt="Snowy High Pass"></td><td><img src="docs/images/beach.jpg" alt="Beach road after sunset"></td></tr>
<tr><td><img src="docs/images/cockpit.jpg" alt="View from the driver's seat in the rain"></td><td><img src="docs/images/crash.jpg" alt="Explosion after a crash at more than 200 km/h"></td></tr>
</table>

## What you can do

- Explore a 7 x 7 km map with about 300 km of roads and railways: city, suburbs, coast, forest, lake, wind farms, a speedway and a mountain drift road.
- Race on the city circuit or the expressway ring, or drive freely among traffic and trains.
- Choose from ten cars, in simulation or assisted driving, with a drift setup.
- Drive by day and night, in sun, rain, storm and fog.
- Play with the keyboard, an Xbox or PlayStation controller, or a steering wheel and pedals.
- Watch replays and take pictures in photo mode.
- Points for close overtaking and drifting, levels, achievements, a profile with pictures and banners, and a map you discover as you drive. Online play for five, on a small test server.

## Found a bug? Have an idea?

This is a beta, so every report helps. Pick whichever is easiest:

1. **In the game:** choose **Report a problem** in the title or pause menu. It opens a form in your browser with the version, your computer and your place on the map filled in. Nothing is sent until you press the button there.
2. **[Report a bug](https://github.com/JanPernal/Racing-Game/issues/new?template=bug.yml)** on GitHub. Pictures and videos are welcome.
3. **[Suggest an idea](https://github.com/JanPernal/Racing-Game/issues/new?template=idea.yml)** for the game.
4. **[Ask or talk in Discussions](https://github.com/JanPernal/Racing-Game/discussions)**, for example about how it runs on your computer.
5. **No GitHub account?** Reply to the post where you found this link.

[Known problems and what is new](CHANGELOG.md) · [All open reports](https://github.com/JanPernal/Racing-Game/issues)

## Controls

| | Keyboard | Xbox | PlayStation |
| --- | --- | --- | --- |
| Drive | W A S D or arrows | RT, LT, left stick | R2, L2, left stick |
| Handbrake | Space | A | Cross |
| Nitro | Shift | RB | R1 |
| Camera | C | Y | Triangle |
| Map | M | View | Create or Share |
| Back to the road | R | D-pad down | D-pad down |
| Pause | Esc | Menu | Options |

<details>
<summary><b>All controls, steering wheels and driving modes</b></summary>

Xbox, PlayStation 5 and PlayStation 4 controllers work by cable or Bluetooth. Every key, mouse button and controller button below can be changed in Settings, Controls, "Buttons and keys"; dead zones, steering curve, gearbox (automatic, manual or manual with clutch), ABS and vibration are on the same page.

Steering wheels and pedals: plug them in and choose Settings, Controls, "Wheel and pedals". Pick a row and press that pedal, or let "Set up everything" ask for each in turn, so any make can be set up. Pedals work without a wheel too: steer with the keyboard or a controller. A clutch, an H-shifter and an analogue handbrake work as well. Force feedback: on Windows through DirectInput; on the Mac only for the older Logitech wheels (G25, G27, G29, Driving Force GT) and Thrustmaster's T300 (new, not yet tried on a real one), other wheels steer there without force.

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

</details>

## Versions

The game is in **open beta**. Versions that start with 0 are test versions; 1.0 will be the first finished one. Your version stands under the title on the start screen, and [CHANGELOG.md](CHANGELOG.md) lists what changed. To update a download, close the game, download the new zip and replace the old folder or app. Your settings are kept.

## Build it yourself

This gives you the newest code, which can be ahead of the download. It is about 700 MB.

<details>
<summary><b>On a Mac</b></summary>

Needs Xcode's command line tools (`xcode-select --install`) and [CMake](https://cmake.org/download/) (or `brew install cmake`). Paste this into Terminal:

```bash
git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
cd Racing-Game
cmake -S . -B build && cmake --build build -j8
open "build/Neon Shuto.app"
```

To update later, close the game and run this inside the `Racing-Game` folder:

```bash
git pull && cmake -S . -B build && cmake --build build -j8
open "build/Neon Shuto.app"
```

</details>

<details>
<summary><b>On Windows</b></summary>

Needs 4 GB of free space and, for these commands, [Git](https://git-scm.com/downloads/win). Paste this into PowerShell:

```powershell
git clone --depth 1 https://github.com/JanPernal/Racing-Game.git
cd Racing-Game
& ".\Build for Windows.cmd"
```

Without Git: choose **Code, Download ZIP** on this page, then **Extract All**, and double-click **Build for Windows.cmd**.

The script lists the tools it is missing and, if you agree, downloads them (at most 294 MB). It installs nothing in Windows and needs no administrator rights: everything goes into `build\tools`, and deleting that folder removes it. When it is done it offers to start the game, which is `build\windows\Neon Shuto.exe`. On a PC with an NVIDIA RTX card it also offers DLSS (276 MB more).

To update later, close the game and run this inside the `Racing-Game` folder:

```powershell
git pull
& ".\Build for Windows.cmd"
```

If you used **Download ZIP**, download and extract the new ZIP and run **Build for Windows.cmd** in it; move the old `build\tools` folder into the new `build` folder first to avoid downloading the tools again.

</details>

## Under the hood

- Ray-traced reflections, shadows and occlusion on Metal and DirectX 12; MetalFX on the Mac.
- Car physics at 480 steps a second or more, breakable rails, trains with level crossings.
- Engine and effect sounds come from a synthesizer, not from recordings.
- The map was drawn from [two sketches](docs/reference).

| Folder | Contents |
| --- | --- |
| `src/`, `shaders/` | The game and its engine |
| `tools/` | Blender and Python scripts that make the models and the map |
| `assets/` | Finished models, map and surfaces the game loads |
| `scans/` | Original scans, needed only to rebuild the assets |
| `tests/` | Map, physics, game and sound tests: `ctest --test-dir build` |

[docs/state.md](docs/state.md) explains how everything works.

Scanned surfaces, skies and a few objects come from [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com) (CC0).
