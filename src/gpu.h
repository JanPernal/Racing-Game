// The few things the basic renderer (renderer_basic.cpp) asks of a graphics interface. gpu_d3d11.cpp answers them on Windows.
#pragma once
#include <cstddef>
#include <cstdint>
#include <vector>
struct Gpu {
  enum Kind { VERTEX, INDEX, LIST, BLOCK };                              // LIST: read by index in shaders (stride bytes apart), BLOCK: constants
  enum Format { RGBA8, R8, HDR, DEPTH };
  enum Blend { SOLID, ALPHA, PREMUL };                                   // blending never touches the alpha channel of the target
  enum Test { WRITE, READ, NONE };                                       // depth: nearer is larger, 0 is infinitely far away
  struct Look { const char *vs, *ps; bool mesh = true; Blend blend = SOLID; Test test = WRITE; int samples = 1; bool colour = true, screen = false; float bias = 0, slope = 0; }; // ps null: depth only; screen: draws to the window
  virtual ~Gpu() = default;
  virtual int buffer(Kind k, const void* data, size_t bytes, int stride, bool changes = false) = 0; // data may be null if it changes
  virtual void write(int buffer, const void* data, size_t bytes) = 0;    // replaces what it holds
  virtual int picture(int w, int h, int layers, int levels, Format f, const uint8_t* data) = 0;     // every level of every layer, without gaps
  virtual int target(int w, int h, Format f, int samples, int layers, bool mips) = 0;
  virtual void drop(int picture) = 0;
  virtual int look(const Look& l) = 0;
  virtual void begin(int colour, int depth, int layer, bool clear) = 0;  // colour -1: none, -2: the window; depth -1: none
  virtual void use(int look) = 0;
  virtual void show(int slot, int picture) = 0;                          // pixel shader t<slot>; -1: nothing
  virtual void list(int slot, int buffer) = 0;                           // both shaders t<slot>
  virtual void block(int buffer) = 0;                                    // both shaders b0
  virtual void mesh(int vertices, int indices, int instances) = 0;
  virtual void draw(uint32_t indices, uint32_t copies, uint32_t firstIndex, uint32_t firstCopy) = 0;
  virtual void plain(uint32_t vertices, uint32_t copies = 1) = 0;        // no vertex buffer: triangles from the vertex number alone
  virtual void flatten(int from, int to) = 0;                            // averages the samples of a target into another one and fills its smaller levels
  virtual bool average(int picture, float out[4]) = 0;                   // the last, single pixel level, from a frame or two ago; false: not ready
  virtual bool read(int picture, std::vector<uint8_t>& rgba) = 0;        // waits for it
  virtual void present(bool wait) = 0;
  virtual void resize(int w, int h) = 0;                                 // the window's own pictures
  virtual size_t memory() const = 0; virtual float milliseconds() const = 0;
};
extern Gpu* gpu;
