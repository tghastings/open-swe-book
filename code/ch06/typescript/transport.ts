// Chapter 6, §6.5.3 (A Development View: Module Hierarchies) — dependency inversion.
// The application layer owns the Transport interface; WebSocketTransport and a test
// fake both conform to it from below.
// Run: node --experimental-strip-types transport.ts
import * as assert from "node:assert";

interface Transport { deliver(to: string, body: string): void; }
interface Message { to: string; body: string; }
interface Socket { send(data: string): void; }

class MessageRouter {                     // application code sees only the interface
  private transport: Transport;
  constructor(transport: Transport) { this.transport = transport; }
  route(message: Message) { this.transport.deliver(message.to, message.body); }
}

class WebSocketTransport implements Transport {   // infrastructure, from below
  private socket: Socket;
  constructor(socket: Socket) { this.socket = socket; }
  deliver(to: string, body: string) { this.socket.send(`${to}:${body}`); }
}

class FakeTransport implements Transport {        // a tiny test double
  sent: [string, string][] = [];
  deliver(to: string, body: string) { this.sent.push([to, body]); }
}

const fake = new FakeTransport();
new MessageRouter(fake).route({ to: "eloise", body: "you are on call" });
assert.deepStrictEqual(fake.sent, [["eloise", "you are on call"]]);
