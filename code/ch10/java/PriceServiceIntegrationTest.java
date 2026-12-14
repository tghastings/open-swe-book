// §10.2.2 — PriceService plus the integration test that wires the real
// (map-backed) implementations of the Catalog and Discounts interfaces together.
import static org.junit.jupiter.api.Assertions.*;
import java.util.Map;
import org.junit.jupiter.api.Test;

interface Catalog { double priceOf(String item); }
interface Discounts { int percentFor(String item); }

// the real (map-backed) components
record MapCatalog(Map<String, Double> prices) implements Catalog {
  public double priceOf(String item) { return prices.get(item); }
}
record MapDiscounts(Map<String, Integer> percents) implements Discounts {
  public int percentFor(String item) { return percents.getOrDefault(item, 0); }
}

class PriceService {
  private final Catalog catalog;      // unit A: name -> base price
  private final Discounts discounts;  // unit B: name -> percent off

  PriceService(Catalog catalog, Discounts discounts) {
    this.catalog = catalog;
    this.discounts = discounts;
  }

  double quote(String item) {
    double base = catalog.priceOf(item);
    double pct = discounts.percentFor(item);
    return applyDiscount(base, pct);
  }

  /** Reduce price by percent (0..100). Throws IllegalArgumentException on bad input. */
  static double applyDiscount(double price, double percent) {
    if (price < 0) throw new IllegalArgumentException("price must be non-negative");
    if (percent < 0 || percent > 100)
      throw new IllegalArgumentException("percent must be in 0..100");
    long cents = Math.round(price * 100);                            // whole cents, held exactly
    return Math.floor((cents * (100 - percent) + 50) / 100) / 100;  // + 50 rounds a half cent up
  }
}

class PriceServiceIntegrationTest {
  @Test void quoteIntegratesCatalogAndDiscounts() {
    Catalog catalog = new MapCatalog(Map.of("mug", 12.0));
    Discounts discounts = new MapDiscounts(Map.of("mug", 25));
    PriceService svc = new PriceService(catalog, discounts);
    assertEquals(9.0, svc.quote("mug"));  // 12.0 * (1 - 0.25)
  }
}
