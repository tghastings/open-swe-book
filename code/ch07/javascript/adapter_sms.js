// §7.1.3 Adapting What You Do Not Own — the Adapter Pattern: the clinic's
// notify interface implemented over a vendor SMS SDK it cannot change.
const assert = require("node:assert");

class SmsGateway {                      // stand-in for a vendor SDK: its names, not ours
  outbox = [];
  postMessage(payload) { this.outbox.push(payload); }
}

class SmsNotifier {                     // adapter: notify() outside, SmsGateway inside
  constructor(gateway, sender) { this.gateway = gateway; this.sender = sender; }
  notify(phone, text) {
    this.gateway.postMessage({ dest: phone, src: this.sender, text });
  }
}

function sendReminder(notifier, phone, time) {   // sees only notify()
  notifier.notify(phone, `Reminder: appointment at ${time}`);
}

const gw = new SmsGateway();
sendReminder(new SmsNotifier(gw, "CLINIC"), "555-0143", "9:30");
console.log(gw.outbox); // [ { dest: '555-0143', src: 'CLINIC', text: 'Reminder: ...' } ]

assert.deepStrictEqual(gw.outbox,
  [{ dest: "555-0143", src: "CLINIC", text: "Reminder: appointment at 9:30" }]);
