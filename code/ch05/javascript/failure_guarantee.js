// Chapter 5, §5.3.1 — the failure postcondition of "Withdraw Cash from ATM" as a test:
// when the authorization reply is lost (B1), no cash leaves the machine and any debit the
// bank may have recorded is queued for reversal.
const assert = require("node:assert");

class LostReplyBank {                       // the fake — records a debit, then the reply is lost
  debits = [];
  authorize(amount) {
    this.debits.push(amount);
    throw new Error("link lost");
  }
}

class Atm {
  dispensed = 0;                            // cash actually dispensed
  reversals = [];                           // unconfirmed authorizations to reverse
  dispense(amount) { this.dispensed += amount; }
}

function withdraw(atm, bank, amount) {      // steps 8–11 of the basic flow
  try { bank.authorize(amount); }
  catch {                                   // B1 — outcome unknown: queue a reversal,
    atm.reversals.push(amount);             //      dispense nothing, return the card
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
