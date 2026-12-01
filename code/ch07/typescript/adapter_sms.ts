// §7.1.3 Adapting What You Do Not Own — the Adapter Pattern: the clinic's
// notify interface implemented over a vendor SMS SDK it cannot change.
import assert from "node:assert";

interface Notifier { notify(phone: string, text: string): void }  // owned by the app

type Payload = { dest: string; src: string; text: string };
class SmsGateway {                      // stand-in for a vendor SDK: its names, not ours
  outbox: Payload[] = [];
  postMessage(payload: Payload) { this.outbox.push(payload); }
}

class SmsNotifier implements Notifier { // adapter: Notifier outside, SmsGateway inside
  gateway: SmsGateway;
  sender: string;
  constructor(gateway: SmsGateway, sender: string) { this.gateway = gateway; this.sender = sender; }
  notify(phone: string, text: string) {
    this.gateway.postMessage({ dest: phone, src: this.sender, text });
  }
}

function sendReminder(notifier: Notifier, phone: string, time: string) {  // sees only notify
  notifier.notify(phone, `Reminder: appointment at ${time}`);
}

const gw = new SmsGateway();
sendReminder(new SmsNotifier(gw, "CLINIC"), "555-0143", "9:30");
console.log(gw.outbox); // [ { dest: '555-0143', src: 'CLINIC', text: 'Reminder: ...' } ]

assert.deepStrictEqual(gw.outbox,
  [{ dest: "555-0143", src: "CLINIC", text: "Reminder: appointment at 9:30" }]);
