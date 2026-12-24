# Neon Shuto

Open-world racing game with its own engine (C++20, Metal on the Mac, DirectX on Windows). No game engine, no third-party code in the game.

Read first: `docs/state.md` (how everything works). For the Windows version, the work in progress, read `docs/windows.md` next: it holds the goal, what exists, what is proven, and the next steps in order.

## What the owner wants

- As realistic and detailed as possible, smooth, low latency. Inspiration: Forza Horizon, Tokyo in the rain. Real ray tracing.
- Windows: the same picture as on the Mac or better, on DirectX 12 with full ray tracing.
- Accuracy before speed. Verify by running things; say plainly what was not tested.
- Dislikes from earlier versions: sudden stops on the road, unbalanced steering and grip, effect sounds that ring like metal pipes.

## Rules

- One source for both systems: change `shaders/*.metal`, never the HLSL that `tools/hlsl.py` writes. The Mac version must keep building and look the same.
- Keep to the style that is there: few files, dense code, short comments that say why. No stubs or TODOs. Create a file only when it is needed.
- Look up library and API documentation (Context7 if it is available) before writing against an API.
- Subagents: Opus 5.6 for the hardest parts, Sonnet 5.6 for repetitive ones, no other models. Read their diffs yourself. After a larger change have it reviewed independently.
- Ask the owner before: downloading anything (name, source, size), committing or pushing, publishing a release, spending credits, accepting a licence.
- This repository is public: no private data, keys or personal paths in it.
- Mesh order matters: `assets/baked/world.nsl` belongs to one exact mesh (see `src/bake.h`). Reordering vertices or indices makes the game reject it.
- Update `docs/state.md` and `docs/windows.md` before a session ends.
