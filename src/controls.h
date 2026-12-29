// What the player can press and what it does. Portable: the window code of each system reports keys, mouse and controllers as the codes below, everything after that is shared.
#pragma once
#include "geometry.h"
#include <string>
#include <vector>
// Keys carry the character printed on an American keyboard, the others follow. C_NONE: nothing bound.
enum Screen { DRIVING, MENU, FLYING }; // what the controls are for: the car, a menu, the photo camera or the marker on the map, which the left stick moves freely
enum Code : int { C_NONE = 0, K_SPACE = 32, K_ENTER = 128, K_ESC, K_TAB, K_BACK, K_DELETE, K_UP, K_DOWN, K_LEFT, K_RIGHT, K_SHIFT, K_RSHIFT, K_CTRL, K_ALT, K_CMD, K_HOME, K_END, K_PGUP, K_PGDN, K_NUM0, K_NUM9 = K_NUM0 + 9, K_NADD, K_NSUB, K_NMUL, K_NDIV, K_NDOT, K_F1, K_F12 = K_F1 + 11,
  M_LEFT, M_RIGHT, M_MIDDLE, M_4, M_5, M_WUP, M_WDOWN, M_XL, M_XR, M_YU, M_YD, // the last four: moving the mouse, or a finger on the touchpad
  P_A, P_B, P_X, P_Y, P_LB, P_RB, P_LT, P_RT, P_L3, P_R3, P_UP, P_DOWN, P_LEFT, P_RIGHT, P_MENU, P_VIEW, P_SHARE, P_TOUCH, P_PAD1, P_PAD2, P_PAD3, P_PAD4, P_LXL, P_LXR, P_LYU, P_LYD, P_RXL, P_RXR, P_RYU, P_RYD,
  W_B1, W_S1 = W_B1 + 64, W_UP = W_S1 + 64, W_DOWN, W_LEFT, W_RIGHT, CODES }; // buttons of a steering wheel, of whatever else stands beside it (shifter, handbrake, pedals), and the wheel's cross
inline bool isPad(int c) { return c >= P_A && c <= P_RYD; } inline bool isWheel(int c) { return c >= W_B1 && c < CODES; } inline bool isMouse(int c) { return c >= M_LEFT && c < P_A; }
enum Action { A_LEFT, A_RIGHT, A_GAS, A_BRAKE, A_HAND, A_GEARUP, A_GEARDOWN, A_NITRO, A_LOOKL, A_LOOKR, A_LOOKU, A_LOOKD, A_BACK, A_CAMERA, A_HORN, A_BEAM, A_BLINKL, A_BLINKR, A_HAZARD, A_RESET, A_MAP, A_PHOTO, A_ASSIST, A_NEXT, A_STATS, A_HIDE, A_PAUSE, A_CLUTCH, A_G1, A_G2, A_G3, A_G4, A_G5, A_G6, A_GR, ACTIONS };
struct ActionInfo { const char* key; const char* name; int code[4]; }; extern const ActionInfo ACTION[ACTIONS]; // key: in the settings file; code: two keys or mouse inputs, one on the controller, one on the steering wheel
// What a wheel and its pedals report differs from maker to maker, so nothing is assumed: the player shows it once, and that is kept here.
enum Role { R_STEER, R_GAS, R_BRAKE, R_CLUTCH, R_HAND, ROLES }; struct WheelAxis { uint32_t dev; int axis; float v, first; bool moved; }; // dev: maker and product; v: 0 to 1; moved: some report nonsense until they are touched
struct Wheeling { struct Axis { uint32_t dev = 0; int axis = -1; float rest = 0, full = 0, left = 0; bool operator==(const Axis&) const = default; } of[ROLES]; bool ready() const { return of[R_STEER].axis >= 0; } bool any() const { for (auto& k : of) if (k.axis >= 0) return true; return false; } float at(int role, const std::vector<WheelAxis>& a) const; bool operator==(const Wheeling&) const = default; // at: -1 to 1 for the wheel, 0 to 1 for the rest
  struct Press { std::vector<WheelAxis> calm; uint32_t dev = 0; int axis = -1; float peak = 0; }; int press(int role, const std::vector<WheelAxis>& a, Press& p); // one pedal alone: pressed all the way and let go. -1: not yet, else the role that had this axis before, or ROLES if it was free
  int learn(int role, const std::vector<WheelAxis>& a, const std::vector<WheelAxis>& calm, bool left = false); }; // from what moved since `calm`. 0: found, 1: nothing moved, 2: that one is taken
struct Binds {
  int code[ACTIONS][4]; Wheeling wheel; Binds() { reset(); } void reset(); bool operator==(const Binds& b) const;
  int put(int action, int slot, int c);                             // returns the action that had this input before and loses it, or -1. An input that does not belong in the slot changes nothing: -2
  bool uses(int from, int to) const; std::string hint(int action, int style) const; // hint: how to write it on screen for the device in use; style: see Input
};
std::string codeName(int c, int style); void learnKey(int c, char printed); // the keyboard may be lettered differently
struct Tuning { float left = .08f, right = .12f, trigger = .04f, curve = 1.4f, steer = 1, mouse = 1, lock = 1; }; // lock: the part of a wheel's travel that gives full lock; dead zones as parts of the travel; curve: exponent of the steering stick
struct Input { /* point: the left stick in menus, right and down; squeeze: right trigger minus left */ float steer = 0, throttle = 0, brake = 0; bool handbrake = false, lookBack = false, nitro = false, horn = false; f2 look{0, 0}, drag{0, 0}; bool grab = false; // held; look: right and up; grab: the right mouse button turns the camera, by drag radians since the last frame
  bool confirm = false, pause = false, quit = false, reset = false, camera = false, stats = false, debug = false, assist = false, travel = false, hide = false, map = false, back = false, photo = false, pad = false, beam = false, blinkL = false, blinkR = false, hazard = false; int shift = 0, menu = 0, side = 0, page = 0; f2 mouse{-1, -1}, pan{0, 0}, point{0, 0}; float zoom = 0, squeeze = 0; bool click = false, wipe = false, full = false, better = false; double at = 0; // from confirm on they happen once
  bool wheel = false; float pull = 0, clutch = 0, spin = 0; int gate = -2; const std::vector<WheelAxis>* axes = nullptr; // wheel: steer is where a steering wheel stands, spin how fast it is turned; pull: the handbrake; gate: gear of an H gearbox, see Car; axes: everything the wheels report, if there are any
  int pressed = C_NONE, style = -1; };                              // pressed: the last thing that went down, for binding; style: -1 keyboard and mouse, 0 Xbox, 1 PlayStation
class Devices { // the state of everything that can be pressed, filled in as events arrive
 public:
  void key(int c, bool down, bool again = false); void set(int c, float v); void tap(int c); void move(f2 d); void stick(int left, f2 v); void release(bool pad); // stick: x to the right, y up; release: forget what is held, of the controller or of the rest
  void axis(uint32_t dev, int axis, float v); void button(uint32_t dev, int n, bool down); void cross(int way); void unplug(uint32_t dev); // steering wheels: v 0 to 1, n from 0, way 0 to 7 clockwise from the top or anything else
  bool held(int c) const { return on[c]; } bool grabs(const Binds& b) const { return on[M_RIGHT] && !b.uses(M_RIGHT, M_RIGHT); } int style = 0; bool lastPad = false;
  Input read(const Binds& b, const Tuning& t, Screen screen, double now); // once per frame
 private:
  float v[CODES] = {}; bool on[CODES] = {}, hit[CODES] = {}, stale[CODES] = {}; int last = 0, menuKey = 0, sideKey = 0; f2 roll{0, 0}, glide{0, 0}, swipe{0, 0}; double at = 0, repeat = 0; f2 stickWas{0, 0}; std::vector<WheelAxis> axes; uint32_t main = 0; bool steers = false, lever = false, fresh = true; float wasAt = 0, stood = 0; int gate = -2; float gateFor = 0; // fresh: a menu has just opened and stick and triggers have not been let go yet; gateFor: how much longer a gear chosen by key is asked for; main: the wheel itself, whose buttons come first; steers: it moved last; lever: a gear is in
};
// Thrustmaster's T300 as its raw reports. Without Thrustmaster's driver it is T_ASLEEP, which also other wheels of theirs are: a PlayStation 3 controller, whose pedals come as buttons and only besides that as values.
constexpr uint32_t T_ASLEEP = 0x044FB65D, T_PS4 = 0x044FB66D, T_300 = 0x044FB66E, T_300F1 = 0x044FB66F; inline bool isT300(uint32_t id) { return id == T_ASLEEP || id == T_PS4 || id == T_300 || id == T_300F1; }
bool readT300(Devices& d, uint32_t id, const uint8_t* r, int n); // the wheel and three pedals; false: not a report with those in it
// PlayStation controllers as their raw reports, for systems whose own interface knows only Xbox ones. False: not a report with buttons in it.
bool readSony(Devices& d, int product, const uint8_t* r, int n); inline bool isSony(int vendor, int product) { return vendor == 0x054C && (product == 0x05C4 || product == 0x09CC || product == 0x0CE6 || product == 0x0DF2); }
