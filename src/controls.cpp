#include "controls.h"
#include <algorithm>
#include <cmath>
#include <cstring>
const ActionInfo ACTION[ACTIONS] = {
  {"steer_left", "Steer left", {'A', K_LEFT, P_LXL}}, {"steer_right", "Steer right", {'D', K_RIGHT, P_LXR}}, {"accelerate", "Accelerate", {'W', K_UP, P_RT}}, {"brake", "Brake and reverse", {'S', K_DOWN, P_LT}}, {"handbrake", "Handbrake", {K_SPACE, 0, P_A}},
  {"gear_up", "Gear up", {'E', 0, P_B}}, {"gear_down", "Gear down", {'Q', 0, P_X}}, {"nitro", "Nitro", {K_SHIFT, 0, P_RB}},
  {"look_left", "Look left", {'J', 0, P_RXL}}, {"look_right", "Look right", {'L', 0, P_RXR}}, {"look_up", "Look up", {'I', 0, P_RYU}}, {"look_down", "Look down", {'K', 0, P_RYD}}, {"look_back", "Look back", {'V', 0, P_LB}}, {"camera", "Change camera", {'C', 0, P_Y}},
  {"horn", "Horn", {'H', 0, P_R3}}, {"high_beam", "High beam", {'B', 0, P_L3}}, {"indicator_left", "Indicator left", {',', 0, P_LEFT}}, {"indicator_right", "Indicator right", {'.', 0, P_RIGHT}}, {"hazard", "Hazard lights", {'/', 0, P_UP}},
  {"reset", "Back to the road", {'R', 0, P_DOWN}}, {"map", "Map", {'M', 0, P_VIEW}}, {"photo", "Photo mode", {'P', 0, P_TOUCH}}, {"assist", "Change assist", {'X', 0, 0}}, {"next_place", "Next place", {'T', 0, 0}}, {"telemetry", "Telemetry", {K_TAB, 0, 0}}, {"hide_interface", "Hide the interface", {K_F1, 0, 0}}, {"pause", "Pause", {0, 0, P_MENU}}};
void Binds::reset() { for (int a = 0; a < ACTIONS; a++) memcpy(code[a], ACTION[a].code, sizeof code[a]); }
bool Binds::operator==(const Binds& b) const { return !memcmp(code, b.code, sizeof code); }
bool Binds::uses(int from, int to) const { for (auto& a : code) for (int c : a) if (c >= from && c <= to) return true; return false; }
static bool holds(int a) { return a <= A_HAND || (a >= A_NITRO && a <= A_BACK) || a == A_HORN; } // the rest happens once per press, which the movement of a mouse is not
int Binds::put(int a, int slot, int c) { if (a < 0 || a >= ACTIONS || slot < 0 || slot > 2 || c < 0 || c >= CODES || c == K_ESC || (c && isPad(c) != (slot == 2)) || (c >= M_XL && c <= M_YD && !holds(a))) return -2; int was = -1; if (c) for (int k = 0; k < ACTIONS; k++) for (int& q : code[k]) if (q == c) { q = C_NONE; if (k != a) was = k; } code[a][slot] = c; return was; }

static char printed[128] = {};
void learnKey(int c, char p) { if (c > 32 && c < 127) printed[c] = p >= 'a' && p <= 'z' ? char(p - 32) : p > 32 && p < 127 ? p : 0; }
std::string codeName(int c, int style) {
  if (c <= 0 || c >= CODES) return "-"; if (c == K_SPACE) return "SPACE"; if (c < 127) return std::string(1, printed[c] ? printed[c] : char(c)); if (c >= K_NUM0 && c <= K_NUM9) return "NUM " + std::to_string(c - K_NUM0); if (c >= K_F1 && c <= K_F12) return "F" + std::to_string(c - K_F1 + 1);
  switch (c) { case K_ENTER: return "ENTER"; case K_ESC: return "ESC"; case K_TAB: return "TAB"; case K_BACK: return "BACKSPACE"; case K_DELETE: return "DELETE"; case K_UP: return "UP"; case K_DOWN: return "DOWN"; case K_LEFT: return "LEFT"; case K_RIGHT: return "RIGHT"; case K_SHIFT: return "SHIFT"; case K_RSHIFT: return "RIGHT SHIFT"; case K_CTRL: return "CTRL"; case K_ALT: return "ALT"; case K_CMD: return "CMD"; case K_HOME: return "HOME"; case K_END: return "END"; case K_PGUP: return "PAGE UP"; case K_PGDN: return "PAGE DOWN"; case K_NADD: return "NUM +"; case K_NSUB: return "NUM -"; case K_NMUL: return "NUM *"; case K_NDIV: return "NUM /"; case K_NDOT: return "NUM .";
    case M_LEFT: return "LEFT CLICK"; case M_RIGHT: return "RIGHT CLICK"; case M_MIDDLE: return "MIDDLE CLICK"; case M_4: return "MOUSE 4"; case M_5: return "MOUSE 5"; case M_WUP: return "SCROLL UP"; case M_WDOWN: return "SCROLL DOWN"; case M_XL: return "MOUSE LEFT"; case M_XR: return "MOUSE RIGHT"; case M_YU: return "MOUSE UP"; case M_YD: return "MOUSE DOWN"; default: break; }
  static const char* const N[2][CODES - P_A] = {
    {"A", "B", "X", "Y", "LB", "RB", "LT", "RT", "L STICK PRESS", "R STICK PRESS", "D-PAD UP", "D-PAD DOWN", "D-PAD LEFT", "D-PAD RIGHT", "MENU", "VIEW", "SHARE", "TOUCHPAD", "PADDLE 1", "PADDLE 2", "PADDLE 3", "PADDLE 4", "L STICK LEFT", "L STICK RIGHT", "L STICK UP", "L STICK DOWN", "R STICK LEFT", "R STICK RIGHT", "R STICK UP", "R STICK DOWN"},
    {"CROSS", "CIRCLE", "SQUARE", "TRIANGLE", "L1", "R1", "L2", "R2", "L3", "R3", "D-PAD UP", "D-PAD DOWN", "D-PAD LEFT", "D-PAD RIGHT", "OPTIONS", "CREATE", "SHARE", "TOUCHPAD", "PADDLE 1", "PADDLE 2", "PADDLE 3", "PADDLE 4", "L STICK LEFT", "L STICK RIGHT", "L STICK UP", "L STICK DOWN", "R STICK LEFT", "R STICK RIGHT", "R STICK UP", "R STICK DOWN"}};
  return isPad(c) ? N[style == 1][c - P_A] : "-"; }
std::string Binds::hint(int a, int style) const { int c = style >= 0 ? code[a][2] : code[a][0] ? code[a][0] : code[a][1]; if (!c && a == A_PAUSE) c = style >= 0 ? P_MENU : K_ESC; return c ? codeName(c, style) : ""; }

void Devices::set(int c, float x) { // a value counts as pressed from just past half way, and as released well below that
  if (c <= 0 || c >= CODES) return; v[c] = std::isfinite(x) ? clampf(x, 0, 1) : 0; if (!on[c] && v[c] > .55f) { on[c] = hit[c] = true; last = c; lastPad = isPad(c); } else if (on[c] && v[c] < .35f) on[c] = false; if (isPad(c) && v[c] > .3f) lastPad = true; }
void Devices::key(int c, bool down, bool again) {
  if (down) { if (c == K_DOWN || c == 'S') menuKey = 1; if (c == K_UP || c == 'W') menuKey = -1; if (c == K_RIGHT || c == 'D') sideKey = 1; if (c == K_LEFT || c == 'A') sideKey = -1; } if (!again) set(c, down); } // menus repeat while a key is held
void Devices::tap(int c) { hit[c] = true; last = c; lastPad = false; }
void Devices::move(f2 d) { roll += d; }
void Devices::stick(int left, f2 s) { const int k = left ? P_LXL : P_RXL; set(k, -s.x); set(k + 1, s.x); set(k + 2, s.y); set(k + 3, -s.y); }
void Devices::release(bool pad) { for (int c = 1; c < CODES; c++) if (isPad(c) == pad) { v[c] = 0; on[c] = hit[c] = false; } if (pad) lastPad = false; else glide = roll = V2(0, 0); }
Input Devices::read(const Binds& b, const Tuning& t, Screen screen, double now) {
  const bool menu = screen != DRIVING;
  Input in; const float dt = at > 0 ? clampf(float(now - at), 0, .1f) : 0; at = in.at = now; in.style = lastPad ? style : -1; in.pressed = last; swipe = swipe * expf(-5 * dt) + roll; if (!last && std::max(fabsf(swipe.x), fabsf(swipe.y)) > 260) { in.pressed = fabsf(swipe.x) > fabsf(swipe.y) ? (swipe.x > 0 ? M_XR : M_XL) : swipe.y > 0 ? M_YD : M_YU; swipe = V2(0, 0); } // a long quick stroke, not the way to a button
  if (!menu && grabs(b)) { in.grab = true; in.drag = V2(roll.x, -roll.y) * (.0055f * t.mouse); roll = V2(0, 0); }
  // The mouse turns an imaginary wheel that slowly runs back to the middle.
  for (int k : {int(P_A), int(P_B), int(P_X), int(K_ENTER), int(M_LEFT)}) stale[k] = on[k] && (menu || stale[k]); // what chose in the menu does nothing in the car until it has been let go
  if (menu) roll = V2(0, 0); glide = glide * expf(-(simd_length(roll) > 0 ? .4f : 2.2f) * dt) + roll * (.0028f * t.mouse); glide = menu ? V2(0, 0) : V2(clampf(glide.x, -1, 1), clampf(glide.y, -1, 1)); roll = V2(0, 0); float w[CODES]; memcpy(w, v, sizeof w); for (int k = 0; k < CODES; k++) if (stale[k]) w[k] = 0; w[M_XL] = std::max(0.f, -glide.x); w[M_XR] = std::max(0.f, glide.x); w[M_YU] = std::max(0.f, -glide.y); w[M_YD] = std::max(0.f, glide.y);
  // Dead zones. A stick is measured along its own direction, so that it does not snap to the axes; full travel is reached a little before the rim, which worn sticks no longer touch.
  auto past = [](float x, float dead) { return clampf((x - dead) / std::max(.97f - dead, .05f), 0, 1); };
  for (int k : {int(P_LXL), int(P_RXL)}) { f2 s = V2(v[k + 1] - v[k], v[k + 2] - v[k + 3]); const float l = simd_length(s), g = l > 1e-4f ? past(std::min(l, 1.f), k == P_LXL ? t.left : t.right) / l : 0; s *= g; w[k] = std::max(0.f, -s.x); w[k + 1] = std::max(0.f, s.x); w[k + 2] = std::max(0.f, s.y); w[k + 3] = std::max(0.f, -s.y); }
  w[P_LT] = past(v[P_LT], t.trigger); w[P_RT] = past(v[P_RT], t.trigger);
  auto level = [&](int a) { float m = 0; for (int c : b.code[a]) if (c) m = std::max(m, hit[c] && c != P_LT && c != P_RT && c < P_LXL && (c < M_XL || c > M_YD) ? 1.f : w[c]); return m; }; auto once = [&](int a) { for (int c : b.code[a]) if (c && hit[c]) return true; return false; };
  auto turn = [&](int a) { float m = 0; for (int c : b.code[a]) if (c) { float x = w[c]; if (c >= P_LXL) x = std::min(1.f, powf(x, t.curve) * t.steer); m = std::max(m, x); } return m; };
  in.steer = turn(A_RIGHT) - turn(A_LEFT); in.throttle = level(A_GAS); in.brake = level(A_BRAKE); in.handbrake = level(A_HAND) > .5f; in.nitro = level(A_NITRO) > .5f; in.horn = level(A_HORN) > .5f; in.lookBack = level(A_BACK) > .5f; in.look = V2(level(A_LOOKR) - level(A_LOOKL), level(A_LOOKU) - level(A_LOOKD));
  in.shift = int(once(A_GEARUP)) - int(once(A_GEARDOWN)); in.camera = once(A_CAMERA); in.beam = once(A_BEAM); in.blinkL = once(A_BLINKL); in.blinkR = once(A_BLINKR); in.hazard = once(A_HAZARD); in.reset = once(A_RESET); in.map = once(A_MAP); in.photo = once(A_PHOTO); in.assist = once(A_ASSIST); in.travel = once(A_NEXT); in.stats = once(A_STATS); in.hide = once(A_HIDE);
  // Finding one's way through menus never changes, whatever is bound.
  bool menuPad = false; for (int c : b.code[A_PAUSE]) menuPad |= c == P_MENU; for (auto& a : b.code) if (&a != &b.code[A_PAUSE]) menuPad |= a[2] == P_MENU; in.pause = once(A_PAUSE) || hit[K_ESC] || (!menuPad && hit[P_MENU]); in.confirm = hit[K_ENTER] || hit[P_A]; in.back = hit[K_ESC] || (menu && hit[P_B]); in.menu = menuKey; in.side = sideKey; in.wipe = hit[K_DELETE] || hit[K_BACK] || hit[P_Y]; in.full = hit[K_F1 + 10] || (hit['F'] && !b.uses('F', 'F')); in.better = hit['G'] && !b.uses('G', 'G'); in.debug = hit[K_F1 + 8] && !b.uses(K_F1 + 8, K_F1 + 8);
  if (menu) { in.page = int(hit['E'] || hit[P_RB]) - int(hit['Q'] || hit[P_LB]); in.travel |= hit['T'] || hit[P_X]; in.map |= hit['M']; in.pan = V2(w[P_RXR] - w[P_RXL], w[P_RYD] - w[P_RYU]) * 9; const bool stick = screen == MENU; f2 s = V2(float(int((stick && on[P_LXR]) || on[P_RIGHT]) - int((stick && on[P_LXL]) || on[P_LEFT])), float(int((stick && on[P_LYD]) || on[P_DOWN]) - int((stick && on[P_LYU]) || on[P_UP]))); const bool fresh = s.x != stickWas.x || s.y != stickWas.y; if (fresh) repeat = now + .38; if ((s.x != 0 || s.y != 0) && (fresh || now > repeat)) { if (!fresh) repeat = now + .09; if (s.y != 0) in.menu = int(s.y); else in.side = int(s.x); in.pad = true; } stickWas = s; } else stickWas = V2(0, 0);
  memset(hit, 0, sizeof hit); last = menuKey = sideKey = 0; return in; }

bool readSony(Devices& d, int product, const uint8_t* r, int n) {
  const bool five = product == 0x0CE6 || product == 0x0DF2; const uint8_t* s; int buttons, lt, rt; // sticks, then where the rest stands behind them
  if (n >= 10 && r[0] == 0x01 && (!five || n != 64)) s = r + 1, buttons = 4, lt = 7, rt = 8; // DualShock 4, and both in the short form Bluetooth starts with
  else if (n >= 11 && r[0] == 0x01) s = r + 1, buttons = 7, lt = 4, rt = 5; else if (five && n >= 12 && r[0] == 0x31) s = r + 2, buttons = 7, lt = 4, rt = 5; else if (!five && n >= 12 && r[0] == 0x11) s = r + 3, buttons = 4, lt = 7, rt = 8; else return false;
  auto ax = [](uint8_t v) { return clampf((float(v) - 127.5f) / 127.5f, -1, 1); }; d.style = 1; d.stick(1, V2(ax(s[0]), -ax(s[1]))); d.stick(0, V2(ax(s[2]), -ax(s[3]))); d.set(P_LT, float(s[lt]) / 255); d.set(P_RT, float(s[rt]) / 255);
  const int a = s[buttons], b = s[buttons + 1], c = s[buttons + 2], hat = a & 15; auto put = [&](int code, bool down) { d.set(code, down); }; put(P_UP, hat == 7 || hat <= 1); put(P_RIGHT, hat >= 1 && hat <= 3); put(P_DOWN, hat >= 3 && hat <= 5); put(P_LEFT, hat >= 5 && hat <= 7); put(P_X, a & 16); put(P_A, a & 32); put(P_B, a & 64); put(P_Y, a & 128); put(P_LB, b & 1); put(P_RB, b & 2); put(P_VIEW, b & 16); put(P_MENU, b & 32); put(P_L3, b & 64); put(P_R3, b & 128); put(P_TOUCH, c & 2); if (product == 0x0DF2) { put(P_PAD1, c & 64); put(P_PAD2, c & 128); } return true; }
