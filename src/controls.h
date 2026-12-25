// What the player can press and what it does. Portable: the window code of each system reports keys, mouse and controllers as the codes below, everything after that is shared.
#pragma once
#include "geometry.h"
#include <string>
// Keys carry the character printed on an American keyboard, the others follow. C_NONE: nothing bound.
enum Screen { DRIVING, MENU, FLYING }; // what the controls are for: the car, a menu, the photo camera
enum Code : int { C_NONE = 0, K_SPACE = 32, K_ENTER = 128, K_ESC, K_TAB, K_BACK, K_DELETE, K_UP, K_DOWN, K_LEFT, K_RIGHT, K_SHIFT, K_RSHIFT, K_CTRL, K_ALT, K_CMD, K_HOME, K_END, K_PGUP, K_PGDN, K_NUM0, K_NUM9 = K_NUM0 + 9, K_NADD, K_NSUB, K_NMUL, K_NDIV, K_NDOT, K_F1, K_F12 = K_F1 + 11,
  M_LEFT, M_RIGHT, M_MIDDLE, M_4, M_5, M_WUP, M_WDOWN, M_XL, M_XR, M_YU, M_YD, // the last four: moving the mouse, or a finger on the touchpad
  P_A, P_B, P_X, P_Y, P_LB, P_RB, P_LT, P_RT, P_L3, P_R3, P_UP, P_DOWN, P_LEFT, P_RIGHT, P_MENU, P_VIEW, P_SHARE, P_TOUCH, P_PAD1, P_PAD2, P_PAD3, P_PAD4, P_LXL, P_LXR, P_LYU, P_LYD, P_RXL, P_RXR, P_RYU, P_RYD, CODES };
inline bool isPad(int c) { return c >= P_A && c < CODES; } inline bool isMouse(int c) { return c >= M_LEFT && c < P_A; }
enum Action { A_LEFT, A_RIGHT, A_GAS, A_BRAKE, A_HAND, A_GEARUP, A_GEARDOWN, A_NITRO, A_LOOKL, A_LOOKR, A_LOOKU, A_LOOKD, A_BACK, A_CAMERA, A_HORN, A_BEAM, A_BLINKL, A_BLINKR, A_HAZARD, A_RESET, A_MAP, A_PHOTO, A_ASSIST, A_NEXT, A_STATS, A_HIDE, A_PAUSE, ACTIONS };
struct ActionInfo { const char* key; const char* name; int code[3]; }; extern const ActionInfo ACTION[ACTIONS]; // key: in the settings file; code: two keys or mouse inputs, one on the controller
struct Binds {
  int code[ACTIONS][3]; Binds() { reset(); } void reset(); bool operator==(const Binds& b) const;
  int put(int action, int slot, int c);                             // returns the action that had this input before and loses it, or -1. An input that does not belong in the slot changes nothing: -2
  bool uses(int from, int to) const; std::string hint(int action, int style) const; // hint: how to write it on screen for the device in use; style: see Input
};
std::string codeName(int c, int style); void learnKey(int c, char printed); // the keyboard may be lettered differently
struct Tuning { float left = .08f, right = .12f, trigger = .04f, curve = 1.4f, steer = 1, mouse = 1; }; // dead zones as parts of the travel; curve: exponent of the steering stick
struct Input { float steer = 0, throttle = 0, brake = 0; bool handbrake = false, lookBack = false, nitro = false, horn = false; f2 look{0, 0}, drag{0, 0}; bool grab = false; // held; look: right and up; grab: the right mouse button turns the camera, by drag radians since the last frame
  bool confirm = false, pause = false, quit = false, reset = false, camera = false, stats = false, debug = false, assist = false, travel = false, hide = false, map = false, back = false, photo = false, pad = false, beam = false, blinkL = false, blinkR = false, hazard = false; int shift = 0, menu = 0, side = 0, page = 0; f2 mouse{-1, -1}, pan{0, 0}; float zoom = 0; bool click = false, wipe = false, full = false, better = false; double at = 0; // from confirm on they happen once
  int pressed = C_NONE, style = -1; };                              // pressed: the last thing that went down, for binding; style: -1 keyboard and mouse, 0 Xbox, 1 PlayStation
class Devices { // the state of everything that can be pressed, filled in as events arrive
 public:
  void key(int c, bool down, bool again = false); void set(int c, float v); void tap(int c); void move(f2 d); void stick(int left, f2 v); void release(bool pad); // stick: x to the right, y up; release: forget what is held, of the controller or of the rest
  bool held(int c) const { return on[c]; } bool grabs(const Binds& b) const { return on[M_RIGHT] && !b.uses(M_RIGHT, M_RIGHT); } int style = 0; bool lastPad = false;
  Input read(const Binds& b, const Tuning& t, Screen screen, double now); // once per frame
 private:
  float v[CODES] = {}; bool on[CODES] = {}, hit[CODES] = {}, stale[CODES] = {}; int last = 0, menuKey = 0, sideKey = 0; f2 roll{0, 0}, glide{0, 0}, swipe{0, 0}; double at = 0, repeat = 0; f2 stickWas{0, 0};
};
// PlayStation controllers as their raw reports, for systems whose own interface knows only Xbox ones. False: not a report with buttons in it.
bool readSony(Devices& d, int product, const uint8_t* r, int n); inline bool isSony(int vendor, int product) { return vendor == 0x054C && (product == 0x05C4 || product == 0x09CC || product == 0x0CE6 || product == 0x0DF2); }
