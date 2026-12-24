// Windows has two renderers behind class Renderer: renderer_d3d12.cpp with ray tracing, the same picture as on a Mac, and renderer_basic.cpp for graphics cards that cannot do that.
#pragma once
#include "renderer.h"
struct Renderer::Impl {
  Renderer& R; Scene& S; Impl(Renderer& r, Scene& s) : R(r), S(s) {} virtual ~Impl() = default;
  virtual void render(const FrameInput& in, bool window) = 0; virtual void present(bool wait) = 0; virtual void pacing(int, int, float) {} virtual float nits() { return 0; } virtual void pace() {} // pace: waits until it is time to read the controls for the next frame
  virtual void quality(const Quality& q, bool) { R.cfg.q = q; } virtual bool update() { return false; } virtual bool building() const { return false; } virtual void scale(float s, bool automatic) = 0; virtual void resize(int w, int h) = 0; virtual void finish() {} virtual bool bake(const std::string&) { return false; }
  virtual size_t memory() = 0; virtual bool pixels(std::vector<uint8_t>& rgba) = 0; // the last picture that did not go to the window
};
Renderer::Impl* startTraced(Renderer& r, Scene& s, const std::string& dir); // null: this PC cannot, nothing has been touched
Renderer::Impl* startBasic(Renderer& r, Scene& s, const std::string& dir);
