#pragma once
#include "physics.h"
#include <array>
#include <cstdio>
#include <cstdlib>
#include <string>
struct Cluster { f3 lo, hi; uint32_t first, count; float maxDist; }; // up to 64 m of the world mesh; maxDist: beyond it nothing in here is worth a pixel
// 256 m square of the world mesh. Its clusters, and so its triangles, are stored one after another: quarter by quarter (part), and inside a quarter the big triangles first.
struct Zone { static constexpr float SIZE = 256; f3 lo, hi; int x, z; uint32_t cluster, clusters, part[5]; };
struct Model { uint32_t first, count, firstLow, countLow, solid = 0, mirror = 0; }; // cars: `solid` indices at the start are panes, which rays pass through, `mirror` ones at the end its mirrors' glass; index ranges in the shared index buffer
// Where things are inside a car, in metres; s points forward.
struct Cabin { float x, hipS, hipY, headS, headY, dashFront, dashRear, dashY, width, belt, back, wheelS, wheelY; };
struct CarModel { Cabin cab; float wbF, wbR, R, track[2]; f2 bonnet{0, 0}; float nose = 0; Model body, far, wheel[2], brake[2], steering; }; // from assets/cars.nsm and cars.txt, one for each of CARS: axles ahead of and behind the middle, wheels (front, rear) with their radius and half track. far: the body from a distance. bonnet: where its camera sits (forward, up), nose: the foremost point
struct Parked { f3 p, dir, color; bool kei; };
// What a model pack says about one of its models (assets/packs/*.txt, written by tools/world/kit.py): footprint, solid parts and lamps, all in the model's own space.
struct Spec { std::string kind, tags; float hx = 0, hz = 0, h = 0, weight = 1, breaks = 0; bool centre = false; struct Box { float cx, cz, hx, hz, y0, y1; }; std::vector<Box> boxes; std::vector<std::array<float, 12>> lights; };
// An instanced model: trees, houses, furniture. far[k] is the distance at which detail level k ends.
struct Prop { std::string name; int lods = 0; uint32_t first[3]{}, count[3]{}; float far[3]{}, radius = 1, height = 1; bool plant = false, traced = true; Model model{}; float trace = 170; Spec spec; }; // trace: how near it must be to take part in ray tracing
struct Occluder { f2 c, ax, h; float y0, y1; }; // a building seen as one solid block, a little smaller than it is
struct Placed { StaticInst i; uint16_t prop; bool hidden = false; uint32_t id = 0; };
// 64 m square of placed props, sorted by prop; the groups are listed from the farthest-reaching to the shortest, their members in random order. reach: how far away the last level of detail is still drawn; least, most: scale of the members (1 unless plants).
struct Tile { struct Group { uint16_t prop; uint32_t first, count; float reach, least, most; }; f3 lo, hi; uint32_t first, count; float reach; std::vector<Group> groups; };
struct Block { static constexpr float SIZE = 512; f3 lo, hi; uint32_t tile, tiles; float reach; }; // 512 m square of tiles
struct CarPark { enum Kind : int { RAMPS, DRUM, DRUMS, ROUND, HALL }; static constexpr float DRUM_R = 13, DRUM_GATE = DRUM_R * .7071068f; Kind kind; f3 p, out; int up, down, look; float X, Z, H, x, z0, z1, drive, walk; bool mall; std::vector<float> doors; std::vector<f4> pits; std::vector<std::vector<f3>> ways; }; // a garage (half sizes X, Z, floors H apart) with `up` floors above and `down` below the ground; DRUM_R: radius of a spiral tower, DRUM_GATE: how far its middle lies from the floors it opens onto; x, z0, z1: the paved lot around it; drive: length of the ways in, doors: where they are; pits: holes in the land (middle, half sizes); ways: through it, for --check
struct Scene {
  Net net; World world; Mesh mesh, decals; std::vector<Light> lights; std::vector<Cluster> clusters; std::vector<Zone> zones; std::vector<Block> blocks; std::vector<Occluder> occluders; std::vector<Parked> parked;
  std::vector<Prop> props; std::vector<Placed> placed; std::vector<Tile> tiles; std::vector<CarPark> carParks; std::vector<std::array<f2, 3>> lots; // lots: centre, axis, half size of everything built
  uint32_t worldIndexCount = 0, decalFirst = 0, decalCount = 0; size_t fixedV = 0, fixedI = 0; /* the mesh without the cars */ CarModel cars[CAR_TYPES]; Model cone, driver, helmet, hands, arm, tuft[2][3]; /* grass, short and tall, in three levels of detail, see grass.h */ f3 towerPos;
  struct Crossing { f3 p; int rail; float s; f3 at[2], across[2], face[2], lamp[2][2]; bool closed = false; float down = 0; int arm[2] = {-1, -1}; bool snapped[2] = {false, false}; }; /* arm: its collider */ std::vector<Crossing> levelCrossings; struct Station { int rail; float s; }; std::vector<Station> stations; struct Spinner { int kind; f3 p, axis; float speed; }; std::vector<Spinner> spinners; // props that turn round axis: wind turbines, the big wheel
  void build(const std::string& models);  // everything below, then clusters + instanced and dynamic models appended to one vertex/index buffer
  int prop(const std::string& name) const { for (size_t k = 0; k < props.size(); k++) if (props[k].name == name) return int(k); fprintf(stderr, "no model called %s\n", name.c_str()); exit(1); }
  int put(int prop, f3 p, float yaw, float scale = 1, f3 color = {1, 1, 1});     // returns a handle that stays valid while the world is being built
  void putRail(int prop, f3 a, f3 b, bool flip, Rail* rail);                      // a piece of barrier from a to b; flip: its back faces the other side
  void stretch(float rise, float length); // leans the prop placed last by `rise` metres per metre along its z axis and stretches it `length` times
  int hiddenVer = 0; std::vector<int> hiddenLog; static int armId(int crossing, int side) { return -2 - crossing * 2 - side; } bool isHidden(int id) const { return id >= 0 ? placed[size_t(id)].hidden : id < -1 && levelCrossings[size_t(-2 - id) / 2].snapped[(-2 - id) & 1]; } // ids below -1 are the arms of level crossings, which move and so are not placed
  void hide(int placedIndex, bool yes) { if (placedIndex < -1) levelCrossings[size_t(-2 - placedIndex) / 2].snapped[(-2 - placedIndex) & 1] = yes; if (placedIndex >= 0) { auto set = [&](int i, bool h) { placed[size_t(i)].hidden = h; hiddenVer++; hiddenLog.push_back(i); }; set(placedIndex, yes); for (auto& t : ties) if (t[0] == placedIndex) { bool cut = yes; for (auto& o : ties) cut |= o[1] == t[1] && placed[size_t(o[0])].hidden; if (cut != placed[size_t(t[1])].hidden) set(t[1], cut); } lampsOf(placedIndex, [&](size_t l) { lights[l].color = yes ? pfloat3{0, 0, 0} : shine[l]; }); } } // hiddenLog: what changed since the renderer last looked
  std::vector<std::array<int, 2>> ties; // pole and cable: a cable hangs only while both of its poles stand
  std::vector<std::pair<int, uint32_t>> lampLog; std::vector<pfloat3> shine; template <class F> void lampsOf(int id, F&& f) const { for (auto k = std::lower_bound(lampLog.begin(), lampLog.end(), std::make_pair(id, 0u)); k != lampLog.end() && k->first == id; ++k) f(size_t(k->second)); } // lampLog: which light belongs to which placed lamp, so that it goes out when the lamp falls; shine: what every light gives when it is whole
 private:
  Mesh propMesh; void loadModels(const std::string& path); void loadCars(const std::string& home); void loadPacks(const std::string& dir); void showroom(const char* names); void makeProps(); void addProp(const char* name, const std::vector<Mesh>& lods, f3 far, bool plant, float trace); void buildWorld(); void siteCarParks(); void buildPlaces(); void cluster(); void tile(); void stress();
};
Mesh makeCone(); Mesh makeDriver(); Mesh makeHelmet(); Mesh makeHands(); Mesh makeArm(); Mesh makeGinkgo(int seed, int lod); Mesh makeTuft(int kind, int lod); float patch(float x, float z);
// Sign atlas layout (v grows downward). kind: 0 vertical sign, 1 horizontal sign, 2 billboard, 3 road sign, 4 misc
inline f4 atlasRect(int kind, int i) {
  const float S = 1 / 4096.f; float x = 0, y = 0, w = 0, h = 0;
  switch (kind) { case 0: w = 256; h = 1024; x = (i % 16) * 256.f; y = 0; break; case 1: w = 1024; h = 256; x = (i % 4) * 1024.f; y = 1024 + (i / 4 % 4) * 256.f; break;
    case 2: w = 1024; h = 1024; x = (i % 4) * 1024.f; y = 2048; break; case 3: w = 1024; h = 512; x = (i % 4) * 1024.f; y = 3072; break; default: w = 512; h = 512; x = (i % 8) * 512.f; y = 3584; }
  return simd_make_float4((x + 3) * S, (y + 3) * S, (x + w - 3) * S, (y + h - 3) * S);
}
f3 atlasColor(int kind, int i);  // dominant glow colour of a sign, used for the light it casts
