# Chapter 5, §5.3.1 — the failure postcondition of "Withdraw Cash from ATM" as a test:
# when the authorization reply is lost (B1), no cash leaves the machine and any debit the
# bank may have recorded is queued for reversal.
class LostReplyBank                         # the fake — records a debit, then the reply is lost
  attr_reader :debits
  def initialize = @debits = []
  def authorize(amount)
    @debits << amount
    raise IOError, "link lost"
  end
end

class Atm
  attr_reader :dispensed, :reversals        # cash dispensed; authorizations to reverse
  def initialize
    @dispensed = 0
    @reversals = []
  end
  def dispense(amount) = @dispensed += amount
end

def withdraw(atm, bank, amount)             # steps 8–11 of the basic flow
  bank.authorize(amount)
  atm.dispense(amount)
rescue IOError                              # B1 — outcome unknown: queue a reversal,
  atm.reversals << amount                   #      dispense nothing, return the card
end

atm, bank = Atm.new, LostReplyBank.new
withdraw(atm, bank, 200)
# the worst case happened: the bank recorded a debit
raise "no debit recorded" unless bank.debits == [200]
# the failure postcondition: that debit is queued for reversal, and no cash went out
raise "no reversal queued" unless atm.reversals == [200]
raise "cash dispensed" unless atm.dispensed == 0
puts "failure guarantee holds: no cash dispensed, unconfirmed debit queued for reversal"
