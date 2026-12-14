# §7.5.2 Deploying Test Servers — a stub HTTP server that fails under /outage and
# otherwise answers with an empty schedule, asserting that the clinic client keeps an
# outage ("unavailable") apart from a day with no appointments.
require "net/http"
require "socket"

stub = TCPServer.new("127.0.0.1", 0)
Thread.new do
  loop do
    client = stub.accept                 # /outage/... fails; the rest: an empty schedule
    head = client.gets("\r\n\r\n")       # consume the request head
    status = head.start_with?("GET /outage/") ? "500 Internal Server Error" : "200 OK"
    client.write "HTTP/1.1 #{status}\r\nContent-Length: 0\r\n\r\n"
    client.close
  end
end

def fetch_appointments(base_url)       # nil means unavailable
  resp = Net::HTTP.get_response(URI(base_url + "/appointments"))
  resp.body if resp.is_a?(Net::HTTPSuccess)  # "" (an empty body): no appointments
rescue SocketError, SystemCallError    # no connection: unavailable too
  nil
end

base = "http://127.0.0.1:#{stub.addr[1]}"
raise unless fetch_appointments(base + "/outage").nil?   # a 500: unavailable
raise unless fetch_appointments(base) == ""              # an empty 200: no appointments
stub.close
puts "client kept an outage apart from an empty schedule"
