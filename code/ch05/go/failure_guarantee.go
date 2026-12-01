// Chapter 5, §5.3.1 — the failure postcondition of "Withdraw Cash from ATM" as a test:
// when the authorization reply is lost (B1), no cash leaves the machine and any debit the
// bank may have recorded is queued for reversal.
package main

import (
	"errors"
	"fmt"
	"slices"
)

type LostReplyBank struct{ debits []int } // the fake — records a debit, then the reply is lost
func (b *LostReplyBank) authorize(amount int) error {
	b.debits = append(b.debits, amount)
	return errors.New("link lost")
}

type Atm struct {
	dispensed int   // cash actually dispensed
	reversals []int // unconfirmed authorizations queued for reversal
}

func (a *Atm) dispense(amount int) { a.dispensed += amount }

func withdraw(atm *Atm, bank *LostReplyBank, amount int) { // steps 8–11 of the basic flow
	if err := bank.authorize(amount); err != nil {
		atm.reversals = append(atm.reversals, amount) // B1 — outcome unknown: queue a reversal,
		return                                        // dispense nothing, return the card
	}
	atm.dispense(amount)
}

func main() {
	atm, bank := &Atm{}, &LostReplyBank{}
	withdraw(atm, bank, 200)
	// the failure postcondition: no cash out, and every possible debit is queued for reversal
	if atm.dispensed != 0 || !slices.Equal(atm.reversals, bank.debits) {
		panic("failure postcondition violated")
	}
	fmt.Println("failure guarantee holds: no cash dispensed, unconfirmed debit queued for reversal")
}
