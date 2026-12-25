#pragma once
#include "renderer.h"
#include "audio.h"
#include "nav.h"
#include "settings.h"
#include <map>
class Game {
 public:
  const World& world() const { return W; }
  void notify(const std::string& s) { msg = s; msgT = 1.6f; }
  enum State { Title, Countdown, Race, Finished, Roam }; State state = Title; bool paused = false, autopilot = false, showStats = false; AudioParams audio; int laps = 3; int choice = 0;
  enum Overlay { NoOverlay, SettingsMenu, MapScreen, Garage }; Overlay overlay = NoOverlay; int page = 0; Settings& set; float refresh = 60; bool hdrDisplay = false; Nav nav; bool menuOpen() const { return overlay != NoOverlay || paused || photo || state == Title; } Screen screen() const { return photo ? FLYING : menuOpen() ? MENU : DRIVING; } bool listening = false; float shakeLow = 0, shakeHigh = 0; void show(const std::string& name); void demoScratches(); void go(int place); void openMap(); // refresh: of the display, for the telemetry; listening: the next thing pressed is being bound; shake: how hard the two motors of a controller should run
  Game(Scene& s, Renderer& r, Settings& set); void startRace(); void startRoam(int place = 0); void start(); void update(float dt, Input in); void fill(FrameInput& f, f2 uiSize); World& world() { return W; } int camMode = 0; uint debugView = 0; f3 shotCam{0,0,0}, shotAt{0,0,0}; bool shotMode = false; bool quit = false;
 private:
  Scene& S; Renderer& R; World& W; Rng rng{99}; float t = 0, stateT = 0, raceT = 0, dt_ = 1 / 60.f, shake = 0, fade = 0; f3 cam{0,0,0}, camLook{0,0,0}, camUp{0,1,0}; float camYaw = 0, fov = 1.1f; bool cut = true; int lastCount = 9; std::vector<ParticleGPU> parts; std::map<uint64_t, m4> prev; std::vector<UIVert> ui; f2 us; std::vector<int> rank; std::vector<Cone> cones0; float msgT = 0; std::string msg; f3 lastPlayerV{0,0,0};
  int racers = 6, place = 0, assist = 1; bool tunnel = false; int roadNow = -1; std::string where; void rescue(Car& c); void traffic(); void stream(); bool streamed = false; Track circuit; void timetable(); void railway(float dt); void moving(FrameInput& f); void arrows(FrameInput& f); int arrowRoad = -1; void inst(FrameInput& f, uint64_t key, const Model* m, bool low, m4 x, f3 col, float brake, float head, float spin, float radius);
  struct Leg { float t, s, d; }; struct Line { int rail; float period; std::vector<Leg> legs, back; int trains, cars; }; struct Coach { int kind; f3 p, f; float v; int key; }; std::vector<Line> lines; std::vector<Coach> coaches; static constexpr float WAIT = 22; static float legTime(float d); struct Run { float s, v, way; }; Run trainAt(const Line& L, int dir, int k, float t) const; float railT = 0, railBase = 0; Biome biomeAt(f3 p) const { return S.net.ter.biome(p.x, p.z); } void sound(const Car& me); float hitT = -1, hitG = 0; int lastGear = 1; static constexpr int CAMS = 7, bonnetCam = 3, bumperCam = 4, skyCam = 5, cabCam = 6;
  // menus
  struct Button { f2 a, b; int id; }; std::vector<Button> buttons; bool mapFromCar = false, hdrSeen = false; int scaleSeen = -1, row = 0, pauseRow = 0, pin = 0, seen = -1; f2 mouse{-1, -1}, lastMouse{-1, -1}, mapAt{0, 0}, mapPan{0, 0}; float garageA = 0, mapScale = 1, mapZoom = 1, menuT = 0; bool menus(float dt, const Input& in); void drawSettings(); void drawMap(); void drawGarage(); void dress(Car& c); CarSpec chosen() const; void drawTelemetry(); bool binding = false; int bindRow = 0, bindCol = 0, bindTop = 0, style = -1; float listenT = 0; std::string bindNote; void bindMenu(float dt, const Input& in, int hit); void drawBinds(); std::string tip(std::initializer_list<std::pair<int, const char*>> l) const; const char* press(const char* keys, int pad) const; std::string hint(int action) const { return set.binds.hint(action, style); } bool spot(f2 a, f2 size, int id); void applySettings(); void title(int item); void pauseItem(int item);
  // the player's lamps and the head behind the wheel
  bool beams = false; int blink = 0; float blinkT = 0, turned = 0, lookYaw = 0, tilt = 0; bool lookedBack = false, ownClick = false; void hush() { shakeLow = shakeHigh = 0; audio.horn = audio.gas = 0; } bool winks(int i) const { return W.cars[size_t(i)].signal && fmodf(t + float(i) * .37f, .72f) < .38f; } /* the indicators of the everyday traffic, each to its own beat */ bool lit() const { return blink && fmodf(blinkT, .72f) < .38f; } void lamps(float dt, const Input& in); void feel(const Car& me, float dt); int feltGear = 1; float knock = 0; // blink: 1 left, 2 right, 3 both; ownClick: the mouse button just bound is still to be let go; hush: nothing goes on shaking or sounding while the drive stands still
  // weather
  struct Sky { float rain, wet, haze, cloud, storm; }; Sky wx{1, 1, 1, .76f, 0}; int wxKind = 4, wxAuto = 4; float wxT = 100, flash = 0, boltT = 6; std::vector<float> rumble; void weather(float dt); static Sky skyOf(int kind);
  // time of day, in hours
 public: float hour = 21; float forceCloud = -1; bool holdTime = false, bare = false; private: float hourNow() const; void clock(float dt); Daylight daylight() const;
  // marks on the player's car
  std::vector<std::array<f4, 2>> scratches; size_t scratchAt = 0; f3 scrapeA{0, 0, 0}, scrapeB{0, 0, 0}; float scrapeT = 9, scrapeK = 0; std::vector<std::array<f4, 2>> dents; f2 loose{0, 0}; float dirt = 0; void heal() { scratches.clear(); dents.clear(); loose = V2(0, 0); dirt = 0; } void bodywork(float dt);
  struct Body { f3 v{0, 0, 0}; float roll = 0, pitch = 0, heat[4] = {}; simd_quatf q = simd_quaternion(0.f, V3(0, 1, 0)); }; std::vector<Body> bodies; float lastThr = 0, popT = 0; int pops = 0; void cabins(FrameInput& f, int i, simd_quatf q, f3 o); void scratch(const Car& c, float dt);
  // filmed, not driven: see cinema.cpp
 public: bool intros = false, replaying = false, photo = false, snap = false; void startReplay(); void startPhoto(); private: // snap: the player pressed the shutter
  static constexpr float INTRO = 7.2f; float intro = 0; int lastPart = -1; void introCamera(); bool cutAt(int part); struct Snap { f3 p, v; simd_quatf q; float steer, brake, throttle, rpm, load, now, want, omega[4], comp[4], slip[4]; int gear, signal; }; struct Take { float t = 0; std::vector<Snap> c; }; struct Event { float t; Break b; float weight; bool shown = false, gone = false; };
  std::vector<Take> takes; size_t takeAt = 0, takeN = 0; float recT = 0, clockT = 0, playT = 0, playSpeed = 1, replayedDirt = 0, stashClock = 0; std::vector<Event> happened; std::vector<Car> stash; std::vector<Piece> stashPieces; std::vector<ParticleGPU> stashParts; void record(float dt); void forget(); const Take& take(size_t i) const; void rewind(); void endReplay(); void showTake(float at); void replay(float dt); void direct(float d, float real);
  int shotKind = -1, shotNo = -1; float shotLeft = 0, shotAge = 0, shotSide = 1, hiddenT = 0; f3 shotPos{0, 0, 0}, shotRel{0, 0, 0}, aim{0, 0, 0};
  struct Photo { f3 p{0, 0, 0}, v{0, 0, 0}; float yaw = 0, pitch = 0, roll = 0, fov = .8f, focus = 6, blur = .6f, ev = 0, keepHour = 0; bool wasPaused = false; } ph; bool photoPanel = true, padSeen = false; void endPhoto(); void photoMode(float dt, Input in); void photoAdjust(int k, int s); void photoHud(); void filmHud();
  // things knocked down
  uint32_t pieceId = 0; float mendT = 0, underT = 0, drown = 0; // underT: seconds the car has been covered by water; drown: how far the picture has faded on the way back to the road
  void wreck(float dt); void spray(f3 p, f3 v, float size, float life, f4 col, float kind, float floor = -99);
  std::vector<float> frames; size_t frameAt = 0; double sampleAt = 0;
  void placeGrid(); void bookkeeping(float dt); void camera(float dt, const Input& in); void indoors(f3 pos); void particles(float dt); void hud(); 
  void quad(f2 a, f2 b, f2 ua, f2 ub, f4 c, f4 p); void rect(f2 a, f2 sz, f4 c, float r = 0); void arc(f2 c, float r, float inner, float a0, float a1, f4 col); float text(const std::string& s, f2 p, float size, f4 c, int face = 0, int align = 0); void line(f2 a, f2 b, float w, f4 c);
};
