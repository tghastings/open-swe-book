// §7.1.3 Adapting What You Do Not Own — the Adapter Pattern: the clinic's
// notify interface implemented over a vendor SMS SDK it cannot change.
// Compact source file (JDK 25+): run with `java AdapterSms.java`.
interface Notifier { void notify(String phone, String text); }  // owned by the app

class SmsGateway {                       // stand-in for a vendor SDK: its names, not ours
  final List<Map<String, String>> outbox = new ArrayList<>();
  void postMessage(Map<String, String> payload) { outbox.add(payload); }
}

record SmsNotifier(SmsGateway gateway, String sender) implements Notifier { // adapter
  public void notify(String phone, String text) {
    gateway.postMessage(Map.of("dest", phone, "src", sender, "text", text));
  }
}

void sendReminder(Notifier notifier, String phone, String time) {  // sees only notify
  notifier.notify(phone, "Reminder: appointment at " + time);
}

void main() {
  var gw = new SmsGateway();
  sendReminder(new SmsNotifier(gw, "CLINIC"), "555-0143", "9:30");
  IO.println(gw.outbox);  // [{dest=555-0143, src=CLINIC, text=Reminder: ...}] (order may vary)

  var expected = List.of(Map.of("dest", "555-0143", "src", "CLINIC",
      "text", "Reminder: appointment at 9:30"));
  if (!gw.outbox.equals(expected)) throw new AssertionError("adapter should translate notify");
}
