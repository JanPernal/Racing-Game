// The network on the Mac: NSURLSession for questions and answers, and its WebSocket for the live connection.
#include "online.h"
#import <Foundation/Foundation.h>
#include <mutex>
#include <sys/stat.h>
#include <unistd.h>
#include <fcntl.h>
@interface NSNet : NSObject <NSURLSessionWebSocketDelegate> { @public std::mutex lock; std::vector<Link::Reply> replies; std::vector<Link::Event> events; NSURLSessionWebSocketTask* socket; } @end
@implementation NSNet
- (void)told:(Link::Event)e by:(NSURLSessionWebSocketTask*)t { std::lock_guard g(lock); if (t != socket) return; /* of a connection that has been given up */ if (e.kind == Link::Event::CLOSED) socket = nil; if (e.kind != Link::Event::BYTES || events.size() < 400) /* a hidden window does not look for a while: positions are soon old, words are not */ events.push_back(std::move(e)); }
- (void)listen:(NSURLSessionWebSocketTask*)t { __weak NSNet* me = self; [t receiveMessageWithCompletionHandler:^(NSURLSessionWebSocketMessage* m, NSError* error) { if (error || !m) return; /* didClose or didComplete tells why */ Link::Event e; if (m.type == NSURLSessionWebSocketMessageTypeData) { e.kind = e.BYTES; e.data.assign((const char*)m.data.bytes, m.data.length); } else { e.kind = e.TEXT; if (const char* s = m.string.UTF8String) e.data = s; } [me told:std::move(e) by:t]; [me listen:t]; }]; }
- (void)URLSession:(NSURLSession*)s webSocketTask:(NSURLSessionWebSocketTask*)t didOpenWithProtocol:(NSString*)p { [self told:{Link::Event::OPENED, 0, ""} by:t]; }
- (void)URLSession:(NSURLSession*)s webSocketTask:(NSURLSessionWebSocketTask*)t didCloseWithCode:(NSURLSessionWebSocketCloseCode)code reason:(NSData*)r { [self told:{Link::Event::CLOSED, int(code), ""} by:t]; }
- (void)URLSession:(NSURLSession*)s task:(NSURLSessionTask*)t didCompleteWithError:(NSError*)error { if (![t isKindOfClass:NSURLSessionWebSocketTask.class]) return; NSHTTPURLResponse* r = (NSHTTPURLResponse*)t.response; [self told:{Link::Event::CLOSED, r && r.statusCode != 101 ? int(r.statusCode) : 0, ""} by:(NSURLSessionWebSocketTask*)t]; }
- (void)URLSession:(NSURLSession*)s task:(NSURLSessionTask*)t willPerformHTTPRedirection:(NSHTTPURLResponse*)r newRequest:(NSURLRequest*)q completionHandler:(void (^)(NSURLRequest*))go { go(nil); } // the sign-in is for this server and is never carried on to another one
@end
namespace {
struct MacLink : Link {
  NSNet* net = [NSNet new]; NSURLSession* session;
  MacLink() { NSURLSessionConfiguration* c = NSURLSessionConfiguration.ephemeralSessionConfiguration; c.HTTPCookieAcceptPolicy = NSHTTPCookieAcceptPolicyNever; c.HTTPShouldSetCookies = NO; c.timeoutIntervalForRequest = 15; c.requestCachePolicy = NSURLRequestReloadIgnoringLocalCacheData; session = [NSURLSession sessionWithConfiguration:c delegate:net delegateQueue:nil]; }
  ~MacLink() override { close(); [session invalidateAndCancel]; }
  static NSMutableURLRequest* request(const std::string& url, const std::string& token) { NSURL* u = [NSURL URLWithString:@(url.c_str())]; if (!u) return nil; NSMutableURLRequest* q = [NSMutableURLRequest requestWithURL:u]; [q setValue:@"NeonShuto/" NS_VERSION forHTTPHeaderField:@"User-Agent"]; if (!token.empty()) [q setValue:@(("Bearer " + token).c_str()) forHTTPHeaderField:@"Authorization"]; return q; }
  void ask(int id, const std::string& method, const std::string& url, const std::string& token, const std::string& body, bool json) override {
    NSMutableURLRequest* q = request(url, token); NSNet* n = net; auto done = [n](Reply r) { std::lock_guard g(n->lock); n->replies.push_back(std::move(r)); }; if (!q) { done({id, 0, ""}); return; } q.HTTPMethod = @(method.c_str()); if (method != "GET") { q.HTTPBody = [NSData dataWithBytes:body.data() length:body.size()]; [q setValue:json ? @"application/json" : @"text/plain" forHTTPHeaderField:@"Content-Type"]; }
    [[session dataTaskWithRequest:q completionHandler:^(NSData* d, NSURLResponse* r, NSError* e) { Reply a{id, e ? 0 : int(((NSHTTPURLResponse*)r).statusCode), ""}; if (!e && d.length < 1 << 20) a.body.assign((const char*)d.bytes, d.length); done(std::move(a)); }] resume]; }
  bool reply(Reply& r) override { std::lock_guard g(net->lock); if (net->replies.empty()) return false; r = std::move(net->replies.front()); net->replies.erase(net->replies.begin()); return true; }
  void open(const std::string& url, const std::string& token, int protocol) override { close(); NSMutableURLRequest* q = request(url, token); if (!q) return; [q setValue:@(protocol).stringValue forHTTPHeaderField:@"X-Neon-Protocol"]; NSURLSessionWebSocketTask* t = [session webSocketTaskWithRequest:q]; t.maximumMessageSize = 65536; { std::lock_guard g(net->lock); net->socket = t; } [t resume]; [net listen:t]; }
  void send(const std::string& d, bool text) override { NSURLSessionWebSocketTask* t; { std::lock_guard g(net->lock); t = net->socket; } if (!t) return; NSURLSessionWebSocketMessage* m = text ? [[NSURLSessionWebSocketMessage alloc] initWithString:@(d.c_str())] : [[NSURLSessionWebSocketMessage alloc] initWithData:[NSData dataWithBytes:d.data() length:d.size()]]; [t sendMessage:m completionHandler:^(NSError*) {}]; }
  void close() override { NSURLSessionWebSocketTask* t; { std::lock_guard g(net->lock); t = net->socket; net->socket = nil; net->events.clear(); } [t cancelWithCloseCode:NSURLSessionWebSocketCloseCodeNormalClosure reason:nil]; }
  bool next(Event& e) override { std::lock_guard g(net->lock); if (net->events.empty()) return false; e = std::move(net->events.front()); net->events.erase(net->events.begin()); return true; }
  bool keep(const std::string& file, const std::string& secret) override { if (secret.empty()) { unlink(file.c_str()); return true; } const std::string t = file + ".new"; unlink(t.c_str()); const int f = ::open(t.c_str(), O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW, 0600); if (f < 0) return false; const bool ok = write(f, secret.data(), secret.size()) == ssize_t(secret.size()); ::close(f); return ok && !rename(t.c_str(), file.c_str()); }
  std::string recall(const std::string& file) override { std::string s; if (FILE* f = fopen(file.c_str(), "rb")) { char b[2048]; s.assign(b, fread(b, 1, sizeof b, f)); fclose(f); } return s; }
};
}
std::unique_ptr<Link> openLink() { return std::make_unique<MacLink>(); }
