// Every option in the settings menu, in one table. Portable: the menu, the renderer and the platform layer all read it from here.
#pragma once
#include <string>
#include <vector>
enum SettingPage { PAGE_DISPLAY, PAGE_GRAPHICS, PAGE_EFFECTS, PAGE_CAMERA, PAGE_WORLD, PAGE_SOUND, PAGES };
enum SettingId {
  S_MODE, S_RES, S_REFRESH, S_VSYNC, S_LIMIT, S_LATENCY, S_HDR, S_STATS,
#ifdef _WIN32
  S_WHITE, S_REFLEX, S_FRAMES, // only on Windows; none of these touches how the car drives
#endif
  S_PRESET, S_SCALE,
#ifdef _WIN32
  S_DLSS, S_CAS,
#endif
  S_TEX, S_ANISO, S_DETAIL, S_SHADOW, S_AO, S_REFL, S_ROUGH,
  S_VOLUME, S_GRID, S_WATER, S_CAUSTICS, S_PARTICLES, S_PLIGHT, S_MARKS, S_BLOOM, S_DOF, S_LENS,
  S_CAM, S_FOV, S_SMOOTH, S_SHAKE, S_MBLUR, S_GRAIN, S_SHARP, S_GRADE, S_REPLAY,
  S_WEATHER, S_TIME, S_DAYLEN, S_ASSIST, S_PHYSICS, S_TRAFFIC, S_GUIDE,
  S_VMASTER, S_VENGINE, S_VFX, S_VAMBIENT, S_VMUSIC,
  S_CAR, S_PAINT, SETTINGS // the last two are chosen in the garage
};
struct Setting { SettingPage page; const char* key; const char* name; const char* help; std::vector<const char*> options; int value; };
struct Settings {
  std::vector<Setting> all; int version = 0;  // version goes up with every change
  Settings();
  int operator[](SettingId i) const { return all[size_t(i)].value; }
  void change(SettingId i, int step);         // moves to the next or previous option, wrapping around
  void set(SettingId i, int value);
  void preset(int level);                     // 0 low, 1 medium, 2 high, 3 ultra
  bool load(const std::string& path); bool save(const std::string& path) const;
  float volume(SettingId i) const { float v = float((*this)[i]) / 10; return v * v * 1.0f; }
 private:
  void match();                               // names the preset that the current options add up to, or "custom"
};
extern const char* const PAGE_NAMES[PAGES];
