# §7.1.3 Adapting What You Do Not Own — the Adapter Pattern: the clinic's
# notify interface implemented over a vendor SMS SDK it cannot change.
class SmsGateway                        # stand-in for a vendor SDK: its names, not ours
  attr_reader :outbox

  def initialize = @outbox = []
  def post_message(payload) = @outbox << payload
end

class SmsNotifier                       # adapter: notify outside, SmsGateway inside
  def initialize(gateway, sender)
    @gateway, @sender = gateway, sender
  end

  def notify(phone, text)
    @gateway.post_message({ dest: phone, src: @sender, text: text })
  end
end

def send_reminder(notifier, phone, time)  # sees only notify
  notifier.notify(phone, "Reminder: appointment at #{time}")
end

gw = SmsGateway.new
send_reminder(SmsNotifier.new(gw, "CLINIC"), "555-0143", "9:30")
p gw.outbox  # [{dest: "555-0143", src: "CLINIC", text: "Reminder: appointment at 9:30"}]

expected = [{ dest: "555-0143", src: "CLINIC", text: "Reminder: appointment at 9:30" }]
raise "adapter should translate notify into one post_message" unless gw.outbox == expected
