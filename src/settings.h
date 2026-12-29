// Every option in the settings menu, in one table. Portable: the menu, the renderer and the platform layer all read it from here.
#pragma once
#include "controls.h"
#include <string>
#include <vector>
enum SettingPage { PAGE_DISPLAY, PAGE_GRAPHICS, PAGE_EFFECTS, PAGE_CAMERA, PAGE_WORLD, PAGE_CONTROLS, PAGE_SOUND, PAGES };
enum SettingId {
  S_MODE, S_RES, S_REFRESH, S_VSYNC, S_LIMIT, S_LATENCY, S_HDR, S_STATS, S_COUNT,
#ifdef _WIN32
  S_WHITE, S_REFLEX, S_FRAMES, // only on Windows; none of these touches how the car drives
#endif
  S_PRESET, S_SCALE,
#ifdef _WIN32
  S_DLSS, S_CAS,
#endif
  S_TEX, S_ANISO, S_DETAIL, S_GRASS, S_SHADOW, S_AO, S_REFL,
  S_MIRROR,
  S_ROUGH,
  S_VOLUME, S_GRID, S_WATER, S_CAUSTICS, S_PARTICLES, S_PLIGHT, S_MARKS, S_BLOOM, S_DOF, S_LENS,
  S_CAM, S_FOV, S_SMOOTH, S_SHAKE, S_MBLUR, S_RUSHSHAKE, S_RUSHBLUR, S_RUSHVIEW, S_RUSHWIND, S_GRAIN, S_SHARP, S_GRADE, S_DASHCAM, S_REPLAY,
  S_WEATHER, S_TIME, S_DAYLEN, S_PHYSICS, S_TRAFFIC, S_GUIDE, S_ARROWS, S_LINE, S_POINTS,
  S_BINDS, S_WHEEL, S_ASSIST, S_DRIFT, S_GEARBOX, S_ABS, S_LOCK, S_FORCE, S_FORCESIDE, S_STEER, S_CURVE, S_DEADL, S_DEADR, S_DEADT, S_RUMBLE, S_LOOKSPEED, S_INVERT, S_MOUSE,
  S_VMASTER, S_VENGINE, S_VFX, S_VAMBIENT, S_VMUSIC, S_VPOINTS,
  S_CAR, S_PAINT, S_GLOW, SETTINGS // the last three are chosen in the garage; S_BINDS only opens a list
};
struct Setting { SettingPage page; const char* key; const char* name; const char* help; std::vector<const char*> options; int value; };
struct Settings {
  std::vector<Setting> all; Binds binds; int worn[16] = {-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1}; /* the paint a car had when it was last left, see choose */ int version = 0;  // version goes up with every change
  Settings();
  int operator[](SettingId i) const { return all[size_t(i)].value; }
  void change(SettingId i, int step);         // moves to the next or previous option, wrapping around
  void set(SettingId i, int value);
  void choose(int car);                       // another car, with its paint
  void preset(int level);                     // 0 low, 1 medium, 2 high, 3 ultra
  int level() const;                          // the preset that the options come closest to; what is automatic follows it
  bool load(const std::string& path); bool save(const std::string& path) const;
  Tuning tuning() const;
  float volume(SettingId i) const { float v = float((*this)[i]) / 10; return v * v * 1.0f; }
 private:
  void match();                               // names the preset that the current options add up to, or "custom"
};
extern const char* const PAGE_NAMES[PAGES];
