// The Windows program: window, keyboard, mouse, Xbox controller, sound output, settings file and the frame loop. main.mm and audio.mm are the same for a Mac.
#include "audio.h"
#include "game.h"
#include "gpu_d3d11.h"
#include <atomic>
#include <cstring>
#include <ctime>
#include <exception>
#include <set>
#include <thread>
#include <audioclient.h>
#include <mmdeviceapi.h>
#include <mmsystem.h>
#include <shlobj.h>
#include <windowsx.h>
#include <xinput.h>
extern "C" { __declspec(dllexport) DWORD NvOptimusEnablement = 1; __declspec(dllexport) int AmdPowerXpressRequestHighPerformance = 1; } // laptops: use the fast graphics chip
namespace {
double now() { static LARGE_INTEGER f = [] { LARGE_INTEGER q; QueryPerformanceFrequency(&q); return q; }(); LARGE_INTEGER t; QueryPerformanceCounter(&t); return double(t.QuadPart) / double(f.QuadPart); }
std::string home, logFile; bool finished = false; HWND win = nullptr;

// ---------------------------------------------------------------- when something goes wrong
void explain(const char* title) { // shows the end of the log, which is where the reason stands
  fflush(stderr); std::string t; if (FILE* f = fopen(logFile.c_str(), "rb")) { char b[1024]; size_t n; while ((n = fread(b, 1, sizeof b, f))) t.append(b, n); fclose(f); } if (t.size() > 1500) t = "..." + t.substr(t.size() - 1500); MessageBoxA(nullptr, (t + "\n\nThe whole log is in\n" + logFile).c_str(), title, MB_OK | MB_ICONERROR | MB_SETFOREGROUND); }
void leaving() { if (finished) return; explain("Neon Shuto had to stop"); TerminateProcess(GetCurrentProcess(), 1); }
LONG WINAPI crashed(EXCEPTION_POINTERS* e) { fprintf(stderr, "crash %08lx at %p, program at %p\n", (unsigned long)e->ExceptionRecord->ExceptionCode, e->ExceptionRecord->ExceptionAddress, (void*)GetModuleHandleA(nullptr)); explain("Neon Shuto crashed"); TerminateProcess(GetCurrentProcess(), 2); return EXCEPTION_EXECUTE_HANDLER; }

// ---------------------------------------------------------------- sound
std::atomic<bool> playing{false}; std::thread speaker; Synth* synth = nullptr;
bool moved(IMMDeviceEnumerator* e, IMMDevice* d) { // the user chose another output
  IMMDevice* n = nullptr; LPWSTR a = nullptr, b = nullptr; if (FAILED(e->GetDefaultAudioEndpoint(eRender, eConsole, &n))) return false; const bool o = SUCCEEDED(n->GetId(&a)) && SUCCEEDED(d->GetId(&b)) && wcscmp(a, b); CoTaskMemFree(a); CoTaskMemFree(b); n->Release(); return o; }
bool play() { // until the device disappears; false: nothing to play on
  IMMDeviceEnumerator* e = nullptr; IMMDevice* d = nullptr; IAudioClient* a = nullptr; IAudioRenderClient* r = nullptr; HANDLE ready = CreateEventA(nullptr, FALSE, FALSE, nullptr); bool ok = false; UINT32 size = 0; std::vector<float> l, q;
  WAVEFORMATEX f{}; f.wFormatTag = WAVE_FORMAT_IEEE_FLOAT; f.nChannels = 2; f.nSamplesPerSec = 48000; f.wBitsPerSample = 32; f.nBlockAlign = 8; f.nAvgBytesPerSec = 384000; const DWORD CONVERT = 0x80000000 | 0x08000000; // let Windows convert to whatever the device wants
  if (SUCCEEDED(CoCreateInstance(__uuidof(MMDeviceEnumerator), nullptr, CLSCTX_ALL, __uuidof(IMMDeviceEnumerator), (void**)&e)) && SUCCEEDED(e->GetDefaultAudioEndpoint(eRender, eConsole, &d)) && SUCCEEDED(d->Activate(__uuidof(IAudioClient), CLSCTX_ALL, nullptr, (void**)&a)) && SUCCEEDED(a->Initialize(AUDCLNT_SHAREMODE_SHARED, AUDCLNT_STREAMFLAGS_EVENTCALLBACK | CONVERT, 300000, 0, &f, nullptr)) && SUCCEEDED(a->SetEventHandle(ready)) && SUCCEEDED(a->GetBufferSize(&size)) && SUCCEEDED(a->GetService(__uuidof(IAudioRenderClient), (void**)&r)) && SUCCEEDED(a->Start())) {
    ok = true; l.resize(size); q.resize(size); double look = now() + 1; while (playing) { WaitForSingleObject(ready, 200); if (now() > look) { look = now() + 1; if (moved(e, d)) break; } UINT32 used = 0; if (FAILED(a->GetCurrentPadding(&used))) break; const UINT32 n = size - used; if (!n) continue; BYTE* o = nullptr; if (FAILED(r->GetBuffer(n, &o))) break; synth->render(l.data(), q.data(), int(n)); auto* s = (float*)o; for (UINT32 i = 0; i < n; i++) { s[i * 2] = l[i]; s[i * 2 + 1] = q[i]; } if (FAILED(r->ReleaseBuffer(n, 0))) break; } a->Stop(); }
  if (r) r->Release(); if (a) a->Release(); if (d) d->Release(); if (e) e->Release(); CloseHandle(ready); return ok; }

// ---------------------------------------------------------------- input
std::set<int> keys; Input edge; f2 pointer{-1, -1}, pressed{0, 0}; bool resized = false, toggle = false, better = false, lost = false, closing = false, loaded = false, hideCursor = false; float dpi = 1, unit = 1; // unit: pixels per unit of the interface
Input readInput(bool menu) { // see main.mm
  Input in = edge; edge = Input{}; in.mouse = pointer; in.at = now(); auto k = [](int a, int b) { return keys.count(a) || keys.count(b); }; in.steer = (k('D', VK_RIGHT) ? 1.f : 0.f) - (k('A', VK_LEFT) ? 1.f : 0.f); in.throttle = k('W', VK_UP); in.brake = k('S', VK_DOWN); in.handbrake = k(VK_SPACE, VK_SPACE); in.lookBack = k('V', 'V');
  static DWORD pad = 0; static double retry = 0; static WORD was = 0; XINPUT_STATE s{}; if (retry > now()) return in; if (XInputGetState(pad, &s) != ERROR_SUCCESS) { was = 0; pad = (pad + 1) % 4; if (!pad) retry = now() + 2; return in; } // asking for a missing controller is slow, so only now and then
  auto& g = s.Gamepad; auto stick = [](SHORT v) { return std::max(-1.f, float(v) / 32767); }; float x = stick(g.sThumbLX); x = fabsf(x) < .15f ? 0 : copysignf(powf((fabsf(x) - .15f) / .85f, 1.4f), x); if (fabsf(x) > fabsf(in.steer)) in.steer = x; auto trigger = [](BYTE v) { return v < 12 ? 0.f : float(v - 12) / 243; }; in.throttle = std::max(in.throttle, trigger(g.bRightTrigger)); in.brake = std::max(in.brake, trigger(g.bLeftTrigger)); in.handbrake |= bool(g.wButtons & XINPUT_GAMEPAD_A); in.lookBack |= bool(g.wButtons & XINPUT_GAMEPAD_LEFT_SHOULDER);
  auto hit = [&](WORD b) { return (g.wButtons & b) && !(was & b); }; const bool up = hit(XINPUT_GAMEPAD_DPAD_UP), down = hit(XINPUT_GAMEPAD_DPAD_DOWN), left = hit(XINPUT_GAMEPAD_DPAD_LEFT), right = hit(XINPUT_GAMEPAD_DPAD_RIGHT); in.confirm |= hit(XINPUT_GAMEPAD_A); in.pause |= hit(XINPUT_GAMEPAD_START); in.map |= hit(XINPUT_GAMEPAD_BACK); in.camera |= hit(XINPUT_GAMEPAD_Y); if (up) in.menu = -1; if (down) in.menu = 1; if (up || down || left || right) in.pad = true;
  if (menu) { auto pan = [&](SHORT v) { const float p = stick(v); return fabsf(p) < .15f ? 0.f : p; }; in.pan += V2(pan(g.sThumbRX), -pan(g.sThumbRY)) * 9; in.back |= hit(XINPUT_GAMEPAD_B); in.travel |= hit(XINPUT_GAMEPAD_X); if (left) in.side = -1; if (right) in.side = 1; if (hit(XINPUT_GAMEPAD_LEFT_SHOULDER)) in.page = -1; if (hit(XINPUT_GAMEPAD_RIGHT_SHOULDER)) in.page = 1; } else { in.reset |= hit(XINPUT_GAMEPAD_B); in.travel |= left; in.assist |= right; } was = g.wButtons; return in; }
void keyDown(int k, bool again) {
  if (k == VK_DOWN || k == 'S') edge.menu = 1; if (k == VK_UP || k == 'W') edge.menu = -1; if (k == VK_RIGHT || k == 'D') edge.side = 1; if (k == VK_LEFT || k == 'A') edge.side = -1; // menus repeat while a key is held
  if (!again) switch (k) { case VK_RETURN: edge.confirm = true; break; case VK_ESCAPE: edge.pause = edge.back = true; break; case 'R': edge.reset = true; break; case 'C': edge.camera = true; break; case VK_TAB: edge.stats = true; break; case 'X': edge.assist = true; break; case 'T': edge.travel = true; break; case 'M': edge.map = true; break; case 'P': edge.photo = true; break; case 'Q': edge.page = -1; break; case 'E': edge.page = 1; break; case 'F': case VK_F11: toggle = true; break; case 'G': better = true; break; default: break; } keys.insert(k); }
LRESULT CALLBACK proc(HWND w, UINT m, WPARAM a, LPARAM b) {
  auto place = [&] { pointer = V2(float(GET_X_LPARAM(b)), float(GET_Y_LPARAM(b))) / unit; }; switch (m) {
    case WM_CLOSE: closing = true; if (!loaded) { finished = true; TerminateProcess(GetCurrentProcess(), 0); } return 0;
    case WM_SIZE: resized = true; if (!loaded) InvalidateRect(w, nullptr, TRUE); return 0;
    case WM_DPICHANGED: { dpi = float(LOWORD(a)) / 96; auto* r = (RECT*)b; SetWindowPos(w, nullptr, r->left, r->top, r->right - r->left, r->bottom - r->top, SWP_NOZORDER | SWP_NOACTIVATE); return 0; }
    case WM_KILLFOCUS: keys.clear(); lost = true; return 0;
    case WM_KEYDOWN: keyDown(int(a), b & (1 << 30)); return 0;
    case WM_KEYUP: keys.erase(int(a)); return 0;
    case WM_SYSKEYDOWN: if (a == VK_RETURN && !(b & (1 << 30))) toggle = true; if (a == VK_F4) return DefWindowProcA(w, m, a, b); return 0;
    case WM_SYSKEYUP: keys.erase(int(a)); return 0; case WM_SYSCHAR: return 0;
    case WM_MOUSEMOVE: { const f2 from = pointer; place(); if (a & MK_LBUTTON) edge.pan += pointer - from; if (simd_distance(pointer, from) > 0) hideCursor = false; return 0; }
    case WM_LBUTTONDOWN: place(); pressed = pointer; SetCapture(w); return 0;
    case WM_LBUTTONUP: place(); ReleaseCapture(); if (simd_distance(pointer, pressed) < 6) edge.click = true; return 0;
    case WM_MOUSEWHEEL: edge.zoom += float(GET_WHEEL_DELTA_WPARAM(a)) / 120 * .12f; return 0;
    case WM_SETCURSOR: if (LOWORD(b) == HTCLIENT) { SetCursor(hideCursor ? nullptr : LoadCursorA(nullptr, (LPCSTR)IDC_ARROW)); return TRUE; } break;
    case WM_ERASEBKGND: return 1;
    case WM_PAINT: { PAINTSTRUCT p; HDC h = BeginPaint(w, &p); if (!loaded) { RECT r; GetClientRect(w, &r); FillRect(h, &r, (HBRUSH)GetStockObject(BLACK_BRUSH)); SetTextColor(h, RGB(235, 235, 240)); SetBkMode(h, TRANSPARENT); HFONT f = CreateFontA(-int(26 * dpi), 0, 0, 0, FW_BOLD, TRUE, 0, 0, DEFAULT_CHARSET, 0, 0, CLEARTYPE_QUALITY, 0, "Segoe UI"); HGDIOBJ was = SelectObject(h, f); DrawTextA(h, "NEON SHUTO   building the world...", -1, &r, DT_CENTER | DT_VCENTER | DT_SINGLELINE); SelectObject(h, was); DeleteObject(f); } EndPaint(w, &p); return 0; }
    default: break; } return DefWindowProcA(w, m, a, b); }
void pump() { MSG m; while (PeekMessageA(&m, nullptr, 0, 0, PM_REMOVE)) { TranslateMessage(&m); DispatchMessageA(&m); } }

// ---------------------------------------------------------------- the window
WINDOWPLACEMENT windowed{}; int mode = 0;
void screen(int want) { // 0 window, 1 and 2 the whole screen without a frame
  if ((want != 0) == (mode != 0)) { mode = want; return; } if (want) { windowed.length = sizeof windowed; GetWindowPlacement(win, &windowed); MONITORINFO i{}; i.cbSize = sizeof i; GetMonitorInfoA(MonitorFromWindow(win, MONITOR_DEFAULTTONEAREST), &i); SetWindowLongPtrA(win, GWL_STYLE, WS_POPUP | WS_VISIBLE); SetWindowPos(win, HWND_TOP, i.rcMonitor.left, i.rcMonitor.top, i.rcMonitor.right - i.rcMonitor.left, i.rcMonitor.bottom - i.rcMonitor.top, SWP_FRAMECHANGED); } else { SetWindowLongPtrA(win, GWL_STYLE, WS_OVERLAPPEDWINDOW | WS_VISIBLE); SetWindowPlacement(win, &windowed); SetWindowPos(win, nullptr, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED); } mode = want; }
std::string known(REFKNOWNFOLDERID id) { PWSTR p = nullptr; std::string o = "."; if (SUCCEEDED(SHGetKnownFolderPath(id, 0, nullptr, &p))) { char b[2048]; if (WideCharToMultiByte(CP_ACP, 0, p, -1, b, sizeof b, nullptr, nullptr) > 0) o = b; } CoTaskMemFree(p); return o; }
}
void startAudio(AudioParams* p) { synth = new Synth(p, 48000); playing = true; speaker = std::thread([] { CoInitializeEx(nullptr, COINIT_MULTITHREADED); SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_TIME_CRITICAL); bool said = false; while (playing) { if (!play() && !said) { said = true; fprintf(stderr, "no sound device\n"); } for (int i = 0; i < 10 && playing; i++) Sleep(100); } CoUninitialize(); }); }
void stopAudio() { playing = false; if (speaker.joinable()) speaker.join(); }

int WINAPI WinMain(HINSTANCE self, HINSTANCE, LPSTR, int) {
  CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED); home = known(FOLDERID_LocalAppData) + "\\Neon Shuto"; CreateDirectoryA(home.c_str(), nullptr); logFile = home + "\\log.txt"; if (freopen(logFile.c_str(), "w", stderr)) setvbuf(stderr, nullptr, _IONBF, 0); freopen("NUL", "w", stdout); std::atexit(leaving); SetUnhandledExceptionFilter(crashed); std::set_terminate([] { fprintf(stderr, "unhandled C++ exception, out of memory?\n"); explain("Neon Shuto crashed"); TerminateProcess(GetCurrentProcess(), 3); });
  { char exe[2048]; const DWORD n = GetModuleFileNameA(nullptr, exe, sizeof exe); std::string d(exe, n); d = d.substr(0, d.find_last_of('\\')); SetCurrentDirectoryA(d.c_str()); fprintf(stderr, "Neon Shuto for Windows, in %s\n", d.c_str()); } for (const char* f : {"data/models.nsm", "data/map/map.bin", "data/art.bin", "data/basic.hlsl", "data/packs"}) if (GetFileAttributesA(f) == INVALID_FILE_ATTRIBUTES) { MessageBoxA(nullptr, "The folder \"data\" is missing next to the program.\n\nIf you opened the game from inside the zip file: right-click the zip, choose \"Extract All\", and start the game from the new folder.", "Neon Shuto", MB_OK | MB_ICONWARNING); finished = true; return 1; }
  WNDCLASSEXA c{}; c.cbSize = sizeof c; c.lpfnWndProc = proc; c.hInstance = self; c.hCursor = LoadCursorA(nullptr, (LPCSTR)IDC_ARROW); c.lpszClassName = "NeonShuto"; RegisterClassExA(&c); dpi = float(GetDpiForSystem()) / 96; RECT area{}; SystemParametersInfoA(SPI_GETWORKAREA, 0, &area, 0); const int w = std::min(int(1440 * dpi), int(area.right - area.left)), h = std::min(int(860 * dpi), int(area.bottom - area.top)); win = CreateWindowExA(0, "NeonShuto", "Neon Shuto", WS_OVERLAPPEDWINDOW, area.left + (area.right - area.left - w) / 2, area.top + (area.bottom - area.top - h) / 2, w, h, nullptr, nullptr, self, nullptr); if (!win) { fprintf(stderr, "no window\n"); exit(1); } dpi = float(GetDpiForWindow(win)) / 96; ShowWindow(win, SW_SHOWNORMAL); UpdateWindow(win);
  Settings set; const std::string file = home + "\\settings.txt"; set.load(file); if (set[S_MODE]) screen(set[S_MODE]); auto client = [] { RECT r{}; GetClientRect(win, &r); return std::pair<int, int>(int(r.right), int(r.bottom)); }; auto [cw, ch] = client(); RenderConfig cfg; cfg.outW = std::max(320, cw); cfg.outH = std::max(200, ch); Scene* scene = nullptr; Renderer* ren = nullptr;
  { std::atomic<bool> done{false}; const double t0 = now(); std::thread load([&] { scene = new Scene; scene->build("data/models.nsm"); fprintf(stderr, "world built after %.1f s\n", now() - t0); gpu = startD3D11(win, cfg.outW, cfg.outH, "data/basic.hlsl"); ren = new Renderer(*scene, cfg, "data"); fprintf(stderr, "ready after %.1f s, %zu MB of graphics memory\n", now() - t0, ren->memory() >> 20); done = true; }); while (!done) { MsgWaitForMultipleObjects(0, nullptr, FALSE, 30, QS_ALLINPUT); pump(); } load.join(); }
  Game* game = new Game(*scene, *ren, set); game->intros = true; startAudio(&game->audio); loaded = true; resized = true; edge = Input{}; lost = false; timeBeginPeriod(1); FrameInput fi; int applied = -1; double last = 0, due = 0, tally = now(); int frames = 0;
  static const float LIMIT[7] = {0, 30, 60, 90, 120, 144, 240}; auto hertz = [] { DEVMODEA m{}; m.dmSize = sizeof m; MONITORINFOEXA i{}; i.cbSize = sizeof i; return GetMonitorInfoA(MonitorFromWindow(win, MONITOR_DEFAULTTONEAREST), &i) && EnumDisplaySettingsA(i.szDevice, ENUM_CURRENT_SETTINGS, &m) && m.dmDisplayFrequency > 1 ? float(m.dmDisplayFrequency) : 60.f; }; float hz = hertz();
  while (!closing && !game->quit) {
    pump(); if (toggle) { toggle = false; set.set(S_MODE, set[S_MODE] ? 0 : 1); } if (better) { better = false; const int p = (set[S_PRESET] + 1) % 4; set.preset(p); game->notify(set.all[S_PRESET].options[size_t(p)]); }
    if (applied != set.version) { if (applied >= 0) set.save(file); applied = set.version; screen(set[S_MODE]); }
    if (lost) { lost = false; if (game->state == Game::Race || game->state == Game::Roam || game->state == Game::Countdown) { game->paused = true; game->audio.master = 0; } } if (IsIconic(win)) { Sleep(50); last = 0; continue; }
    if (resized) { resized = false; auto [x, y] = client(); if (x >= 16 && y >= 16) ren->resize(x, y); unit = std::max(dpi, float(ren->cfg.outH) / 950); hz = hertz(); }
    const bool free_ = !set[S_VSYNC] || set[S_REFRESH]; const float limit = LIMIT[set[S_LIMIT]]; if (limit > 0 && (free_ || limit < hz - 1)) { due = std::max(due + 1 / double(limit), now() - .5 / double(limit)); while (due - now() > .002) Sleep(1); while (now() < due) YieldProcessor(); pump(); }
    const double t = now(); const float dt = last > 0 ? float(t - last) : 1 / 60.f; last = t; game->refresh = limit > 0 ? std::min(limit, free_ ? limit : hz) : hz; game->update(clampf(dt, .0005f, .05f), readInput(game->menuOpen())); const bool driving = !game->menuOpen(); static bool drove = false; if (driving && !drove) { hideCursor = true; SetCursor(nullptr); } if (!driving) hideCursor = false; drove = driving;
    fi.parts.clear(); game->fill(fi, V2(float(ren->cfg.outW), float(ren->cfg.outH)) / unit); ren->render(fi, win); gpu->present(!free_);
    if (game->snap) { game->snap = false; fi.ui.clear(); fi.cut = false; ren->render(fi, nullptr); const std::string d = known(FOLDERID_Pictures) + "\\Neon Shuto"; CreateDirectoryA(d.c_str(), nullptr); char n[80]; const time_t s = time(nullptr); strftime(n, sizeof n, "\\Neon Shuto %Y-%m-%d %H.%M.%S.png", localtime(&s)); game->notify(ren->savePNG(d + n) ? "SAVED IN PICTURES" : "COULD NOT SAVE THE PICTURE"); }
    if (++frames; t - tally > 10) { fprintf(stderr, "%.0f frames a second, graphics %.1f ms, %dx%d, %d draws\n", frames / (t - tally), double(gpu->milliseconds()), ren->stats.w, ren->stats.h, ren->stats.draws); tally = t; frames = 0; } }
  set.save(file); stopAudio(); timeEndPeriod(1); finished = true; fflush(stderr); TerminateProcess(GetCurrentProcess(), 0); return 0; }
