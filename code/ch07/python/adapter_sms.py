# §7.1.3 Adapting What You Do Not Own — the Adapter Pattern: the clinic's
# notify interface implemented over a vendor SMS SDK it cannot change.
class SmsGateway:                       # stand-in for a vendor SDK: its names, not ours
  def __init__(self):
    self.outbox = []

  def post_message(self, payload):
    self.outbox.append(payload)

class SmsNotifier:                      # adapter: notify() outside, SmsGateway inside
  def __init__(self, gateway, sender):
    self.gateway, self.sender = gateway, sender

  def notify(self, phone, text):
    self.gateway.post_message({"dest": phone, "src": self.sender, "text": text})

def send_reminder(notifier, phone, time):   # sees only notify()
  notifier.notify(phone, f"Reminder: appointment at {time}")

gw = SmsGateway()
send_reminder(SmsNotifier(gw, "CLINIC"), "555-0143", "9:30")
print(gw.outbox)  # [{'dest': '555-0143', 'src': 'CLINIC', 'text': 'Reminder: appointment at 9:30'}]

assert gw.outbox == [{"dest": "555-0143", "src": "CLINIC",
                      "text": "Reminder: appointment at 9:30"}]
