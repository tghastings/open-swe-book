// Chapter 5, §5.3.1 — the failure postcondition of "Withdraw Cash from ATM" as a test:
// when the authorization reply is lost (B1), no cash leaves the machine and any debit the
// bank may have recorded is queued for reversal.
import java.util.ArrayList;
import java.util.List;

public class FailureGuarantee {
  static class LostReplyBank {              // the fake — records a debit, then the reply is lost
    List<Integer> debits = new ArrayList<>();
    void authorize(int amount) {
      debits.add(amount);
      throw new IllegalStateException("link lost");
    }
  }
  static class Atm {
    int dispensed = 0;                      // cash actually dispensed
    List<Integer> reversals = new ArrayList<>();  // unconfirmed authorizations to reverse
    void dispense(int amount) { dispensed += amount; }
  }
  static void withdraw(Atm atm, LostReplyBank bank, int amount) {  // steps 8–11
    try { bank.authorize(amount); }
    catch (IllegalStateException e) {       // B1 — outcome unknown: queue a reversal,
      atm.reversals.add(amount);            //      dispense nothing, return the card
      return;
    }
    atm.dispense(amount);
  }
  public static void main(String[] args) {
    Atm atm = new Atm();
    LostReplyBank bank = new LostReplyBank();
    withdraw(atm, bank, 200);
    // the worst case happened: the bank recorded a debit
    if (!bank.debits.equals(List.of(200))) throw new AssertionError("no debit recorded");
    // the failure postcondition: that debit is queued for reversal, and no cash went out
    if (!atm.reversals.equals(List.of(200))) throw new AssertionError("no reversal queued");
    if (atm.dispensed != 0) throw new AssertionError("cash dispensed");
    System.out.println("failure guarantee holds: no cash dispensed, unconfirmed debit queued for reversal");
  }
}
