// The network on Windows: WinHTTP. Its simple, waiting calls run on threads of their own, so that the game never waits.
#include "online.h"
#include <windows.h>
#include <winhttp.h>
#include <dpapi.h>
#include <condition_variable>
#include <deque>
#include <fstream>
#include <mutex>
#include <sstream>
#include <thread>
namespace {
struct Handle { HINTERNET h = nullptr; Handle(HINTERNET x = nullptr) : h(x) {} Handle(const Handle&) = delete; Handle& operator=(const Handle&) = delete; ~Handle() { if (h) WinHttpCloseHandle(h); } explicit operator bool() const { return h; } };
std::wstring wide(const std::string& s) { return std::wstring(s.begin(), s.end()); } // addresses and headers are plain ASCII
struct Address { std::wstring host, path; INTERNET_PORT port = 0; bool safe = false, ok = false; };
Address address(std::string url) { if (url.rfind("ws", 0) == 0) url = "http" + url.substr(2); const std::wstring u = wide(url); URL_COMPONENTS c{}; c.dwStructSize = sizeof c; c.dwHostNameLength = c.dwUrlPathLength = c.dwExtraInfoLength = DWORD(-1); Address a; if (!WinHttpCrackUrl(u.c_str(), 0, 0, &c)) return a; a.host.assign(c.lpszHostName, c.dwHostNameLength); a.path.assign(c.lpszUrlPath, c.dwUrlPathLength); a.path.append(c.lpszExtraInfo, c.dwExtraInfoLength); if (a.path.empty()) a.path = L"/"; a.port = c.nPort; a.safe = c.nScheme == INTERNET_SCHEME_HTTPS; a.ok = true; return a; }
HINTERNET session() { HINTERNET s = WinHttpOpen(L"NeonShuto/" NS_VERSION_W, WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, WINHTTP_NO_PROXY_NAME, WINHTTP_NO_PROXY_BYPASS, 0); if (s) WinHttpSetTimeouts(s, 10000, 10000, 15000, 15000); return s; }
HINTERNET request(HINTERNET connection, const Address& a, const wchar_t* method, const std::string& token) { HINTERNET r = WinHttpOpenRequest(connection, method, a.path.c_str(), nullptr, WINHTTP_NO_REFERER, WINHTTP_DEFAULT_ACCEPT_TYPES, a.safe ? WINHTTP_FLAG_SECURE : 0); if (!r) return r; DWORD off = WINHTTP_DISABLE_COOKIES | WINHTTP_DISABLE_REDIRECTS; WinHttpSetOption(r, WINHTTP_OPTION_DISABLE_FEATURE, &off, sizeof off); /* the sign-in is for this server and is never carried on to another one */ if (!token.empty()) WinHttpAddRequestHeaders(r, wide("Authorization: Bearer " + token).c_str(), DWORD(-1), WINHTTP_ADDREQ_FLAG_ADD); return r; }
int status(HINTERNET r) { DWORD v = 0, n = sizeof v; return WinHttpQueryHeaders(r, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, WINHTTP_HEADER_NAME_BY_INDEX, &v, &n, WINHTTP_NO_HEADER_INDEX) ? int(v) : 0; }
// Everything the threads touch belongs to them together, so that none of them ever sees something that has gone.
struct Shared { std::mutex lock; std::condition_variable wake; struct Job { int id; std::string method, url, token, body; bool json; }; std::deque<Job> jobs; std::deque<Link::Reply> replies; std::deque<Link::Event> events; bool quit = false; int line = 0; /* number of the present live connection */ std::deque<std::pair<std::string, bool>> post; };
void asking(std::shared_ptr<Shared> s) {
  Handle net(session()); for (;;) { Shared::Job j; { std::unique_lock g(s->lock); s->wake.wait(g, [&] { return s->quit || !s->jobs.empty(); }); if (s->quit) return; j = std::move(s->jobs.front()); s->jobs.pop_front(); }
    Link::Reply a{j.id, 0, ""}; if (const Address to = address(j.url); to.ok && net) { Handle c(WinHttpConnect(net.h, to.host.c_str(), to.port, 0)), r(c ? request(c.h, to, wide(j.method).c_str(), j.token) : nullptr); if (r) { if (j.method != "GET") WinHttpAddRequestHeaders(r.h, j.json ? L"Content-Type: application/json" : L"Content-Type: text/plain", DWORD(-1), WINHTTP_ADDREQ_FLAG_ADD);
        if (WinHttpSendRequest(r.h, WINHTTP_NO_ADDITIONAL_HEADERS, 0, j.body.empty() ? WINHTTP_NO_REQUEST_DATA : (void*)j.body.data(), DWORD(j.body.size()), DWORD(j.body.size()), 0) && WinHttpReceiveResponse(r.h, nullptr)) { a.status = status(r.h); char b[8192]; DWORD n = 0; while (a.body.size() < 1 << 20) { if (!WinHttpReadData(r.h, b, sizeof b, &n)) { a.status = 0; break; } if (!n) break; a.body.append(b, n); } } } }
    std::lock_guard g(s->lock); s->replies.push_back(std::move(a)); } }
void talking(std::shared_ptr<Shared> s, int line, std::string url, std::string token, int protocol) {
  auto tell = [&](Link::Event e) { std::lock_guard g(s->lock); if (line == s->line && (e.kind != Link::Event::BYTES || s->events.size() < 400)) /* a hidden window does not look for a while: positions are soon old, words are not */ s->events.push_back(std::move(e)); }; int why = 0; HINTERNET ws = nullptr; Handle net(session()); const Address to = address(url);
  auto still = [&] { std::lock_guard g(s->lock); return line == s->line && !s->quit; }; // the calls below cannot be called off, but a connection nobody wants any more must not take the place of the next one
  if (net && to.ok && still()) { Handle c(WinHttpConnect(net.h, to.host.c_str(), to.port, 0)), r(c ? request(c.h, to, L"GET", token) : nullptr); if (r) { WinHttpAddRequestHeaders(r.h, (L"X-Neon-Protocol: " + std::to_wstring(protocol)).c_str(), DWORD(-1), WINHTTP_ADDREQ_FLAG_ADD); if (still() && WinHttpSetOption(r.h, WINHTTP_OPTION_UPGRADE_TO_WEB_SOCKET, nullptr, 0) && WinHttpSendRequest(r.h, WINHTTP_NO_ADDITIONAL_HEADERS, 0, nullptr, 0, 0, 0) && WinHttpReceiveResponse(r.h, nullptr)) { why = status(r.h); if (why == 101) { why = 0; ws = WinHttpWebSocketCompleteUpgrade(r.h, 0); } } }
    if (ws) { DWORD wait = 30000; WinHttpSetOption(ws, WINHTTP_OPTION_RECEIVE_TIMEOUT, &wait, sizeof wait); tell({Link::Event::OPENED, 0, ""}); // the server answers our questions about the time every 3 s, so 30 s of silence mean that the line is dead
      std::thread sender([s, line, ws] { for (;;) { std::pair<std::string, bool> d; { std::unique_lock g(s->lock); s->wake.wait(g, [&] { return s->quit || line != s->line || !s->post.empty(); }); if (s->quit || line != s->line) break; d = std::move(s->post.front()); s->post.pop_front(); } if (WinHttpWebSocketSend(ws, d.second ? WINHTTP_WEB_SOCKET_UTF8_MESSAGE_BUFFER_TYPE : WINHTTP_WEB_SOCKET_BINARY_MESSAGE_BUFFER_TYPE, d.first.data(), DWORD(d.first.size()))) break; } WinHttpWebSocketShutdown(ws, WINHTTP_WEB_SOCKET_SUCCESS_CLOSE_STATUS, nullptr, 0); }); // the farewell; the server answers it, and that ends the loop below
      std::string whole; std::vector<char> b(65536); for (;;) { DWORD n = 0; WINHTTP_WEB_SOCKET_BUFFER_TYPE kind; if (WinHttpWebSocketReceive(ws, b.data(), DWORD(b.size()), &n, &kind)) break; if (kind == WINHTTP_WEB_SOCKET_CLOSE_BUFFER_TYPE) { USHORT code = 0; char text[128]; DWORD m = 0; WinHttpWebSocketQueryCloseStatus(ws, &code, text, sizeof text, &m); why = code; break; } whole.append(b.data(), n); if (whole.size() > 65536) break; if (kind == WINHTTP_WEB_SOCKET_UTF8_MESSAGE_BUFFER_TYPE) tell({Link::Event::TEXT, 0, std::move(whole)}), whole.clear(); else if (kind == WINHTTP_WEB_SOCKET_BINARY_MESSAGE_BUFFER_TYPE) tell({Link::Event::BYTES, 0, std::move(whole)}), whole.clear(); }
      tell({Link::Event::CLOSED, why, ""}); { std::lock_guard g(s->lock); if (line == s->line) s->line++; } s->wake.notify_all(); sender.join(); WinHttpCloseHandle(ws); return; } }
  tell({Link::Event::CLOSED, why, ""}); }
struct WinLink : Link {
  std::shared_ptr<Shared> s = std::make_shared<Shared>(); WinLink() { for (int k = 0; k < 2; k++) std::thread(asking, s).detach(); } ~WinLink() override { { std::lock_guard g(s->lock); s->quit = true; } s->wake.notify_all(); }
  void ask(int id, const std::string& method, const std::string& url, const std::string& token, const std::string& body, bool json) override { { std::lock_guard g(s->lock); s->jobs.push_back({id, method, url, token, body, json}); } s->wake.notify_all(); }
  bool reply(Reply& r) override { std::lock_guard g(s->lock); if (s->replies.empty()) return false; r = std::move(s->replies.front()); s->replies.pop_front(); return true; }
  void open(const std::string& url, const std::string& token, int protocol) override { close(); int line; { std::lock_guard g(s->lock); line = s->line; } std::thread(talking, s, line, url, token, protocol).detach(); }
  void send(const std::string& d, bool text) override { { std::lock_guard g(s->lock); if (!text && s->post.size() > 20) return; /* old positions help nobody */ if (s->post.size() < 200) s->post.push_back({d, text}); } s->wake.notify_all(); }
  void close() override { { std::lock_guard g(s->lock); s->line++; s->events.clear(); s->post.clear(); } s->wake.notify_all(); }
  bool next(Event& e) override { std::lock_guard g(s->lock); if (s->events.empty()) return false; e = std::move(s->events.front()); s->events.pop_front(); return true; }
  bool keep(const std::string& file, const std::string& secret) override { if (secret.empty()) { DeleteFileA(file.c_str()); return true; } DATA_BLOB in{DWORD(secret.size()), (BYTE*)secret.data()}, out{}; if (!CryptProtectData(&in, L"Neon Shuto", nullptr, nullptr, nullptr, CRYPTPROTECT_UI_FORBIDDEN, &out)) return false; std::ofstream f(file, std::ios::binary | std::ios::trunc); f.write((const char*)out.pbData, out.cbData); LocalFree(out.pbData); return bool(f); }
  std::string recall(const std::string& file) override { std::ifstream f(file, std::ios::binary); std::stringstream t; t << f.rdbuf(); std::string d = t.str(), s_; if (d.empty()) return ""; DATA_BLOB in{DWORD(d.size()), (BYTE*)d.data()}, out{}; if (!CryptUnprotectData(&in, nullptr, nullptr, nullptr, nullptr, CRYPTPROTECT_UI_FORBIDDEN, &out)) return ""; s_.assign((const char*)out.pbData, out.cbData); LocalFree(out.pbData); return s_; }
};
}
std::unique_ptr<Link> openLink() { return std::make_unique<WinLink>(); }
