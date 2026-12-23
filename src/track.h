#pragma once
#include "geometry.h"
#include <string>
// Playable area. The light, rain-cover and collision grids all cover this square.
constexpr float LAND_X0 = -3584, LAND_X1 = 3584, LAND_Z0 = -3584, LAND_Z1 = 3584, WATER_Y = -2.6f, LAKE_Y = 9;
enum Biome : uint8_t { B_CITY, B_MODERN, B_SUBURB, B_COAST, B_NATURE, B_TRAD, B_HILLS, B_ALPS, B_SEA, B_LAKE }; // the regions of the map, as tools/world/biome.py numbers them

struct TrackSample { float tilt = 0; /* how much the surface rises per metre to the right */ f3 p, t, r; float s, k, hw; bool elevated, tunnel; bool rail[2]; uint8_t zone = B_SUBURB; bool guard[2] = {false, false}; float walk = 0; };  // k: signed curvature (+ = right); rail[0] left, [1] right; guard: a barrier there never gives way; walk: width of the pavement
struct Gap { float s, half; int side; };  // opening in the kerb and barriers for a junction; side 0 = both
enum RoadKind : uint8_t { AUTOBAHN, HIGHWAY, MAIN, SMALL, RAMP, RING, RAIL, RIVER };
struct RoadEnd { enum Type : int { NONE, TEE, BUTT, MERGE, LEAD, DEAD, STOP, OPEN }; int type = NONE, host = -1; float s = 0; }; // what the first and last sample join: at length s of track `host`
struct Track {
  std::vector<TrackSample> a; float length = 0; bool closed = true; RoadKind kind = MAIN; std::string name; std::vector<Gap> gaps; bool oneway = false; int twin = -1; RoadEnd end[2]; // twin: the other carriageway; one-way roads run in the direction of their samples
  static constexpr float CURB = 0.14f;
  void build(const std::vector<f3>& cp, bool loop, float halfWidth, int smooth);
  bool fast() const { return kind == AUTOBAHN || kind == HIGHWAY; } bool street() const { return kind == MAIN || kind == SMALL || kind == RING; } bool drivable() const { return kind < RAIL; }
  int wrap(int i) const { int n = int(a.size()); return closed ? ((i % n) + n) % n : std::clamp(i, 0, n - 1); }
  const TrackSample& at(int i) const { return a[size_t(wrap(i))]; }
  int segments() const { return int(a.size()) - (closed ? 0 : 1); }
  struct Hit { int i = 0; float s = 0, d = 0; f3 p, t, r; float hw = 0; bool elevated = false, tunnel = false; float walk = 0; };  // d: signed lateral, + = right
  Hit nearest(float x, float z, int hint = -1, int window = 14) const;
  Hit sample(float s) const;
  float railOffset(const TrackSample& q) const { return q.tunnel ? .75f : q.elevated ? 0.f : fast() ? .55f : .75f; } // from the road edge to the face of the barrier
  float railAt(int i) const { float o = 0; for (int k = -7; k <= 7; k++) o += railOffset(at(i + k)); return o / 15; } // eased, so the barrier line never has a step
  float railHeight(const TrackSample& q) const { return q.tunnel ? 6.f : q.elevated ? 1.75f : .9f; }
  bool nearGap(float s, float margin, int side = 0) const;
  float shoulder() const { return fast() ? 1.5f : kind == RAMP ? 1.4f : 1.2f; } float side(const TrackSample& q) const { return std::max(shoulder(), q.walk); } // width of what lies beside the asphalt
  void finish();
};
// Height field on a 4 m grid, split into the same triangles that are drawn.
struct Terrain {
  static constexpr float C = 4; static constexpr int W = int((LAND_X1 - LAND_X0) / C) + 1, H = int((LAND_Z1 - LAND_Z0) / C) + 1, TILE = 16;
  std::vector<float> h, edge; std::vector<uint8_t> step;  // step: grid spacing used to draw each tile, 0 = nothing to draw
  std::vector<uint8_t> zone; static constexpr int ZW = 449; Biome biome(float x, float z) const { int i = std::clamp(int((x - LAND_X0) / 16 + .5f), 0, ZW - 1), j = std::clamp(int((z - LAND_Z0) / 16 + .5f), 0, ZW - 1); return Biome(zone[size_t(j * ZW + i)]); }
  float at(float x, float z, f3* n = nullptr) const;
  float roadEdge(float x, float z) const;           // metres to the edge of the nearest road above ground, up to about 80; quick lookup for placing things
  float& v(int x, int z) { return h[size_t(z) * W + size_t(x)]; } float v(int x, int z) const { return h[size_t(z) * W + size_t(x)]; }
};
struct Paved { f2 c, ax, h; float y; }; // hard ground beside the roads: centre, direction of its x axis, half sizes, height
inline bool onPad(float x, float z) { return (x > -2560 && x < -1640 && z > 480 && z < 1540) || (x > -2060 && x < -1580 && z > 2580 && z < 3080); } // the airport and the container port, as PADS in tools/world/height.py
struct Net {
  std::vector<Paved> paved;
  std::vector<Track> r; Terrain ter; std::vector<f3> crossings; // crossings: where a railway meets a road on the level
  bool load(const std::string& file); // assets/map/map.bin, written by tools/world/mapfile.py
  int find(const char* name, int part = 0) const; // index of the part-th road called so, or -1
  // Height, normal and surface under (x,z) for something at height y.
  float ground(float x, float z, float y, f3* n = nullptr, bool* onRoad = nullptr, int* road = nullptr) const;
  struct Near { int road = -1; Track::Hit h; float dist = 1e9f; };
  Near nearest(float x, float z, float y = -1e9f, bool rails = false) const;  // closest road of all, any distance; rails: railways and rivers count too
  int covers(float x, float z, float y, int self = -1, float margin = 0) const; // road (other than self) whose asphalt lies here, or -1
  void index();  // rebuild the lookup grids after changing r
  float clearance(float x, float z) const { return nearest(x, z).dist; }
 private:
  struct Ref { uint16_t road; uint16_t i; }; std::vector<uint32_t> start, far; std::vector<Ref> refs, farRefs;
  static constexpr float GC = 8, FC = 64; static constexpr int GW = int((LAND_X1 - LAND_X0) / GC) + 1, GH = int((LAND_Z1 - LAND_Z0) / GC) + 1, FW = int((LAND_X1 - LAND_X0) / FC) + 1;
};
