// §7.5.2 Deploying Test Servers — a stub HTTP server that fails under /outage and
// otherwise answers with an empty schedule, asserting that the clinic client keeps an
// outage ("unavailable") apart from a day with no appointments.
// Compact source file (JDK 25+): run with `java StubServer500.java`.
import com.sun.net.httpserver.HttpServer;

Optional<byte[]> fetchAppointments(String baseUrl) {   // empty Optional: unavailable
  try (var in = URI.create(baseUrl + "/appointments").toURL().openStream()) {
    return Optional.of(in.readAllBytes());  // an empty array: no appointments
  } catch (IOException e) {                 // error status or no connection
    return Optional.empty();                // unavailable, kept apart from an empty schedule
  }
}

void main() throws Exception {
  var stub = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
  // the stub: requests under /outage/ fail; the rest get 200 and an empty schedule
  stub.createContext("/", exchange -> exchange.sendResponseHeaders(200, -1));
  stub.createContext("/outage/", exchange -> exchange.sendResponseHeaders(500, -1));
  stub.start();                          // serves requests on a background thread

  var base = "http://127.0.0.1:" + stub.getAddress().getPort();
  // explicit checks: a bare assert needs java -ea
  if (fetchAppointments(base + "/outage").isPresent()) {
    throw new AssertionError("a 500 should report the schedule as unavailable");
  }
  if (fetchAppointments(base).orElseThrow().length != 0) {
    throw new AssertionError("an empty 200 should yield an empty schedule");
  }
  stub.stop(0);
  IO.println("client kept an outage apart from an empty schedule");
}
