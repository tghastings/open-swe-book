// Chapter 5, §5.3.1 — the failure postcondition of "Withdraw Cash from ATM" as a test:
// when the authorization reply is lost (B1), no cash leaves the machine and any debit the
// bank may have recorded is queued for reversal.
import assert from "node:assert";

class LostReplyBank {                       // the fake — records a debit, then the reply is lost
  debits: number[] = [];
  authorize(amount: number): void {
    this.debits.push(amount);
    throw new Error("link lost");
  }
}

class Atm {
  dispensed = 0;                            // cash actually dispensed
  reversals: number[] = [];                 // unconfirmed authorizations to reverse
  dispense(amount: number): void { this.dispensed += amount; }
}

function withdraw(atm: Atm, bank: LostReplyBank, amount: number): void {
  try { bank.authorize(amount); }          // steps 8–11 of the basic flow
  catch {                                  // B1 — outcome unknown: queue a reversal,
    atm.reversals.push(amount);            //      dispense nothing, return the card
    return;
  }
  atm.dispense(amount);
}

const atm = new Atm(), bank = new LostReplyBank();
withdraw(atm, bank, 200);
// the worst case happened: the bank recorded a debit
assert.deepEqual(bank.debits, [200]);
// the failure postcondition: that debit is queued for reversal, and no cash went out
assert.deepEqual(atm.reversals, [200]);
assert.equal(atm.dispensed, 0);
console.log("failure guarantee holds: no cash dispensed, unconfirmed debit queued for reversal");
