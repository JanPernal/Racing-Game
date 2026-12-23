#pragma once
#include "track.h"
#include <atomic>
// What gives way when a car hits it hard enough, and what flies off. SOLID never does.
enum Stuff : uint8_t { SOLID, STEEL, MASONRY, WOODY, CABINET };
struct Collider { f2 c, ax, h; float y0, y1, bounce; float strength = 0; uint8_t stuff = SOLID; bool gone = false; int prop = -1; };  // vertical prism: centre, unit x axis, half extents (xz), y range
// Guard rails, walls and fences: a chain of thin two-sided segments. Contact normals come from the chain, never from segment ends.
struct Rail { f2 a, b; float ya, yb, height; float strength = 0; uint8_t stuff = SOLID; bool gone = false; int prop = -1; }; // strength: closing speed in m/s at which it breaks; prop: the picture of it
struct Break { int index, prop; bool rail; uint8_t stuff; f3 p, v, n; float speed; int car; };  // something just gave way: where, how fast the car was, direction it was pushed
// Wreckage: tumbles, comes to rest and is taken away. A tree turns about its foot instead.
struct Piece { f3 p{0,0,0}, v{0,0,0}, w{0,0,0}; simd_quatf q = simd_quaternion(0.f, V3(0,1,0)); f3 half{.1f,.1f,.1f}; float life = 5, scale = 1; int model = 0; f3 color{1,1,1}; bool tree = false, rest = false; float lean = 0, fall = 0, yaw = 0; f3 axis{1,0,0}; float drop = 0; uint32_t id = 0; };  // drop: how far the origin of its picture lies below p
struct Controls { float steer = 0, throttle = 0, brake = 0; bool handbrake = false; };
struct Wheel { f3 local; float omega = 0, angle = 0, steer = 0, comp = 0, load = 0, slip = 0, slipAngle = 0, lag = 0; bool contact = false, road = true; f3 cp{0,0,0}; };
struct CarSpec { float mass = 1420, power = 1, grip = 1.16f, steerLock = 0.62f; f3 half = {0.92f, 0.62f, 2.24f}; float wbF = 1.33f, wbR = 1.32f, track = .79f, driveF = .32f; }; // axle positions ahead of and behind the centre, half track, front share of the engine torque
// The cars to choose from. `model` is the body shape, `revs` scales the engine note to that engine's own range.
struct CarType { const char* name; const char* about; int model, engine; float revs; CarSpec spec; };
constexpr int CAR_TYPES = 5, CAR_MODELS = 4, KEI_MODEL = 4; extern const CarType CARS[CAR_TYPES];
struct Car {
  CarSpec spec; f3 p{0,0,0}, v{0,0,0}, w{0,0,0}; simd_quatf q = simd_quaternion(0.f, V3(0,1,0));
  Wheel wh[4]; Controls in; float steer = 0, rpm = 1000, shiftT = 0, engineLoad = 0; int gear = 1; int assist = 1; bool reversing = false; // assist 0: simulation, 1: sport, 2: full
  float axleAngle = 0, slipRange = .15f; // direction of travel at the front axle, and the slip angle that full lock asks for
  float impact = 0; float pushFrom = -9, pushLast = -9; f3 impactP{0,0,0}, impactN{0,1,0}; float scrape = 0; int hint = -1, road = -1; bool parked = false;
  int body = 0, model = 0;               // 0 sports car of shape `model`, 1 kei car, 2 + n: scene prop n
  int lane = -1, home = -1, laneDir = 1, look = 0; float laneS = 0, laneD = 0, laneV = 0, laneWant = 0, laneNow = 0; f3 laneVel{0,0,0}; uint32_t laneSeed = 1; float turnU = 1, turnL = 1; f3 turnP[2]{}, turnD[2]{}; bool laneLost = false; float laneTop = 12; // everyday traffic: follows road `lane` until something hits it
  // race bookkeeping
  float s = 0, d = 0, lapStart = 0, bestLap = 0, lastLap = 0, progress = 0; int lap = 0; bool finished = false; float finishT = 0; float wrongWay = 0, stuck = 0;
  float aiSkill = 1, aiOffset = 0; f3 color{1,1,1};
  static constexpr float COM = 0.47f, R = 0.335f; f3 inertia() const { return V3(2100, 2350, 620) * clampf(spec.mass / 1420, .4f, 3); }
  f3 right() const { return simd_act(q, V3(1,0,0)); } f3 up() const { return simd_act(q, V3(0,1,0)); } f3 fwd() const { return simd_act(q, V3(0,0,-1)); }
  float speed() const { return simd_dot(v, fwd()); }
  void place(f3 ground, f3 dir);
  f3 meshOrigin() const { return p - up() * COM; }
};
struct Cone { f3 p{0,0,0}, v{0,0,0}, w{0,0,0}; simd_quatf q = simd_quaternion(0.f, V3(0,1,0)); bool awake = false; int hint = -1; };
struct Halt { int road; float s; int dir; int phase; bool side; }; // stop line of a traffic light: for whoever drives in direction dir along `road`; side: on the smaller road
inline int lightAt(int phase, bool side, float t) { float u = fmodf(t + float(phase) * 3.25f, 26); if (u < 0) u += 26; if (side) u = fmodf(u + 12.5f, 26); return u < (side ? 9.f : 10.f) ? 2 : u < (side ? 12.f : 12.5f) - .5f ? 1 : 0; } // 2 green, 1 amber, 0 red; the shader has the same table
struct World {
  float now = 0; std::vector<Halt> halts; std::vector<std::vector<int>> haltsOf; std::vector<std::pair<f3, bool>> gates; // now: the clock of the traffic lights; gates: level crossings and whether they are closed
  void leave(Car& c, int e); void spawn(Car& c, int road, float s, uint32_t seed);
  const Net* net = nullptr; const Track* track = nullptr; std::vector<Collider> cols; std::vector<Rail> rails; std::vector<Car> cars; std::vector<Cone> cones; std::vector<Break> breaks; std::vector<Piece> pieces; std::vector<std::pair<int, float>> broken; float clock = 0; // broken: what is missing (rails counted after the colliders) and since when; track: the route the AI is racing on
  struct RoadRail { int rail, road, seg; float u0, u1; int side; }; std::vector<RoadRail> addRoadRails(); void buildGrid(); void step(float dt); void aiDrive(int i, float dt); void drive(Car& c, float dt);
  void stepCar(Car& c, float dt); void collideStatic(Car& c); void collideCars(Car& a, Car& b); void stepCone(Cone& k, float dt);
  void collideGround(Car& c); bool smash(Car& c, int index, bool rail, f3 at, f3 n); void stepPieces(float dt); void mend(f3 far, float range, std::vector<int>* shown); void contact(Car& a, Car* b, f3 cp, f3 n, float depth, float bounce);
  static constexpr float STEP = 1.0f / 480; float stepT = STEP, acc = 0, wetness = 1; void advance(float dt); void setRate(int hz) { stepT = 1.0f / float(hz); } // wetness 0 to 1: a dry road grips better
  template <class F> void nearby(float x, float z, F&& f) const { int k = cellOf(x, z); if (k >= 0) for (int i : grid[size_t(k)]) if (!cols[size_t(i)].gone) f(cols[size_t(i)]); }
  template <class F> void nearRails(float x, float z, F&& f) const { int k = cellOf(x, z); if (k >= 0) for (int i : railGrid[size_t(k)]) if (!rails[size_t(i)].gone) f(rails[size_t(i)]); }
  float cameraClip(f3 from, f3 to) const; // fraction of the segment that is free of colliders
 private:
  static constexpr float GC = 14; static constexpr int GW = int((LAND_X1 - LAND_X0) / GC) + 1, GH = int((LAND_Z1 - LAND_Z0) / GC) + 1;
  static int cellOf(float x, float z) { int cx = int(floorf((x - LAND_X0) / GC)), cz = int(floorf((z - LAND_Z0) / GC)); return cx >= 0 && cz >= 0 && cx < GW && cz < GH ? cz * GW + cx : -1; }
  std::vector<std::vector<int>> grid, railGrid;
};
constexpr float GEARS[] = {0, 3.35f, 2.24f, 1.63f, 1.27f, 1.02f, 0.84f}; constexpr float FINAL = 3.75f, REDLINE = 7800, IDLE = 950;
float engineTorque(float rpm);
