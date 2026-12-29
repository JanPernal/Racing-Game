#include "settings.h"
#include "physics.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
const char* const PAGE_NAMES[PAGES] = {"DISPLAY", "GRAPHICS", "EFFECTS", "CAMERA", "WORLD", "CONTROLS", "SOUND"};
static const std::vector<const char*> ONOFF = {"OFF", "ON"}, LMH = {"LOW", "MEDIUM", "HIGH"}, VOL = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"}, DEAD = {"0 %", "2 %", "4 %", "6 %", "8 %", "10 %", "12 %", "15 %", "20 %", "25 %", "30 %"};
Settings::Settings() {
  all = {
    {PAGE_DISPLAY, "display_mode", "Display mode", "Full screen gives the game its own space and the most direct path to the display", {"WINDOW", "BORDERLESS", "FULL SCREEN"}, 0},
    {PAGE_DISPLAY, "resolution", "Display resolution", "Size of the finished image. Automatic follows the window and is smaller on low quality", {"AUTOMATIC", "720p", "900p", "1080p", "1440p", "NATIVE"}, 0},
    {PAGE_DISPLAY, "refresh", "Refresh rate", "Highest native follows the display. Unlimited draws as many frames as the chip can, without VSync", {"HIGHEST NATIVE", "UNLIMITED"}, 0},
    {PAGE_DISPLAY, "vsync", "VSync", "Shows each frame exactly on a refresh. Turning it off can lower latency. Always off when the refresh rate is unlimited", ONOFF, 1},
    {PAGE_DISPLAY, "frame_limit", "Frame rate limit", "A lower limit keeps a fanless computer cooler and steadier", {"OFF", "30", "60", "90", "120", "144", "240"}, 0},
    {PAGE_DISPLAY, "low_latency", "Low latency", "Reads your controls as late as possible before each frame, the way Reflex does. Applies while VSync is on", {"OFF", "ON", "ON + JUST IN TIME"}, 1},
    {PAGE_DISPLAY, "hdr", "HDR", "Brighter lamps and reflections on displays that support it", ONOFF, 0},
    {PAGE_DISPLAY, "telemetry", "Telemetry", "Frame rate, latency and graphics load on screen", {"OFF", "FPS", "FULL"}, 0},
    {PAGE_DISPLAY, "statistics", "Anonymous statistics", "Counts starts, minutes and modes for the makers of the game. No name, no account, nothing that tells who you are", ONOFF, 1},
#ifdef _WIN32
    {PAGE_DISPLAY, "hdr_white", "HDR brightness", "How bright ordinary white is in HDR, in nits. Lamps and the sun go higher", {"100", "150", "200", "250", "300", "400"}, 2},
    {PAGE_DISPLAY, "reflex", "NVIDIA Reflex", "Your controls reach the screen sooner. Boost keeps the clock of the card up", {"OFF", "ON", "ON + BOOST"}, 1},
    {PAGE_DISPLAY, "frame_generation", "DLSS Frame Generation", "Adds pictures between the drawn ones: smoother, not quicker to steer. 3x, 4x: RTX 50", {"OFF", "2x", "3x", "4x"}, 0},
#endif

    {PAGE_GRAPHICS, "preset", "Quality preset", "Sets everything on this page and most of Effects at once", {"LOW", "MEDIUM", "HIGH", "ULTRA", "CUSTOM"}, 2},
#ifdef _WIN32
    {PAGE_GRAPHICS, "render_scale", "3D resolution", "Automatic follows the preset and the frame rate. Above 100 % edges get smoother still", {"AUTOMATIC", "50 %", "67 %", "80 %", "100 %", "125 %", "150 %"}, 0},
    {PAGE_GRAPHICS, "dlss", "DLSS Super Resolution", "Rebuilds a sharp image from fewer pixels, DLAA from all. Replaces 3D resolution", {"OFF", "DLAA", "QUALITY", "BALANCED", "PERFORMANCE", "ULTRA PERFORMANCE"}, 0},
    {PAGE_GRAPHICS, "cas", "FidelityFX CAS", "AMD's sharpening, on every graphics card. Replaces Sharpening on the camera page", {"OFF", "LOW", "MEDIUM", "HIGH"}, 0},
#else
    {PAGE_GRAPHICS, "render_scale", "3D resolution", "Automatic follows the preset and the frame rate. MetalFX rebuilds the full image from it", {"AUTOMATIC", "50 %", "67 %", "80 %", "100 %"}, 0},
#endif
    {PAGE_GRAPHICS, "textures", "Texture resolution", "Size of each surface texture", {"512", "1024", "2048"}, 1},
    {PAGE_GRAPHICS, "anisotropic", "Anisotropic filter", "Keeps road and walls sharp at flat angles", {"OFF", "2x", "4x", "8x", "16x"}, 3},
    {PAGE_GRAPHICS, "detail", "Detail distance", "How far away trees, houses and street furniture keep their detail", {"NEAR", "NORMAL", "FAR", "VERY FAR"}, 1},
    {PAGE_GRAPHICS, "grass", "Grass and undergrowth", "Blades of grass, ferns and bushes on the ground, and how far away they grow", {"OFF", "NEAR", "NORMAL", "FAR"}, 2},
    {PAGE_GRAPHICS, "shadows", "Shadows", "Screen space is cheaper but misses anything outside the picture", {"OFF", "SCREEN SPACE", "RAY TRACED", "RAY TRACED HIGH"}, 2},
    {PAGE_GRAPHICS, "ambient_occlusion", "Ambient occlusion", "Soft darkening in corners and under cars", {"OFF", "SCREEN SPACE", "RAY TRACED", "RAY TRACED HIGH"}, 2},
    {PAGE_GRAPHICS, "reflections", "Reflections", "Screen space can only mirror what is in the picture", {"BAKED ONLY", "SCREEN SPACE", "RAY TRACED", "RAY TRACED HIGH"}, 2},
    {PAGE_GRAPHICS, "mirrors", "Mirrors", "What the car's own mirrors show. High smooths the edges and adds the wet road and more lamps", {"SIMPLE", "RAY TRACED", "RAY TRACED HIGH"}, 1},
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

    {PAGE_CAMERA, "camera", "Camera", "Also on the C key while driving", {"CHASE NEAR", "CHASE", "CHASE FAR", "BONNET", "BUMPER", "HELICOPTER", "COCKPIT", "DASHBOARD"}, 0},
    {PAGE_CAMERA, "field_of_view", "Field of view", "Wider feels faster and shows more", {"60", "65", "70", "75", "80", "85", "90", "95", "100"}, 2},
    {PAGE_CAMERA, "camera_smooth", "Camera movement", "How gently the camera follows the car", {"TIGHT", "NORMAL", "SMOOTH", "VERY SMOOTH"}, 1},
    {PAGE_CAMERA, "camera_shake", "Camera shake", "Jolts on impact", {"OFF", "LOW", "NORMAL"}, 1},
    {PAGE_CAMERA, "motion_blur", "Motion blur", "Blur along the direction of movement", {"OFF", "LOW", "MEDIUM", "HIGH"}, 2},
    {PAGE_CAMERA, "speed_shake", "Speed: shake", "The road shakes the view, harder the faster you drive", {"OFF", "LOW", "NORMAL", "STRONG"}, 2},
    {PAGE_CAMERA, "speed_blur", "Speed: blur", "The surroundings streak towards the edges of the picture. Needs motion blur", {"OFF", "LOW", "NORMAL", "STRONG"}, 2},
    {PAGE_CAMERA, "speed_view", "Speed: view", "The view widens and the camera sinks towards the road", {"OFF", "LOW", "NORMAL", "STRONG"}, 2},
    {PAGE_CAMERA, "speed_wind", "Speed: wind", "Louder wind and road noise", {"OFF", "LOW", "NORMAL", "STRONG"}, 2},
    {PAGE_CAMERA, "film_grain", "Film grain", "Fine noise like photographic film", {"OFF", "LOW", "MEDIUM", "HIGH"}, 1},
    {PAGE_CAMERA, "sharpening", "Sharpening", "Extra crispness after scaling", {"OFF", "LOW", "MEDIUM", "HIGH"}, 2},
    {PAGE_CAMERA, "colour_style", "Colour style", "Cinematic follows the light: warm and teal at sunset, blue under the moon", {"NEUTRAL", "CINEMATIC", "VIVID"}, 1},
    {PAGE_CAMERA, "dashcam", "Dashcam", "The picture of a small camera behind the windscreen. Needs fewer details, so it also runs faster", ONOFF, 0},
    {PAGE_CAMERA, "replay", "Replay after a race", "The last minute, filmed from the roadside; also in the pause menu", ONOFF, 1},

    {PAGE_WORLD, "sky", "Weather", "Changing moves through all of them. Wet roads have less grip", {"CHANGING", "CLEAR", "OVERCAST", "DRIZZLE", "RAIN", "STORM", "FOG"}, 0},
    {PAGE_WORLD, "time", "Time of day", "Changing lets the sun rise and set while you drive", {"CHANGING", "SUNRISE", "MORNING", "MIDDAY", "GOLDEN HOUR", "SUNSET", "DUSK", "NIGHT"}, 0},
    {PAGE_WORLD, "day_length", "Length of a day", "How long one full day and night takes while the time is changing", {"12 MIN", "24 MIN", "48 MIN", "96 MIN"}, 1},
    {PAGE_WORLD, "physics", "Physics rate", "Simulation steps per second for every car", {"480 Hz", "960 Hz"}, 0},
    {PAGE_WORLD, "traffic", "Traffic", "Everyday cars on the roads. Applies the next time you start", {"OFF", "LIGHT", "NORMAL", "DENSE"}, 2},
    {PAGE_WORLD, "guidance", "Route guidance", "Line on the small map and turn directions to your destination", ONOFF, 1},
    {PAGE_WORLD, "road_arrows", "Guide on the road", "Shows the way ahead on the road itself", {"OFF", "ON A ROUTE", "ALWAYS"}, 1},
    {PAGE_WORLD, "road_guide", "Guide style", "Arrows: green go, yellow hold, red brake. White line: only the way, and it stays when F1 hides everything else", {"ARROWS", "WHITE LINE"}, 0},
    {PAGE_WORLD, "points", "Points and multiplier", "For overtaking and drifting in free roam. Off: nothing is shown or scored, achievements still count your cars and drifts", ONOFF, 1},

    {PAGE_CONTROLS, "bindings", "Buttons and keys", "Choose what every key, mouse button and controller button does", {"CHANGE"}, 0},
    {PAGE_CONTROLS, "wheel_setup", "Wheel and pedals", "Steering wheel, pedals, clutch and handbrake of any make, together or one by one", {"SET UP"}, 0},
    {PAGE_CONTROLS, "driving_mode", "Driving", "Simulation: only the tyres hold the car. Assisted: traction and stability control, and the steering helps", {"SIMULATION", "ASSISTED"}, 0},
    {PAGE_CONTROLS, "drift_setup", "Drift setup", "For simulation: all power to the rear wheels and a third more steering lock. Pull the handbrake, then hold the slide with the throttle", ONOFF, 0},
    {PAGE_CONTROLS, "gearbox", "Gearbox", "Manual: you change gear, down through neutral into reverse. With clutch: no gear goes in unless the clutch is pressed", {"AUTOMATIC", "MANUAL", "MANUAL + CLUTCH"}, 0},
    {PAGE_CONTROLS, "abs", "Anti-lock brakes", "Keeps the wheels turning, so the car still steers while you brake hard", ONOFF, 1},
    {PAGE_CONTROLS, "wheel_lock", "Wheel: full lock", "How much of a steering wheel's travel turns the front wheels all the way", {"35 %", "50 %", "75 %", "100 %"}, 2},
    {PAGE_CONTROLS, "wheel_force", "Wheel: force", "How strongly the front tyres pull at a steering wheel", {"OFF", "20 %", "40 %", "60 %", "80 %", "100 %"}, 3},
    {PAGE_CONTROLS, "wheel_force_side", "Wheel: force direction", "Turn it round if the wheel pulls away from the middle instead of towards it", {"NORMAL", "INVERTED"}, 0},
    {PAGE_CONTROLS, "steer_sensitivity", "Steering sensitivity", "How far the stick has to move for full lock", {"60 %", "80 %", "100 %", "120 %", "150 %"}, 2},
    {PAGE_CONTROLS, "steer_curve", "Steering response", "Gentle leaves more room for small corrections around the middle of the stick", {"DIRECT", "NORMAL", "GENTLE"}, 1},
    {PAGE_CONTROLS, "dead_left", "Left stick dead zone", "Raise it if the car pulls to one side while you do not touch the stick", DEAD, 4},
    {PAGE_CONTROLS, "dead_right", "Right stick dead zone", "Raise it if the view turns by itself", DEAD, 6},
    {PAGE_CONTROLS, "dead_trigger", "Trigger dead zone", "Raise it if the car brakes or accelerates by itself", DEAD, 2},
    {PAGE_CONTROLS, "vibration", "Vibration", "Slides, kerbs, gear changes and impacts in your hands", {"OFF", "LOW", "FULL"}, 2},
    {PAGE_CONTROLS, "look_speed", "Looking around", "How quickly the view follows the stick, and returns when you let go", {"SLOW", "NORMAL", "FAST"}, 1},
    {PAGE_CONTROLS, "look_invert", "Invert up and down", "For looking around", ONOFF, 0},
    {PAGE_CONTROLS, "mouse_sensitivity", "Mouse sensitivity", "Only matters when steering or looking is bound to the mouse or touchpad", {"50 %", "75 %", "100 %", "150 %", "200 %"}, 2},

    {PAGE_SOUND, "volume", "Master volume", "", VOL, 9}, {PAGE_SOUND, "volume_engine", "Engines", "", VOL, 10}, {PAGE_SOUND, "volume_effects", "Tyres, wind and impacts", "", VOL, 10}, {PAGE_SOUND, "volume_ambience", "Rain and surroundings", "", VOL, 10}, {PAGE_SOUND, "volume_music", "Music", "Grows with speed and with the race", VOL, 6}, {PAGE_SOUND, "sound_points", "Multiplier sound", "The rising note for each car you overtake, and the one at the end of a run", ONOFF, 1},
    {PAGES, "car", "Car", "", {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9"}, 0}, {PAGES, "paint", "Paint", "", {"0", "1", "2", "3", "4", "5", "6", "7", "8"}, 0}, {PAGES, "underglow", "Underglow", "", {"OFF", "WHITE", "ICE", "BLUE", "PURPLE", "PINK", "RED", "AMBER", "GREEN"}, 0}};
}
static const SettingId IN_PRESET[] = {S_TEX, S_ANISO, S_DETAIL, S_SHADOW, S_AO, S_REFL, S_ROUGH, S_VOLUME, S_GRID, S_WATER, S_CAUSTICS, S_PARTICLES, S_PLIGHT,
  S_MIRROR, S_GRASS}; // the last ones came later than 0.1.0, see load
static const int LEVELS[4][std::size(IN_PRESET)] = {{0, 2, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0}, {1, 3, 1, 2, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1}, {1, 3, 1, 2, 2, 2, 1, 2, 1, 1, 1, 1, 1, 1, 2}, {2, 4, 3, 3, 3, 3, 2, 3, 2, 2, 1, 2, 2, 2, 3}};
void Settings::preset(int l) { l = std::clamp(l, 0, 3); for (size_t i = 0; i < std::size(IN_PRESET); i++) all[IN_PRESET[i]].value = LEVELS[l][i]; all[S_PRESET].value = l; version++; }
int Settings::level() const { int best = 3, least = 1 << 30; for (int l = 3; l >= 0; l--) { int d = 0; for (size_t i = 0; i < std::size(IN_PRESET); i++) d += std::abs(all[IN_PRESET[i]].value - LEVELS[l][i]); if (d < least) least = d, best = l; } return best; }
void Settings::match() { for (int l = 0; l < 4; l++) { bool same = true; for (size_t i = 0; i < std::size(IN_PRESET); i++) same &= all[IN_PRESET[i]].value == LEVELS[l][i]; if (same) { all[S_PRESET].value = l; return; } } all[S_PRESET].value = 4; }
void Settings::set(SettingId i, int v) { auto& s = all[size_t(i)]; v = std::clamp(v, 0, int(s.options.size()) - 1); if (i == S_PRESET && v < 4) { preset(v); return; } if (s.value == v) return; s.value = v; version++; for (auto k : IN_PRESET) if (k == i) match(); }
void Settings::change(SettingId i, int step) { auto& s = all[size_t(i)]; int n = i == S_PRESET ? 4 : int(s.options.size()), v = s.value; bool scale = (s.page == PAGE_SOUND && i != S_VPOINTS) || i == S_FOV || i == S_STEER || i == S_MOUSE || i == S_LOCK || i == S_FORCE || (i >= S_DEADL && i <= S_DEADT); v = scale ? std::clamp(v + step, 0, n - 1) : v >= n ? (step > 0 ? 0 : n - 1) : (v + step % n + n) % n; set(i, v); }
Tuning Settings::tuning() const { static const float D[11] = {0, .02f, .04f, .06f, .08f, .10f, .12f, .15f, .20f, .25f, .30f}, SENS[5] = {.6f, .8f, 1, 1.2f, 1.5f}, CURVE[3] = {1, 1.4f, 2}, MOUSE[5] = {.5f, .75f, 1, 1.5f, 2}, LOCK[4] = {.35f, .5f, .75f, 1}; auto& s = *this; return {D[s[S_DEADL]], D[s[S_DEADR]], D[s[S_DEADT]], CURVE[s[S_CURVE]], SENS[s[S_STEER]], MOUSE[s[S_MOUSE]], LOCK[s[S_LOCK]]}; }
void Settings::choose(int car) { auto slot = [](int k) { return size_t(CARS[k].paint >= 0 ? k : 0); }; const int from = (*this)[S_CAR]; if (slot(from) != slot(car)) { worn[slot(from)] = (*this)[S_PAINT]; const int back = worn[slot(car)]; set(S_PAINT, back >= 0 ? back : CARS[car].paint >= 0 ? CARS[car].paint : (*this)[S_PAINT]); } set(S_CAR, car); } // a car that comes in a colour of its own keeps its paint to itself, the others share one
bool Settings::load(const std::string& path) { // what is bound stands there as action.slot and a number, 0 for nothing
  FILE* f = fopen(path.c_str(), "r"); if (!f) return false; char line[256], key[64]; int v, made = 1; bool mirrors = false, grass = false; while (fgets(line, sizeof line, f)) { { int r; Wheeling::Axis k; if (sscanf(line, "wheel_axis.%d %u %d %f %f %f", &r, &k.dev, &k.axis, &k.rest, &k.full, &k.left) == 6 && r >= 0 && r < ROLES && k.axis >= 0 && std::isfinite(k.rest + k.full + k.left) && fabsf(k.full - k.rest) > .05f && (r || fabsf(k.left - k.rest) > .05f)) { binds.wheel.of[r] = k; continue; } } if (int k; sscanf(line, "worn.%d %d", &k, &v) == 2) { if (k >= 0 && k < int(std::size(worn)) && v >= 0 && v < int(all[S_PAINT].options.size())) worn[k] = v; continue; } if (sscanf(line, "%63s %d", key, &v) != 2) continue; mirrors |= !strcmp(key, all[S_MIRROR].key); grass |= !strcmp(key, all[S_GRASS].key); if (!strcmp(key, "file")) made = v; if (!strcmp(key, "assist")) all[S_ASSIST].value = v == 2; /* from before the Sport mode went */ for (auto& s : all) if (!strcmp(s.key, key)) s.value = std::clamp(v, 0, int(s.options.size()) - 1); if (char* dot = strchr(key, '.')) { const int slot = dot[1] - '0'; *dot = 0; for (int a = 0; a < ACTIONS; a++) if (!strcmp(ACTION[a].key, key)) binds.put(a, slot, v); } } fclose(f); if (made < 2 && all[S_ARROWS].value == 2) all[S_ARROWS].value = 1; /* 0.1.0 wrote its default, ALWAYS, whether chosen or not */ if (const int l = all[S_PRESET].value; l < 4) { if (!mirrors) all[S_MIRROR].value = LEVELS[l][std::size(IN_PRESET) - 2]; if (!grass) all[S_GRASS].value = LEVELS[l][std::size(IN_PRESET) - 1]; } match(); version++; return true; } // a file from before there were mirrors or grass to choose keeps its preset
bool Settings::save(const std::string& path) const { FILE* f = fopen(path.c_str(), "w"); if (!f) return false; fprintf(f, "file 2\n"); for (auto& s : all) fprintf(f, "%s %d\n", s.key, s.value); for (size_t k = 0; k < std::size(worn); k++) if (worn[k] >= 0) fprintf(f, "worn.%d %d\n", int(k), worn[k]); for (int a = 0; a < ACTIONS; a++) for (int k = 0; k < 4; k++) fprintf(f, "%s.%d %d\n", ACTION[a].key, k, binds.code[a][k]); for (int r = 0; r < ROLES; r++) if (auto& k = binds.wheel.of[r]; k.axis >= 0) fprintf(f, "wheel_axis.%d %u %d %.5f %.5f %.5f\n", r, k.dev, k.axis, double(k.rest), double(k.full), double(k.left)); return fclose(f) == 0; }
