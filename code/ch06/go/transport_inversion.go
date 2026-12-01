// Chapter 6, §6.5.3 (A Development View: Module Hierarchies) — dependency inversion.
// The application layer owns the Transport interface; WebSocketTransport and a test
// fake both conform to it from below.
// Run: go run transport_inversion.go
package main

import (
	"bytes"
	"fmt"
	"io"
	"log"
)

type Transport interface { // owned by the application layer
	Deliver(to, body string) error
}

type MessageRouter struct{ transport Transport } // sees only the interface
func (r MessageRouter) Route(message map[string]string) error {
	return r.transport.Deliver(message["to"], message["body"])
}

type WebSocketTransport struct{ sock io.Writer } // infrastructure, conforming from below
func (t WebSocketTransport) Deliver(to, body string) error {
	_, err := t.sock.Write([]byte(to + ":" + body))
	return err
}

// FakeTransport never says "implements Transport" — satisfying it is enough.
type FakeTransport struct{ sent [][2]string } // a tiny test double
func (t *FakeTransport) Deliver(to, body string) error {
	t.sent = append(t.sent, [2]string{to, body})
	return nil
}

func main() {
	fake := &FakeTransport{}
	err := MessageRouter{fake}.Route(map[string]string{"to": "eloise", "body": "you are on call"})
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(fake.sent) // [[eloise you are on call]]

	// The real implementation conforms too — fed a stand-in writer here so the
	// file runs without a network.
	var sock bytes.Buffer
	router := MessageRouter{WebSocketTransport{&sock}}
	if err := router.Route(map[string]string{"to": "eloise", "body": "hi"}); err != nil {
		log.Fatal(err)
	}
	fmt.Println(sock.String()) // eloise:hi
}
