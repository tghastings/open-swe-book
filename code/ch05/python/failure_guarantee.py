# Chapter 5, §5.3.1 — the failure postcondition of "Withdraw Cash from ATM" as a test:
# when the authorization reply is lost (B1), no cash leaves the machine and any debit the
# bank may have recorded is queued for reversal.
class LostReplyBank:                        # the fake — records a debit, then the reply is lost
  def __init__(self): self.debits = []
  def authorize(self, amount):
    self.debits.append(amount)
    raise ConnectionError("link lost")

class Atm:
  def __init__(self):
    self.dispensed = 0                      # cash actually dispensed
    self.reversals = []                     # unconfirmed authorizations to reverse
  def dispense(self, amount): self.dispensed += amount

def withdraw(atm, bank, amount):            # steps 8–11 of the basic flow
  try: bank.authorize(amount)
  except ConnectionError:                   # B1 — outcome unknown: queue a reversal,
    atm.reversals.append(amount)            #      dispense nothing, return the card
    return
  atm.dispense(amount)

atm, bank = Atm(), LostReplyBank()
withdraw(atm, bank, 200)
# the worst case happened: the bank recorded a debit
assert bank.debits == [200]
# the failure postcondition: that debit is queued for reversal, and no cash went out
assert atm.reversals == [200]
assert atm.dispensed == 0
print("failure guarantee holds: no cash dispensed, unconfirmed debit queued for reversal")
