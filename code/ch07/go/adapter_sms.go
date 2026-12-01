// §7.1.3 Adapting What You Do Not Own — the Adapter Pattern: the clinic's
// notify interface implemented over a vendor SMS SDK it cannot change.
package main

import "fmt"

type Notifier interface{ Notify(phone, text string) } // owned by the application

type SmsGateway struct{ Outbox []map[string]string } // stand-in for a vendor SDK
func (g *SmsGateway) PostMessage(payload map[string]string) {
	g.Outbox = append(g.Outbox, payload)
}

type SmsNotifier struct { // adapter: Notifier outside, SmsGateway inside
	gateway *SmsGateway
	sender  string
}

func (n SmsNotifier) Notify(phone, text string) {
	n.gateway.PostMessage(map[string]string{"dest": phone, "src": n.sender, "text": text})
}

func SendReminder(n Notifier, phone, time string) { // sees only Notify
	n.Notify(phone, "Reminder: appointment at "+time)
}

func main() {
	gw := &SmsGateway{}
	SendReminder(SmsNotifier{gw, "CLINIC"}, "555-0143", "9:30")
	fmt.Println(gw.Outbox) // [map[dest:555-0143 src:CLINIC text:Reminder: appointment at 9:30]]

	want := map[string]string{"dest": "555-0143", "src": "CLINIC",
		"text": "Reminder: appointment at 9:30"}
	if len(gw.Outbox) != 1 || fmt.Sprint(gw.Outbox[0]) != fmt.Sprint(want) {
		panic("adapter should translate Notify into one PostMessage payload")
	}
}
