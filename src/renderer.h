#pragma once
#include "scene.h"
#include <array>
#include <memory>
#include <string>
struct Glyph { float u0, v0, u1, v1, w, h, ox, oy, adv; };  // sizes in em
struct Font { Glyph g[2][128]; };                          // face 0: condensed heavy italic, 1: medium
struct ParticleGPU { pfloat3 p; float size; pfloat3 v; float life; f4 col; float kind, maxLife, pad0, pad1; };
struct DrawInst { Instance i; const Model* m; bool low; float radius = 2.8f; int look = 0; }; // look: 1 foliage with cut-out leaves, 2 car with see-through windows, 3 a mark that rays do not meet (these come last), 4 a car that is only half there
struct Daylight { f4 sun{0, -1, 0, 0}, key{0, 1, 0, .01f}, keyCol{0, 0, 0, 1}, cloudCol{0, 0, 0, 1}, lo{.965f, .99f, 1.045f, 0}, hi{1.02f, 1, .985f, 1.10f}, mid{1, 0, .45f, 0}; }; // see Frame; the values here are a plain night
struct FrameInput {
  Daylight day;
  f3 camPos, camFwd, camUp; float fovY = 0.9f, time = 0, dt = 1 / 60.f; std::vector<DrawInst> insts; std::vector<Light> dyn; std::vector<ParticleGPU> parts; std::vector<UIVert> ui; f2 uiSize{1440, 900};
  f3 carPos{0,0,0}, carVel{0,0,0}; float focusDist = 8, dof = 0, motionBlur = 0.5f, rain = 1, fade = 1, lensRain = 0; bool cut = false, late = false; uint debugView = 0;
  f4 weather{1, 1, 0, .76f}; float grain = .014f, bloom = 1, sharpen = .45f, headroom = 1, rush = 0; std::vector<std::array<f4, 2>> scratches, dents; float exposure = 1; f3 carFwd{0, 0, -1}, carUp{0, 1, 0}; f4 cabin{0, 0, 0, 0}, loose{0, 0, 0, 0}; double sampled = 0; bool menu = false; // weather: see Frame; sampled: when the controls for this frame were read
};
struct RenderStats { float gpuMs = 0, gpuLast = 0, cpuMs = 0, latencyMs = 0, shown = 1; int draws = 0, clusters = 0, tris = 0, hiddenBy = 0, propTris[3] = {}; int w = 0, h = 0; std::vector<std::pair<std::string, float>> passes; }; // shown: pictures on the display for each frame drawn
// Settings that are built into the shaders or the size of a texture. Changing one rebuilds them in the background.
struct Quality { int aniso = 8, shadow = 2, ao = 2, refl = 2, mirror = 1, rough = 1, fog = 2, grid = 1, water = 1, caustics = 1, plight = 1, tex = 1024; bool hdr = false; bool rays() const { return shadow > 1 || ao > 1 || refl > 1 || mirror > 0; } bool operator==(const Quality&) const = default; };
struct RenderConfig { Quality q; float detail = 1, grass = 70, drops = 1; bool occlusion = true; int outW = 2160, outH = 1398; float maxScale = 0.56f, minScale = 0.36f; bool dynamicRes = true;
#ifdef _WIN32
  int dlss = 0, frames = 0; // DLSS: 0 off, 1 at full resolution, 2 quality to 5 ultra performance; frames generated for each one drawn
  float cas = 0, white = 200; // contrast adaptive sharpening 0 to 1; nits of ordinary white on an HDR display
  void* window = nullptr; bool basic = false; // basic: without ray tracing even if the graphics card could
#endif
};
class Renderer {
 public:
  bool atFloor() const { return cfg.dynamicRes && scale <= cfg.minScale + .001f; }
  Font font; RenderStats stats; RenderConfig cfg; float scale = 0.56f; bool profile = false; const char* skip = nullptr; // skip: a pass to leave out, to measure what it costs
  Renderer(Scene& s, RenderConfig c, const std::string& shaderDir); ~Renderer();
  void render(const FrameInput& in, void* drawable); // the window's next image (CAMetalDrawable on a Mac), or null to render to an offscreen image
  void setQuality(const Quality& q, bool wait = false); bool update(); // update: swaps in finished shaders, true if something changed
  unsigned long outFormat() const; bool building() const;
  void setScale(float scale, bool automatic); void resize(int w, int h); void finish(); // finish: wait for the last submitted frame
  bool exportArt(const std::string& path); // pictures drawn or prepared on a Mac (surfaces, signs, lettering, map) as one file for the Windows version
  bool bake(const std::string& path); // works out the baked light with many rays and writes it to a file, see bake.h
  size_t memory(); bool savePNG(const std::string& path);
  void* device(); // MTLDevice on a Mac
#ifdef _WIN32
  void pace(); void present(bool wait); // pace: waits until it is time to read the controls for the next frame
  void pacing(int latency, int reflex, float limit); float nits(); // latency: frames that may wait for the display; reflex: 0 off, 1 on, 2 boost; limit: frames a second, 0 none. nits: what the display can do, 0 if it is not in HDR
  bool traces = false, reflex = false, dlss = false, schedule = false; int frames = 0; // schedule: only a setting of Windows is missing for frame generation; frames: how many can be generated
   std::string card; struct Impl; // two of them, see renderer_win.h
#endif
 private:
#ifndef _WIN32
  struct Impl;
#endif
  std::unique_ptr<Impl> p;
};
#ifdef __OBJC__
#import <Metal/Metal.h>
id<MTLTexture> buildSignAtlas(id<MTLDevice> d, id<MTLCommandQueue> q);
id<MTLTexture> buildFontAtlas(id<MTLDevice> d, Font& f);
#endif
