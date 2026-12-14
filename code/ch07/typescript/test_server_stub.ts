// §7.5.2 Deploying Test Servers — a stub HTTP server that fails under /outage and
// otherwise answers with an empty schedule, asserting that the clinic client keeps an
// outage ("unavailable") apart from a day with no appointments.
import assert from "node:assert";
import http from "node:http";
import type { AddressInfo } from "node:net";

async function fetchAppointments(baseUrl: string): Promise<Buffer | null> {
  try {
    const resp = await fetch(baseUrl + "/appointments");
    if (!resp.ok) return null;           // error status: unavailable, not a crash
    return Buffer.from(await resp.arrayBuffer());   // an empty body: no appointments
  } catch {
    return null;                         // no connection: unavailable too
  }
}

// the stub: requests under /outage/ fail; the rest get 200 and an empty schedule
const stub = http.createServer((req, res) =>
  res.writeHead(req.url?.startsWith("/outage/") ? 500 : 200).end());
stub.listen(0, "127.0.0.1", async () => {
  const { port } = stub.address() as AddressInfo;
  const base = `http://127.0.0.1:${port}`;
  assert.strictEqual(await fetchAppointments(base + "/outage"), null);   // a 500
  assert.strictEqual((await fetchAppointments(base))?.length, 0);        // an empty 200
  stub.close();
  console.log("client kept an outage apart from an empty schedule");
});
