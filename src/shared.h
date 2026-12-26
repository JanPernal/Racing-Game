// Types shared between C++ and Metal. Keep layouts identical on both sides.
#pragma once
#if defined(__METAL_VERSION__) || (defined(__APPLE__) && !defined(NS_PORTABLE))
#include <simd/simd.h>
#else
#include "vec.h"
#endif
#ifdef __METAL_VERSION__
typedef packed_float3 pfloat3;
#else
#include <cstdint>
typedef unsigned int uint;
struct pfloat3 { float x, y, z; };
#endif

enum Mat : uint {
  M_ROAD, M_SIDEWALK, M_CONCRETE, M_OFFICE, M_APARTMENT, M_SHOP, M_METAL, M_EMISSIVE,
  M_SIGN, M_BARK, M_LEAF, M_WATER, M_CARBODY, M_RUBBER, M_RIM, M_GALV, M_GROUND,
  M_SKYLINE, M_ROOF, M_SCREEN, M_PLASTIC, M_DISC, M_PAINT, M_TUNNEL, M_KEIBODY, M_DECALSIGN,
  M_TERRAIN, M_KAWARA, M_SIDING, M_HOUSEWIN, M_WOOD, M_ROCK, M_VPAINT, M_GLASS, M_LAMP, M_TRIM, M_SCAN,
  M_CURTAIN, M_SNOW, M_SAND, M_STONE, M_THATCH, M_SHOJI, M_FALLS, M_RUST, M_BALLAST, M_GRASS, M_COUNT  // tools/make_assets.py writes these numbers
};

// What a triangle of a car is: the parameter of M_CARBODY, and with 64 added that of M_TRIM for the inside. tools/cars/kit.py writes these numbers.
enum Part : uint { P_PAINT, P_GLASS, P_TINT, P_LENS, P_REDLENS, P_BLACK, P_CHROME, P_PLASTIC, P_CARBON, P_BULB, P_DRL, P_TAIL, P_BRAKE, P_BLINK, P_BOWL, P_PLATE, P_ENAMEL, P_UNDER, P_SEAL, P_REVERSE, P_HONEY, P_LEATHER, P_SUEDE, P_CLOTH, P_CARPET, P_WOOD, P_BRUSHED, P_SCREEN, P_DIALS, P_STITCH, P_HEAD, P_AMBIENT, P_BELT, P_SOFT, P_TYRE, P_RIM, P_DISC, P_CALIPER, P_WIPER };
// 32 bytes. mat: low 8 bits material, high 24 bits a per-object parameter (seed / intensity / sizes).
// Layers of the surface pictures. The first eight have fixed jobs in the shaders; tools/make_surfaces.py writes all but 3, 4, 6 and 7, which are drawn at launch. M_SCAN's parameter is one of these.
enum Layer : uint { L_TRACK, L_PAVING, L_CONCRETE, L_TILE, L_METAL, L_SMUDGE, L_NOISE, L_WAVES, L_ASPHALT, L_OLDROAD, L_CEDAR, L_SAKURA, L_ZELKOVA, L_CLIFF, L_MOSSROCK, L_LITTER, L_GRASS, L_PLASTER, L_SHUTTER, L_SHEET, L_LEAVES, L_BARRIER, L_AIRCON, L_FERN, L_POLE, L_POLEBITS, L_BOULDER, L_SPRIG, L_LAMP, L_CABINET, L_MANHOLE,
  L_BRICK, L_OLDBRICK, L_RUST, L_CHIPPED, L_CRACKED, L_MEADOW, L_SCRATCH, L_PEEL, L_LAWN, L_COUNT };
struct Vertex {
  pfloat3 pos;
  uint normal;   // octahedral snorm16x2
  vector_float2 uv;
  uint mat;
  uint color;    // rgba8
};

struct Instance {
  matrix_float4x4 model;
  matrix_float4x4 prevModel;
  vector_float4 color;   // paint colour, w = brake light level
  uint indexOffset;
  uint flags;
  float headlights;
  float spin;            // a wheel: minus its angular speed, for blur; the player's body: 2 + turn signals
};

// A placed tree, house or piece of furniture. The model's +z axis points along (s, 0, c).
struct StaticInst { pfloat3 pos; float scale; float c, s; uint color; uint shape; };  // shape: two half floats, rise per metre along z and stretch along z (0 = none)

struct Light {
  pfloat3 pos; float radius;
  pfloat3 color; float cosOuter;  // cosOuter <= -1 : omni
  pfloat3 dir; float size;        // emitter radius, metres
};

// ---------------------------------------------------------------- the world and the grids laid over it
// Everything below follows from these few numbers. WORLD_BIG 1 is the 7.2 km map, 0 the 4.2 x 2.6 km one.
#ifndef WORLD_BIG
#define WORLD_BIG 1
#endif
#if WORLD_BIG
#define WORLD_MIN_X -3584.0f
#define WORLD_MIN_Z -3584.0f
#define WORLD_SIZE_X 7168.0f
#define WORLD_SIZE_Z 7168.0f
#define MAP_PIXEL 2.8f     // metres per pixel of the map picture
#else
#define WORLD_MIN_X -2900.0f
#define WORLD_MIN_Z -640.0f
#define WORLD_SIZE_X 4160.0f
#define WORLD_SIZE_Z 2624.0f
#define MAP_PIXEL 2.0f
#endif
#define WORLD_LOW -64.0f    // heights are stored as 16 bits between WORLD_LOW and WORLD_LOW + WORLD_RISE
#define WORLD_RISE 1024.0f
#define WORLD_TOP 940.0f    // above everything: rays that look straight down start here
// What the map picture covers, metres
#define MAP_X0 WORLD_MIN_X
#define MAP_Z0 WORLD_MIN_Z
#define MAP_W WORLD_SIZE_X
#define MAP_H WORLD_SIZE_Z

#define LIGHT_CELL 12.0f
#define LIGHT_GRID_W (int(WORLD_SIZE_X / LIGHT_CELL) + 1)
#define LIGHT_GRID_H (int(WORLD_SIZE_Z / LIGHT_CELL) + 1)
#define LIGHTS_PER_CELL 23
#ifdef __METAL_VERSION__
struct LightCell { ushort count; ushort idx[LIGHTS_PER_CELL]; };
#else
struct LightCell { uint16_t count; uint16_t idx[LIGHTS_PER_CELL]; }; // room for 65,535 lamps
#endif

// Baked light. Probes stand in columns, one every PROBE_STEP metres. The first PROBE_UP levels of a column start at the ground,
// the other PROBE_DECK stand on whatever road runs well above or below that ground: a bridge, an expressway, a tunnel.
// Fine probes exist only in a window that travels with the camera (addressed modulo its size) and are filled in square blocks;
// a coarse grid, one column in COARSE_STEP of the fine ones, covers the whole world.
#define PROBE_STEP 8.0f
#define PROBE_X int(WORLD_SIZE_X / PROBE_STEP)
#define PROBE_Z int(WORLD_SIZE_Z / PROBE_STEP)
#define PROBE_UP 8
#define PROBE_DECK 3
#define PROBE_Y (PROBE_UP + PROBE_DECK)
#define PROBE_TOP 60.0f     // the highest level above the ground, metres
#define PROBE_BLOCK 8       // columns along the side of a block
#define PROBE_WIN 128       // columns along the side of the window, a power of two
#define PROBE_FADE 40.0f    // the window melts into the coarse grid over this many metres
#define COARSE_STEP 4
#define COARSE_X (PROBE_X / COARSE_STEP)
#define COARSE_Z (PROBE_Z / COARSE_STEP)
struct BakeJob { int x, z, step, wrap, rays, spots, pass; }; // x, z: first column or map pixel; step: fine columns per probe; wrap: mask for the place in the texture; spots: places one probe averages over

#ifndef FROX_X
#define FROX_X 120  // the volumetric quality setting replaces these when the shaders are compiled
#define FROX_Y 68
#define FROX_Z 52
#endif
#define FROX_FAR 260.0f
#define RAINMAP_SIZE 2048
#define RAINMAP_EXTENT 1024.0f  // window that travels with the camera, addressed modulo its size

#define MAX_SCRATCH 24
#define MAX_DENT 8
struct Frame {
  matrix_float4x4 viewProj;       // jittered
  matrix_float4x4 viewProjNJ;     // no jitter
  matrix_float4x4 prevViewProjNJ;
  matrix_float4x4 invViewProj;    // inverse of jittered
  vector_float4 camPos;           // w = time
  vector_float4 prevCamPos;       // w = dt
  vector_float4 camRight, camUp, camFwd; // right.w = tan(fovx/2), up.w = tan(fovy/2)
  vector_float4 focus;            // carPos.xyz , w = focus distance
  vector_float4 carVel;           // player velocity, w = speed m/s
  vector_float2 res;              // render resolution in use
  vector_float2 outRes;
  vector_float2 texRes;           // allocated texture size
  vector_float2 jitter;           // pixels
  uint frame;
  uint reset;
  uint numDynLights;
  uint debugView;
  float rain;
  float exposureBias;
  float dofStrength;
  float motionBlur;
  float sharpen;
  float fade;
  float lensRain;
  float nearZ;
  vector_float2 rainCentre;
  vector_float4 weather;          // x wetness of open ground, y haze density, z lightning, w cloud cover
  vector_float4 look;             // x film grain, y bloom, z brightest value the display can show (1 = ordinary), w how much longer speed makes the motion blur towards the edges
  // Time of day. Lamps and the night sky are baked into the probes; daylight is worked out from where the sun stands.
  vector_float4 sun;              // direction to the sun, w: share of the daytime sky (0 at night)
  vector_float4 key;              // direction to the light that casts shadows, sun or moon, w: radius it appears to have, tangent
  vector_float4 keyCol;           // its irradiance at the ground, w: how strongly street lamps and windows are lit
  vector_float4 cloudCol;         // sunlight as it reaches the clouds, w: share of the night sky
  vector_float4 gradeLo, gradeHi, gradeMid; // colour grading: tint of the shadows + contrast, tint of the highlights + saturation, x picture brightness, y fade of blacks, z lowest exposure, w extra glow around what is bright
  vector_float4 carFwd, carUp;    // player's car body; carUp.w how far grass reaches from the camera, metres
  vector_float4 cabin;            // player's car: x engine speed 0 to 1, y km/h, z dirt, w 1 while the camera sits in the driver's seat
  vector_float4 loose;            // player's car: how far the front (x) and rear (y) bumper hangs down; z 1 while the picture is that of a dashcam, w how wet its windscreen is: 0 under a roof
  vector_float4 dent[MAX_DENT], dentDir[MAX_DENT]; // dents in the player's car: place + depth, direction
  vector_float4 probeWin;         // what the fine probes cover: x0, z0, x1, z1
  vector_uint4 marks;             // x number of scratches on the player's car
  vector_float4 scratch[2 * MAX_SCRATCH]; // pairs in car space: start + severity, end + seed
};
struct UIVert { vector_float2 pos; vector_float2 uv; vector_float4 color; vector_float4 p; };
