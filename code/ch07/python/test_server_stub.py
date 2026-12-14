# §7.5.2 Deploying Test Servers — a stub HTTP server that fails under /outage and
# otherwise answers with an empty schedule, asserting that the clinic client keeps an
# outage ("unavailable") apart from a day with no appointments.
import http.server, threading, urllib.error, urllib.request
# stub server, client, and both checks: about thirty lines of stdlib

class Stub(http.server.BaseHTTPRequestHandler):
  def do_GET(self):                    # /outage/... fails; the rest: an empty schedule
    if self.path.startswith("/outage/"):
      self.send_error(500)
    else:
      self.send_response(200)
      self.send_header("Content-Length", "0")
      self.end_headers()
  def log_message(self, *_):           # keep test output clean
    pass

def fetch_appointments(base_url):      # None means unavailable
  try:
    with urllib.request.urlopen(base_url + "/appointments") as resp:
      return resp.read()             # an empty body (b""): no appointments
  except urllib.error.URLError:      # error status (HTTPError) or no connection
    return None                      # unavailable, kept apart from an empty schedule

stub = http.server.HTTPServer(("127.0.0.1", 0), Stub)
threading.Thread(target=stub.serve_forever, daemon=True).start()

base = f"http://127.0.0.1:{stub.server_port}"
assert fetch_appointments(base + "/outage") is None    # a 500: unavailable
assert fetch_appointments(base) == b""                 # an empty 200: no appointments
stub.shutdown()
print("client kept an outage apart from an empty schedule")
