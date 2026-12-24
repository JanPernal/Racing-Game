// Direct3D 12 behind calls that look like Metal's encoders, so that renderer_d3d12.cpp can follow renderer.mm line by line.
// One queue; pictures remember their state and are moved to the one a pass needs; whatever is written once and read once by the GPU lives in the command list's own memory.
#pragma once
#include <d3d12.h>
#include <dxgi1_6.h>
#include <wrl/client.h>
#include <windows.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <memory>
#include <mutex>
#include <string>
#include <vector>
#include "streamline.h"
template <class T> using Ref = Microsoft::WRL::ComPtr<T>;
using Address = D3D12_GPU_VIRTUAL_ADDRESS;
struct Dx; inline Dx* dx = nullptr;

struct Picture { // a texture with everything that can be done with it
  Ref<ID3D12Resource> r; DXGI_FORMAT format; int w, h, d, layers, levels; D3D12_RESOURCE_STATES state; bool written = false; int srv = -1, uav = -1, rtv = -1, dsv = -1; // places in the heaps; uav: one for each level
  int bytes() const { switch (format) { case DXGI_FORMAT_R16G16B16A16_FLOAT: return 8; case DXGI_FORMAT_R8_UNORM: return 1; case DXGI_FORMAT_R8G8_UNORM: return 2; default: return 4; } } ~Picture();
};
using Tex = std::shared_ptr<Picture>;
struct Buffer { Ref<ID3D12Resource> r; Address at = 0; size_t size = 0; explicit operator bool() const { return bool(r); } };
struct Pipe { Ref<ID3D12PipelineState> p; Ref<ID3D12RootSignature> root; uint32_t writes = 0; }; // writes: the slots a compute shader writes to

struct Cmd { // a command list with the memory it reads from; both are used again once the GPU has finished with them
  struct Page { Buffer b; uint8_t* p; size_t used; }; struct Slice { uint8_t* p; Address at; ID3D12Resource* r; size_t offset; };
  Ref<ID3D12CommandAllocator> alloc; Ref<ID3D12GraphicsCommandList4> list; std::vector<Page> pages; uint64_t fence = 0; std::vector<D3D12_RESOURCE_BARRIER> barriers; std::vector<ID3D12Resource*> filled;
  Slice room(size_t n, size_t align = 256);
  Address data(const void* p, size_t n, size_t align = 256) { Slice s = room(n, align); memcpy(s.p, p, n); return s.at; }
  void move(Picture& t, D3D12_RESOURCE_STATES to) { if (t.state == to) return; D3D12_RESOURCE_BARRIER b{}; b.Transition = {t.r.Get(), D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES, t.state, to}; barriers.push_back(b); t.state = to; t.written = false; }
  void move(const Buffer& t, D3D12_RESOURCE_STATES from, D3D12_RESOURCE_STATES to) { D3D12_RESOURCE_BARRIER b{}; b.Transition = {t.r.Get(), D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES, from, to}; barriers.push_back(b); }
  void after(ID3D12Resource* r) { D3D12_RESOURCE_BARRIER b{}; b.Type = D3D12_RESOURCE_BARRIER_TYPE_UAV; b.UAV.pResource = r; barriers.push_back(b); } // what follows sees everything written before; null: in any resource
  void flush() { if (!barriers.empty()) list->ResourceBarrier(UINT(barriers.size()), barriers.data()); barriers.clear(); }
  void fill(const Buffer& to, size_t at, const void* p, size_t n) { if (!n) return; Slice s = room(n, 16); memcpy(s.p, p, n); copy(to, at, s, n); }
  void copy(const Buffer& to, size_t at, const Slice& s, size_t n) { list->CopyBufferRegion(to.r.Get(), at, s.r, s.offset, n); if (std::find(filled.begin(), filled.end(), to.r.Get()) == filled.end()) filled.push_back(to.r.Get()); }
  void settle() { for (auto* r : filled) { D3D12_RESOURCE_BARRIER b{}; b.Transition = {r, D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES, D3D12_RESOURCE_STATE_COPY_DEST, D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE | D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE}; barriers.push_back(b); } filled.clear(); flush(); } // buffers filled so far can be read from here on; between command lists every buffer goes back to the common state by itself
  // Copies tightly packed pixels into a box of one level of one layer.
  void fill(const Tex& t, const void* p, int level, int layer, int x, int y, int z, int w, int h, int d) {
    move(*t, D3D12_RESOURCE_STATE_COPY_DEST); flush(); const size_t row = size_t(w) * size_t(t->bytes()), pitch = (row + 255) & ~size_t(255); Slice s = room(pitch * size_t(h) * size_t(d), 512); for (size_t k = 0; k < size_t(h) * size_t(d); k++) memcpy(s.p + k * pitch, (const uint8_t*)p + k * row, row);
    D3D12_TEXTURE_COPY_LOCATION to{}, from{}; to.pResource = t->r.Get(); to.Type = D3D12_TEXTURE_COPY_TYPE_SUBRESOURCE_INDEX; to.SubresourceIndex = UINT(level + layer * t->levels); from.pResource = s.r; from.Type = D3D12_TEXTURE_COPY_TYPE_PLACED_FOOTPRINT; from.PlacedFootprint = {s.offset, {t->format, UINT(w), UINT(h), UINT(d), UINT(pitch)}}; list->CopyTextureRegion(&to, UINT(x), UINT(y), UINT(z), &from, nullptr); }
};

struct Dx {
  static constexpr int VIEWS = 4096, SEEN = 65536; // places for pictures; places the shaders look at, used in a circle
  Ref<IDXGIFactory6> factory; Ref<IDXGIAdapter1> adapter; Ref<ID3D12Device5> d; Ref<ID3D12Device> maker; Ref<ID3D12CommandQueue> q, shows; Ref<ID3D12Fence> fence; HANDLE event = nullptr; uint64_t sent = 0; std::string name; bool tearing = false; // shows: the queue as the swap chain has to get it, which is Streamline's if that is in use, and then points at maker
  Ref<ID3D12DescriptorHeap> views, seen, rtvs, dsvs; UINT stepV = 0, stepR = 0, stepD = 0; std::vector<int> freeV, freeR, freeD; uint32_t seenAt = 0; std::deque<std::unique_ptr<Cmd>> pool; std::deque<std::pair<uint64_t, Ref<IUnknown>>> graves;

  static void must(HRESULT r, const char* what) { if (SUCCEEDED(r)) return; HRESULT why = dx && dx->d ? dx->d->GetDeviceRemovedReason() : S_OK; fprintf(stderr, "Direct3D 12: %s failed, %08lx, device %08lx\n", what, (unsigned long)r, (unsigned long)why); exit(1); }
  // The fastest card that traces rays; false: there is none, nothing has been changed.
  bool start() {
    UINT flags = 0; if (getenv("NS_DEBUG")) { Ref<ID3D12Debug> g; if (SUCCEEDED(D3D12GetDebugInterface(IID_PPV_ARGS(&g)))) { g->EnableDebugLayer(); Ref<ID3D12Debug1> v; if (atoi(getenv("NS_DEBUG")) > 1 && SUCCEEDED(g.As(&v))) v->SetEnableGPUBasedValidation(TRUE); flags = DXGI_CREATE_FACTORY_DEBUG; } else fprintf(stderr, "the debug layer is not installed\n"); }
    if (FAILED(CreateDXGIFactory2(flags, IID_PPV_ARGS(&factory)))) return false; BOOL t = FALSE; tearing = SUCCEEDED(factory->CheckFeatureSupport(DXGI_FEATURE_PRESENT_ALLOW_TEARING, &t, sizeof t)) && t;
    for (UINT i = 0; SUCCEEDED(factory->EnumAdapterByGpuPreference(i, DXGI_GPU_PREFERENCE_HIGH_PERFORMANCE, IID_PPV_ARGS(adapter.ReleaseAndGetAddressOf()))); i++) {
      DXGI_ADAPTER_DESC1 a{}; adapter->GetDesc1(&a); char b[256]; WideCharToMultiByte(CP_UTF8, 0, a.Description, -1, b, sizeof b, nullptr, nullptr); if (a.Flags & DXGI_ADAPTER_FLAG_SOFTWARE) continue; Ref<ID3D12Device5> x; if (FAILED(D3D12CreateDevice(adapter.Get(), D3D_FEATURE_LEVEL_12_0, IID_PPV_ARGS(&x)))) continue;
      D3D12_FEATURE_DATA_D3D12_OPTIONS5 o{}; D3D12_FEATURE_DATA_SHADER_MODEL m{D3D_SHADER_MODEL_6_5}; D3D12_FEATURE_DATA_D3D12_OPTIONS p{}; x->CheckFeatureSupport(D3D12_FEATURE_D3D12_OPTIONS5, &o, sizeof o); if (FAILED(x->CheckFeatureSupport(D3D12_FEATURE_SHADER_MODEL, &m, sizeof m))) m.HighestShaderModel = D3D_SHADER_MODEL_5_1; x->CheckFeatureSupport(D3D12_FEATURE_D3D12_OPTIONS, &p, sizeof p); D3D12_FEATURE_DATA_FORMAT_SUPPORT two{DXGI_FORMAT_R8G8_UNORM, D3D12_FORMAT_SUPPORT1_NONE, D3D12_FORMAT_SUPPORT2_NONE}; x->CheckFeatureSupport(D3D12_FEATURE_FORMAT_SUPPORT, &two, sizeof two);
      fprintf(stderr, "%s: %zu MB, ray tracing tier %d.%d, shader model %x\n", b, size_t(a.DedicatedVideoMemory >> 20), int(o.RaytracingTier) / 10, int(o.RaytracingTier) % 10, unsigned(m.HighestShaderModel)); if (o.RaytracingTier < D3D12_RAYTRACING_TIER_1_1 || m.HighestShaderModel < D3D_SHADER_MODEL_6_5 || !p.TypedUAVLoadAdditionalFormats || !(two.Support2 & D3D12_FORMAT_SUPPORT2_UAV_TYPED_LOAD) || p.ResourceBindingTier < D3D12_RESOURCE_BINDING_TIER_3) continue; d = x; name = b; if (a.VendorId == 0x10de) sl.start(d.Get()); break; }
    if (!d) return false; D3D12_COMMAND_QUEUE_DESC c{}; c.Type = D3D12_COMMAND_LIST_TYPE_DIRECT; { maker = sl.proxy<ID3D12Device>(d.Get()); must(maker->CreateCommandQueue(&c, IID_PPV_ARGS(&shows)), "queue"); void* own = nullptr; if (sl.on && !sl.native(shows.Get(), &own) && own) q.Attach((ID3D12CommandQueue*)own); else q = shows; } must(d->CreateFence(0, D3D12_FENCE_FLAG_NONE, IID_PPV_ARGS(&fence)), "fence"); event = CreateEventA(nullptr, FALSE, FALSE, nullptr);
    auto heap = [&](Ref<ID3D12DescriptorHeap>& h, D3D12_DESCRIPTOR_HEAP_TYPE k, int n, bool s) { D3D12_DESCRIPTOR_HEAP_DESC x{k, UINT(n), s ? D3D12_DESCRIPTOR_HEAP_FLAG_SHADER_VISIBLE : D3D12_DESCRIPTOR_HEAP_FLAG_NONE, 0}; must(d->CreateDescriptorHeap(&x, IID_PPV_ARGS(&h)), "heap"); return d->GetDescriptorHandleIncrementSize(k); };
    stepV = heap(views, D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV, VIEWS, false); heap(seen, D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV, SEEN, true); stepR = heap(rtvs, D3D12_DESCRIPTOR_HEAP_TYPE_RTV, 256, false); stepD = heap(dsvs, D3D12_DESCRIPTOR_HEAP_TYPE_DSV, 16, false); for (int i = VIEWS; i-- > 1;) freeV.push_back(i); for (int i = 256; i--;) freeR.push_back(i); for (int i = 16; i--;) freeD.push_back(i);
    D3D12_SHADER_RESOURCE_VIEW_DESC n{}; n.Format = DXGI_FORMAT_R8G8B8A8_UNORM; n.ViewDimension = D3D12_SRV_DIMENSION_TEXTURE2D; n.Shader4ComponentMapping = D3D12_DEFAULT_SHADER_4_COMPONENT_MAPPING; n.Texture2D.MipLevels = 1; d->CreateShaderResourceView(nullptr, &n, view(0)); return true; } // place 0: an empty picture

  static D3D12_CPU_DESCRIPTOR_HANDLE at(ID3D12DescriptorHeap* h, UINT step, int i) { D3D12_CPU_DESCRIPTOR_HANDLE x = h->GetCPUDescriptorHandleForHeapStart(); x.ptr += size_t(step) * size_t(i); return x; }
  D3D12_CPU_DESCRIPTOR_HANDLE view(int i) { return at(views.Get(), stepV, i); } D3D12_CPU_DESCRIPTOR_HANDLE rtv(int i) { return at(rtvs.Get(), stepR, i); } D3D12_CPU_DESCRIPTOR_HANDLE dsv(int i) { return at(dsvs.Get(), stepD, i); }
  int take(std::vector<int>& f, int n = 1) { if (n == 1) { if (f.empty()) { fprintf(stderr, "out of descriptors\n"); exit(1); } int i = f.back(); f.pop_back(); return i; } std::sort(f.begin(), f.end(), std::greater<int>()); for (size_t k = f.size(); k >= size_t(n); k--) if (f[k - size_t(n)] == f[k - 1] + n - 1) { const int i = f[k - 1]; f.erase(f.begin() + long(k) - n, f.begin() + long(k)); return i; } fprintf(stderr, "out of descriptors\n"); exit(1); } // n places in a row

  // ---------------------------------------------------------------- memory
  Buffer buffer(size_t n, D3D12_HEAP_TYPE type = D3D12_HEAP_TYPE_DEFAULT, bool writes = false, D3D12_RESOURCE_STATES s = D3D12_RESOURCE_STATE_COMMON) {
    D3D12_HEAP_PROPERTIES h{}; h.Type = type; D3D12_RESOURCE_DESC r{}; r.Dimension = D3D12_RESOURCE_DIMENSION_BUFFER; r.Width = std::max<size_t>(n, 256); r.Height = r.DepthOrArraySize = r.MipLevels = 1; r.SampleDesc.Count = 1; r.Layout = D3D12_TEXTURE_LAYOUT_ROW_MAJOR; if (writes) r.Flags = D3D12_RESOURCE_FLAG_ALLOW_UNORDERED_ACCESS; if (type == D3D12_HEAP_TYPE_UPLOAD) s = D3D12_RESOURCE_STATE_GENERIC_READ; if (type == D3D12_HEAP_TYPE_READBACK) s = D3D12_RESOURCE_STATE_COPY_DEST;
    Buffer b; must(d->CreateCommittedResource(&h, D3D12_HEAP_FLAG_NONE, &r, s, nullptr, IID_PPV_ARGS(&b.r)), "buffer"); b.at = b.r->GetGPUVirtualAddress(); b.size = size_t(r.Width); return b; }
  enum { READ = 0, WRITE = 1, DRAW = 2 };
  Tex texture(DXGI_FORMAT f, int w, int h, int use, int layers = 0, int depth = 0, bool mip = false) {
    auto t = std::make_shared<Picture>(); t->format = f; t->w = w; t->h = h; t->d = std::max(depth, 1); t->layers = std::max(layers, 1); t->levels = mip ? 1 + int(log2f(float(std::max(w, h)))) : 1; const bool z = f == DXGI_FORMAT_D32_FLOAT;
    D3D12_HEAP_PROPERTIES p{}; p.Type = D3D12_HEAP_TYPE_DEFAULT; D3D12_RESOURCE_DESC r{}; r.Dimension = depth ? D3D12_RESOURCE_DIMENSION_TEXTURE3D : D3D12_RESOURCE_DIMENSION_TEXTURE2D; r.Width = UINT64(w); r.Height = UINT(h); r.DepthOrArraySize = UINT16(depth ? depth : t->layers); r.MipLevels = UINT16(t->levels); r.Format = z ? DXGI_FORMAT_R32_TYPELESS : f; r.SampleDesc.Count = 1;
    if (use & WRITE) r.Flags |= D3D12_RESOURCE_FLAG_ALLOW_UNORDERED_ACCESS; if (use & DRAW) r.Flags |= z ? D3D12_RESOURCE_FLAG_ALLOW_DEPTH_STENCIL : D3D12_RESOURCE_FLAG_ALLOW_RENDER_TARGET; D3D12_CLEAR_VALUE c{}; c.Format = f; t->state = z ? D3D12_RESOURCE_STATE_DEPTH_WRITE : use & DRAW ? D3D12_RESOURCE_STATE_RENDER_TARGET : use & WRITE ? D3D12_RESOURCE_STATE_UNORDERED_ACCESS : D3D12_RESOURCE_STATE_COPY_DEST;
    must(d->CreateCommittedResource(&p, D3D12_HEAP_FLAG_NONE, &r, t->state, use & DRAW ? &c : nullptr, IID_PPV_ARGS(&t->r)), "texture"); show(*t, use, layers, depth); return t; }
  void show(Picture& t, int use, int layers = 0, int depth = 0) {
    const bool z = t.format == DXGI_FORMAT_D32_FLOAT; D3D12_SHADER_RESOURCE_VIEW_DESC s{}; s.Format = z ? DXGI_FORMAT_R32_FLOAT : t.format; s.Shader4ComponentMapping = D3D12_DEFAULT_SHADER_4_COMPONENT_MAPPING; if (depth) { s.ViewDimension = D3D12_SRV_DIMENSION_TEXTURE3D; s.Texture3D.MipLevels = UINT(t.levels); } else if (layers) { s.ViewDimension = D3D12_SRV_DIMENSION_TEXTURE2DARRAY; s.Texture2DArray.MipLevels = UINT(t.levels); s.Texture2DArray.ArraySize = UINT(layers); } else { s.ViewDimension = D3D12_SRV_DIMENSION_TEXTURE2D; s.Texture2D.MipLevels = UINT(t.levels); } t.srv = take(freeV); d->CreateShaderResourceView(t.r.Get(), &s, view(t.srv));
    // Shaders name a plain picture and an array differently; smaller levels are only ever filled by the shader "mips", which sees every picture as an array.
    if (use & WRITE) { t.uav = take(freeV, t.levels + 1); for (int l = 0; l <= t.levels; l++) { D3D12_UNORDERED_ACCESS_VIEW_DESC u{}; u.Format = t.format; if (depth) { u.ViewDimension = D3D12_UAV_DIMENSION_TEXTURE3D; u.Texture3D.WSize = UINT(depth); } else if (layers || l) { u.ViewDimension = D3D12_UAV_DIMENSION_TEXTURE2DARRAY; u.Texture2DArray.MipSlice = UINT(std::max(l - 1, 0)); u.Texture2DArray.ArraySize = UINT(t.layers); } else u.ViewDimension = D3D12_UAV_DIMENSION_TEXTURE2D; d->CreateUnorderedAccessView(t.r.Get(), nullptr, &u, view(t.uav + l)); } }
    if (use & DRAW) { if (z) { D3D12_DEPTH_STENCIL_VIEW_DESC v{}; v.Format = t.format; v.ViewDimension = D3D12_DSV_DIMENSION_TEXTURE2D; t.dsv = take(freeD, 2); d->CreateDepthStencilView(t.r.Get(), &v, dsv(t.dsv)); v.Flags = D3D12_DSV_FLAG_READ_ONLY_DEPTH; d->CreateDepthStencilView(t.r.Get(), &v, dsv(t.dsv + 1)); } else { t.rtv = take(freeR); d->CreateRenderTargetView(t.r.Get(), nullptr, rtv(t.rtv)); } } }

  // ---------------------------------------------------------------- command lists
  bool done(uint64_t v) { return fence->GetCompletedValue() >= v; }
  void wait(uint64_t v) { if (done(v)) return; must(fence->SetEventOnCompletion(v, event), "waiting"); while (WaitForSingleObject(event, 5000) == WAIT_TIMEOUT) must(d->GetDeviceRemovedReason(), "the graphics card"); must(d->GetDeviceRemovedReason(), "the graphics card"); }
  void idle() { must(q->Signal(fence.Get(), ++sent), "signal"); wait(sent); } // what showing a picture put on the queue counts too
  std::unique_ptr<Cmd> open() {
    while (!graves.empty() && done(graves.front().first)) graves.pop_front(); std::unique_ptr<Cmd> c; for (size_t i = 0; i < pool.size() && !c; i++) if (done(pool[i]->fence)) { c = std::move(pool[i]); pool.erase(pool.begin() + long(i)); }
    if (!c) { c = std::make_unique<Cmd>(); must(d->CreateCommandAllocator(D3D12_COMMAND_LIST_TYPE_DIRECT, IID_PPV_ARGS(&c->alloc)), "allocator"); must(d->CreateCommandList(0, D3D12_COMMAND_LIST_TYPE_DIRECT, c->alloc.Get(), nullptr, IID_PPV_ARGS(&c->list)), "command list"); }
    else { c->filled.clear(); size_t n = 0; for (auto& p : c->pages) if (p.b.size <= (8u << 20) && n < 8) { p.used = 0; c->pages[n++] = p; } c->pages.resize(n); must(c->alloc->Reset(), "allocator"); must(c->list->Reset(c->alloc.Get(), nullptr), "command list"); }
    ID3D12DescriptorHeap* h = seen.Get(); c->list->SetDescriptorHeaps(1, &h); return c; }
  uint64_t send(std::unique_ptr<Cmd> c, bool finish = false) { c->flush(); must(c->list->Close(), "recording"); ID3D12CommandList* l = c->list.Get(); q->ExecuteCommandLists(1, &l); must(q->Signal(fence.Get(), ++sent), "signal"); c->fence = sent; const uint64_t v = sent; pool.push_back(std::move(c)); if (finish) wait(v); return v; }
  void later(Ref<IUnknown> r) { if (r) graves.push_back({sent + 1, std::move(r)}); } // let go of it once the GPU has finished what is being recorded now
  size_t memory() { Ref<IDXGIAdapter3> a; DXGI_QUERY_VIDEO_MEMORY_INFO i{}; if (FAILED(adapter.As(&a)) || FAILED(a->QueryVideoMemoryInfo(0, DXGI_MEMORY_SEGMENT_GROUP_LOCAL, &i))) return 0; return size_t(i.CurrentUsage); }
};
inline Picture::~Picture() { if (!dx) return; dx->later(r); if (srv >= 0) dx->freeV.push_back(srv); if (uav >= 0) for (int l = 0; l <= levels; l++) dx->freeV.push_back(uav + l); if (rtv >= 0) dx->freeR.push_back(rtv); if (dsv >= 0) { dx->freeD.push_back(dsv); dx->freeD.push_back(dsv + 1); } }
inline Cmd::Slice Cmd::room(size_t n, size_t align) {
  for (auto& p : pages) { const size_t a = (p.used + align - 1) & ~(align - 1); if (a + n <= p.b.size) { p.used = a + n; return {p.p + a, p.b.at + a, p.b.r.Get(), a}; } }
  Page p{}; p.b = dx->buffer(std::max<size_t>(n, 8u << 20), D3D12_HEAP_TYPE_UPLOAD); D3D12_RANGE none{0, 0}; Dx::must(p.b.r->Map(0, &none, (void**)&p.p), "memory for the GPU"); p.used = n; pages.push_back(p); return {p.p, p.b.at, p.b.r.Get(), 0}; }

// Sets what a pass reads and writes, then runs it. Slots are those of the Metal shaders, see docs/windows.md.
struct Encoder {
  static constexpr int N = 32; Cmd& c; bool draws; Tex in[N], out[N]; int level[N] = {}; bool changed = true, overlap = false; uint32_t writes = 0; // overlap: the dispatches of this pass write different pixels
  Encoder(Cmd& c, bool draws) : c(c), draws(draws) {}
  void pipe(const Pipe& p) { if (draws) { c.list->SetGraphicsRootSignature(p.root.Get()); } else c.list->SetComputeRootSignature(p.root.Get()); c.list->SetPipelineState(p.p.Get()); writes = p.writes; changed = true; }
  void look(const Pipe& p) { c.list->SetPipelineState(p.p.Get()); } // another one of the same family: what is bound stays
  void constants(int slot, Address a) { const UINT i = slot == 0 ? 0 : slot == 1 ? 1 : 2; if (draws) c.list->SetGraphicsRootConstantBufferView(i, a); else c.list->SetComputeRootConstantBufferView(i, a); }
  void bytes(int slot, const void* p, size_t n) { constants(slot, c.data(p, n)); }
  void buffer(int slot, Address a) { if (draws) c.list->SetGraphicsRootShaderResourceView(UINT(4 + slot), a); else c.list->SetComputeRootShaderResourceView(UINT(4 + slot), a); }
  void state(Address a) { if (draws) c.list->SetGraphicsRootUnorderedAccessView(14, a); else c.list->SetComputeRootUnorderedAccessView(14, a); }
  void texture(int slot, const Tex& t) { in[slot] = t; changed = true; } void target(int slot, const Tex& t) { out[slot] = t; changed = true; }
  void textures(int first, const std::vector<Tex>& t) { for (size_t i = 0; i < t.size(); i++) if (writes >> (first + int(i)) & 1) target(first + int(i), t[i]); else texture(first + int(i), t[i]); } // after pipe()
  void bind() {
    if (changed) { changed = false; if (dx->seenAt + 2 * N > uint32_t(Dx::SEEN)) dx->seenAt = 0; const D3D12_CPU_DESCRIPTOR_HANDLE to = Dx::at(dx->seen.Get(), dx->stepV, int(dx->seenAt)); D3D12_CPU_DESCRIPTOR_HANDLE from[2 * N]; UINT one[2 * N]; const UINT all = 2 * N; for (int i = 0; i < N; i++) { from[i] = dx->view(in[i] ? in[i]->srv : 0); from[N + i] = dx->view(out[i] ? out[i]->uav + level[i] : 0); one[i] = one[N + i] = 1; }
      dx->d->CopyDescriptors(1, &to, &all, all, from, one, D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV); D3D12_GPU_DESCRIPTOR_HANDLE g = dx->seen->GetGPUDescriptorHandleForHeapStart(); g.ptr += UINT64(dx->seenAt) * dx->stepV; D3D12_GPU_DESCRIPTOR_HANDLE u = g; u.ptr += UINT64(N) * dx->stepV; dx->seenAt += 2 * N; if (draws) { c.list->SetGraphicsRootDescriptorTable(15, g); c.list->SetGraphicsRootDescriptorTable(16, u); } else { c.list->SetComputeRootDescriptorTable(15, g); c.list->SetComputeRootDescriptorTable(16, u); }
      const auto READS = D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE | D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE; for (auto& t : in) if (t && !(t->state & D3D12_RESOURCE_STATE_DEPTH_READ)) c.move(*t, READS); }
    for (auto& t : out) if (t) { if (t->state == D3D12_RESOURCE_STATE_UNORDERED_ACCESS && t->written && !overlap) c.after(t->r.Get()); c.move(*t, D3D12_RESOURCE_STATE_UNORDERED_ACCESS); t->written = true; } c.flush(); }
  void dispatch(int w, int h, int z = 1, bool single = false) { bind(); const uint32_t g[4] = {uint32_t(w), uint32_t(h), uint32_t(z), 0}; c.list->SetComputeRoot32BitConstants(3, 4, g, 0); if (single) c.list->Dispatch(1, 1, 1); else c.list->Dispatch(UINT(w + 7) / 8, UINT(h + 7) / 8, UINT(z)); }
  void targets(const std::vector<Tex>& t, const Tex& depth, bool reads, int w, int h) { D3D12_CPU_DESCRIPTOR_HANDLE r[8], z{}; for (size_t i = 0; i < t.size(); i++) { c.move(*t[i], D3D12_RESOURCE_STATE_RENDER_TARGET); r[i] = dx->rtv(t[i]->rtv); } if (depth) { c.move(*depth, reads ? D3D12_RESOURCE_STATE_DEPTH_READ | D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE | D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE : D3D12_RESOURCE_STATE_DEPTH_WRITE); z = dx->dsv(depth->dsv + reads); } c.flush(); c.list->OMSetRenderTargets(UINT(t.size()), r, FALSE, depth ? &z : nullptr); const D3D12_VIEWPORT v{0, 0, float(w), float(h), 0, 1}; const D3D12_RECT s{0, 0, w, h}; c.list->RSSetViewports(1, &v); c.list->RSSetScissorRects(1, &s); }
  void indices(const Buffer& b) { const D3D12_INDEX_BUFFER_VIEW v{b.at, UINT(b.size), DXGI_FORMAT_R32_UINT}; c.list->IASetIndexBuffer(&v); c.list->IASetPrimitiveTopology(D3D_PRIMITIVE_TOPOLOGY_TRIANGLELIST); }
  void indexed(uint32_t first, uint32_t n, uint32_t copies = 1, uint32_t copy = 0) { if (changed) bind(); const uint32_t g[4] = {copy, 0, 0, 0}; c.list->SetGraphicsRoot32BitConstants(3, 4, g, 0); c.list->DrawIndexedInstanced(n, copies, first, 0, 0); }
  void plain(D3D12_PRIMITIVE_TOPOLOGY how, uint32_t n, uint32_t copies = 1) { if (changed) bind(); const uint32_t g[4] = {}; c.list->SetGraphicsRoot32BitConstants(3, 4, g, 0); c.list->IASetPrimitiveTopology(how); c.list->DrawInstanced(n, copies, 0, 0); }
};
