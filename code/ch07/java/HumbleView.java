// §7.3.3 Keep Views Simple — fat view vs. humble view over a view-model
// (clinic scheduler: invoice list with an overdue badge).
// Compact source file (JDK 25+): run with `java HumbleView.java`.
record Invoice(String patientName, LocalDate sentOn, boolean paid) {}

// --- Before: fat view --------------------------------------------------------
class InvoiceWidget {
  String render(Invoice invoice, LocalDate today) {
    String text = invoice.patientName();
    if (!invoice.paid() && ChronoUnit.DAYS.between(invoice.sentOn(), today) > 30) {
      text += " — OVERDUE";              // a business rule, trapped on screen
    }
    return text;
  }
}

// --- After: humble view ------------------------------------------------------
// the rule, extracted where tests reach it
boolean isOverdue(Invoice invoice, LocalDate today) {
  return !invoice.paid() && ChronoUnit.DAYS.between(invoice.sentOn(), today) > 30;
}

record InvoiceViewModel(String text) {}

InvoiceViewModel invoiceViewModel(Invoice invoice, LocalDate today) {
  String badge = isOverdue(invoice, today) ? " — OVERDUE" : "";
  return new InvoiceViewModel(invoice.patientName() + badge);
}

class HumbleInvoiceWidget {              // the book shows this as InvoiceWidget,
  String render(InvoiceViewModel vm) {   // rewritten; renamed so both versions
    return vm.text();                    // run in one file
  }
}

void testUnpaid31DaysIsOverdue() {   // explicit check: a bare assert is off without java -ea
  if (!isOverdue(new Invoice("Adilyn", LocalDate.of(2026, 6, 1), false),
      LocalDate.of(2026, 7, 2))) {
    throw new AssertionError("unpaid invoice sent 31 days ago should be overdue");
  }
}

void check(boolean ok, String what) {  // explicit checks run with or without java -ea
  if (!ok) throw new AssertionError(what);
}

void main() {
  var adilyn = new Invoice("Adilyn", LocalDate.of(2026, 6, 1), false);
  var today = LocalDate.of(2026, 7, 2);
  var fat = new InvoiceWidget().render(adilyn, today);
  check(fat.equals("Adilyn — OVERDUE"), "fat view shows the badge");

  var vm = invoiceViewModel(adilyn, today);
  check(new HumbleInvoiceWidget().render(vm).equals(fat), "humble view renders the same");
  check(!isOverdue(new Invoice("Ben", LocalDate.of(2026, 6, 15), false), today), "17 days");
  check(!isOverdue(new Invoice("Cho", LocalDate.of(2026, 5, 1), true), today), "paid");
  testUnpaid31DaysIsOverdue();
  IO.println("fat view and humble view render identically; rule tested directly");
}
