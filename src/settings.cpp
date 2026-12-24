#include "settings.h"
#include <algorithm>
#include <cstdio>
#include <cstring>
const char* const PAGE_NAMES[PAGES] = {"DISPLAY", "GRAPHICS", "EFFECTS", "CAMERA", "WORLD", "SOUND"};
static const std::vector<const char*> ONOFF = {"OFF", "ON"}, LMH = {"LOW", "MEDIUM", "HIGH"}, VOL = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"};
Settings::Settings() {
  all = {
    {PAGE_DISPLAY, "display_mode", "Display mode", "Full screen gives the game its own space and the most direct path to the display", {"WINDOW", "BORDERLESS", "FULL SCREEN"}, 0},
    {PAGE_DISPLAY, "resolution", "Display resolution", "Size of the finished image. Automatic follows the window", {"AUTOMATIC", "720p", "900p", "1080p", "1440p", "NATIVE"}, 0},
    {PAGE_DISPLAY, "refresh", "Refresh rate", "Highest native follows the display. Unlimited draws as many frames as the chip can, without VSync", {"HIGHEST NATIVE", "UNLIMITED"}, 0},
    {PAGE_DISPLAY, "vsync", "VSync", "Shows each frame exactly on a refresh. Turning it off can lower latency. Always off when the refresh rate is unlimited", ONOFF, 1},
    {PAGE_DISPLAY, "frame_limit", "Frame rate limit", "A lower limit keeps a fanless computer cooler and steadier", {"OFF", "30", "60", "90", "120", "144", "240"}, 0},
    {PAGE_DISPLAY, "low_latency", "Low latency", "Reads your controls as late as possible before each frame, the way Reflex does. Applies while VSync is on", {"OFF", "ON", "ON + JUST IN TIME"}, 1},
    {PAGE_DISPLAY, "hdr", "HDR", "Brighter lamps and reflections on displays that support it", ONOFF, 0},
    {PAGE_DISPLAY, "telemetry", "Telemetry", "Frame rate, latency and graphics load on screen", {"OFF", "FPS", "FULL"}, 0},
#ifdef _WIN32
    {PAGE_DISPLAY, "hdr_white", "HDR brightness", "How bright ordinary white is in HDR, in nits. Lamps and the sun go higher", {"100", "150", "200", "250", "300", "400"}, 2},
    {PAGE_DISPLAY, "reflex", "NVIDIA Reflex", "Your controls reach the screen sooner. Boost keeps the clock of the card up", {"OFF", "ON", "ON + BOOST"}, 1},
    {PAGE_DISPLAY, "frame_generation", "DLSS Frame Generation", "Adds pictures between the drawn ones: smoother, not quicker to steer. 3x, 4x: RTX 50", {"OFF", "2x", "3x", "4x"}, 0},
#endif

    {PAGE_GRAPHICS, "preset", "Quality preset", "Sets everything on this page and most of Effects at once", {"LOW", "MEDIUM", "HIGH", "ULTRA", "CUSTOM"}, 2},
#ifdef _WIN32
    {PAGE_GRAPHICS, "render_scale", "3D resolution", "Automatic adapts so the frame rate holds. Above 100 % edges get smoother still", {"AUTOMATIC", "50 %", "67 %", "80 %", "100 %", "125 %", "150 %"}, 0},
    {PAGE_GRAPHICS, "dlss", "DLSS Super Resolution", "Rebuilds a sharp image from fewer pixels, DLAA from all. Replaces 3D resolution", {"OFF", "DLAA", "QUALITY", "BALANCED", "PERFORMANCE", "ULTRA PERFORMANCE"}, 0},
    {PAGE_GRAPHICS, "cas", "FidelityFX CAS", "AMD's sharpening, on every graphics card. Replaces Sharpening on the camera page", {"OFF", "LOW", "MEDIUM", "HIGH"}, 0},
#else
    {PAGE_GRAPHICS, "render_scale", "3D resolution", "Automatic adapts so the frame rate holds. MetalFX rebuilds the full image from it", {"AUTOMATIC", "50 %", "67 %", "80 %", "100 %"}, 0},
#endif
    {PAGE_GRAPHICS, "textures", "Texture resolution", "Size of each surface texture", {"512", "1024", "2048"}, 1},
    {PAGE_GRAPHICS, "anisotropic", "Anisotropic filter", "Keeps road and walls sharp at flat angles", {"OFF", "2x", "4x", "8x", "16x"}, 3},
    {PAGE_GRAPHICS, "detail", "Detail distance", "How far away trees, houses and street furniture keep their detail", {"NEAR", "NORMAL", "FAR", "VERY FAR"}, 1},
    {PAGE_GRAPHICS, "shadows", "Shadows", "Screen space is cheaper but misses anything outside the picture", {"OFF", "SCREEN SPACE", "RAY TRACED", "RAY TRACED HIGH"}, 2},
    {PAGE_GRAPHICS, "ambient_occlusion", "Ambient occlusion", "Soft darkening in corners and under cars", {"OFF", "SCREEN SPACE", "RAY TRACED", "RAY TRACED HIGH"}, 2},
    {PAGE_GRAPHICS, "reflections", "Reflections", "Screen space can only mirror what is in the picture", {"BAKED ONLY", "SCREEN SPACE", "RAY TRACED", "RAY TRACED HIGH"}, 2},
    {PAGE_GRAPHICS, "static_reflections", "Matte reflections", "How rough a surface may be before it uses baked reflections instead", LMH, 1},

    {PAGE_EFFECTS, "volumetrics", "Volumetric quality", "Resolution of the haze that light beams travel through", {"OFF", "LOW", "MEDIUM", "HIGH"}, 2},
    {PAGE_EFFECTS, "weather_grid", "Weather volumes", "Drifting banks of haze and heavier or lighter rain across the map", {"OFF", "LOW", "HIGH"}, 1},
    {PAGE_EFFECTS, "water", "Water quality", "Number of wave layers on the bay", LMH, 1},
    {PAGE_EFFECTS, "caustics", "Caustics", "Light rippling on walls and bridges above the water", ONOFF, 1},
    {PAGE_EFFECTS, "particles", "Particle density", "Raindrops, splashes, spray and sparks", LMH, 1},
    {PAGE_EFFECTS, "particle_light", "Particle lighting", "Number of lamps that light each drop and cloud of spray", LMH, 1},
    {PAGE_EFFECTS, "scratches", "Scratches on the car", "Scrapes stay on the paint until you change car or restart", ONOFF, 1},
    {PAGE_EFFECTS, "bloom", "Bloom", "Glow around bright lamps", {"OFF", "SOFT", "NORMAL", "STRONG"}, 2},
    {PAGE_EFFECTS, "depth_of_field", "Depth of field", "Blurred background in the menu and after the finish", ONOFF, 1},
    {PAGE_EFFECTS, "lens", "Drops on the lens", "Water on the glass in the bumper camera", ONOFF, 1},

    {PAGE_CAMERA, "camera", "Camera", "Also on the C key while driving", {"CHASE NEAR", "CHASE", "CHASE FAR", "BONNET", "BUMPER", "HELICOPTER", "COCKPIT"}, 0},
    {PAGE_CAMERA, "field_of_view", "Field of view", "Wider feels faster and shows more", {"60", "65", "70", "75", "80", "85", "90", "95", "100"}, 2},
    {PAGE_CAMERA, "camera_smooth", "Camera movement", "How gently the camera follows the car", {"TIGHT", "NORMAL", "SMOOTH", "VERY SMOOTH"}, 1},
    {PAGE_CAMERA, "camera_shake", "Camera shake", "Vibration at speed and on impact", {"OFF", "LOW", "NORMAL"}, 1},
    {PAGE_CAMERA, "motion_blur", "Motion blur", "Blur along the direction of movement", {"OFF", "LOW", "MEDIUM", "HIGH"}, 2},
    {PAGE_CAMERA, "film_grain", "Film grain", "Fine noise like photographic film", {"OFF", "LOW", "MEDIUM", "HIGH"}, 1},
    {PAGE_CAMERA, "sharpening", "Sharpening", "Extra crispness after scaling", {"OFF", "LOW", "MEDIUM", "HIGH"}, 2},
    {PAGE_CAMERA, "colour_style", "Colour style", "Cinematic follows the light: warm and teal at sunset, blue under the moon", {"NEUTRAL", "CINEMATIC", "VIVID"}, 1},
    {PAGE_CAMERA, "replay", "Replay after a race", "The last minute, filmed from the roadside; also in the pause menu", ONOFF, 1},

    {PAGE_WORLD, "sky", "Weather", "Changing moves through all of them. Wet roads have less grip", {"CHANGING", "CLEAR", "OVERCAST", "DRIZZLE", "RAIN", "STORM", "FOG"}, 0},
    {PAGE_WORLD, "time", "Time of day", "Changing lets the sun rise and set while you drive", {"CHANGING", "SUNRISE", "MORNING", "MIDDAY", "GOLDEN HOUR", "SUNSET", "DUSK", "NIGHT"}, 0},
    {PAGE_WORLD, "day_length", "Length of a day", "How long one full day and night takes while the time is changing", {"12 MIN", "24 MIN", "48 MIN", "96 MIN"}, 1},
    {PAGE_WORLD, "assist", "Driving assist", "Also on the X key while driving", {"SIMULATION", "SPORT", "ASSISTED"}, 1},
    {PAGE_WORLD, "physics", "Physics rate", "Simulation steps per second for every car", {"480 Hz", "960 Hz"}, 0},
    {PAGE_WORLD, "traffic", "Traffic", "Everyday cars on the roads. Applies the next time you start", {"OFF", "LIGHT", "NORMAL"}, 2},
    {PAGE_WORLD, "guidance", "Route guidance", "Line on the small map and turn directions to your destination", ONOFF, 1},

    {PAGE_SOUND, "volume", "Master volume", "", VOL, 9}, {PAGE_SOUND, "volume_engine", "Engines", "", VOL, 10}, {PAGE_SOUND, "volume_effects", "Tyres, wind and impacts", "", VOL, 10}, {PAGE_SOUND, "volume_ambience", "Rain and surroundings", "", VOL, 10}, {PAGE_SOUND, "volume_music", "Music", "Grows with speed and with the race", VOL, 6},
    {PAGES, "car", "Car", "", {"0", "1", "2", "3", "4"}, 0}, {PAGES, "paint", "Paint", "", {"0", "1", "2", "3", "4", "5", "6", "7"}, 0}};
}
static const SettingId IN_PRESET[] = {S_TEX, S_ANISO, S_DETAIL, S_SHADOW, S_AO, S_REFL, S_ROUGH, S_VOLUME, S_GRID, S_WATER, S_CAUSTICS, S_PARTICLES, S_PLIGHT};
static const int LEVELS[4][std::size(IN_PRESET)] = {{0, 2, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0}, {1, 3, 1, 2, 1, 1, 0, 1, 1, 1, 0, 1, 1}, {1, 3, 1, 2, 2, 2, 1, 2, 1, 1, 1, 1, 1}, {2, 4, 3, 3, 3, 3, 2, 3, 2, 2, 1, 2, 2}};
void Settings::preset(int l) { l = std::clamp(l, 0, 3); for (size_t i = 0; i < std::size(IN_PRESET); i++) all[IN_PRESET[i]].value = LEVELS[l][i]; all[S_PRESET].value = l; version++; }
void Settings::match() { for (int l = 0; l < 4; l++) { bool same = true; for (size_t i = 0; i < std::size(IN_PRESET); i++) same &= all[IN_PRESET[i]].value == LEVELS[l][i]; if (same) { all[S_PRESET].value = l; return; } } all[S_PRESET].value = 4; }
void Settings::set(SettingId i, int v) { auto& s = all[size_t(i)]; v = std::clamp(v, 0, int(s.options.size()) - 1); if (i == S_PRESET && v < 4) { preset(v); return; } if (s.value == v) return; s.value = v; version++; for (auto k : IN_PRESET) if (k == i) match(); }
void Settings::change(SettingId i, int step) { auto& s = all[size_t(i)]; int n = i == S_PRESET ? 4 : int(s.options.size()), v = s.value; bool scale = s.page == PAGE_SOUND || i == S_FOV; v = scale ? std::clamp(v + step, 0, n - 1) : v >= n ? (step > 0 ? 0 : n - 1) : (v + step % n + n) % n; set(i, v); }
bool Settings::load(const std::string& path) {
  FILE* f = fopen(path.c_str(), "r"); if (!f) return false; char key[64]; int v; while (fscanf(f, "%63s %d", key, &v) == 2) for (auto& s : all) if (!strcmp(s.key, key)) s.value = std::clamp(v, 0, int(s.options.size()) - 1); fclose(f); match(); version++; return true; }
bool Settings::save(const std::string& path) const { FILE* f = fopen(path.c_str(), "w"); if (!f) return false; for (auto& s : all) fprintf(f, "%s %d\n", s.key, s.value); return fclose(f) == 0; }
