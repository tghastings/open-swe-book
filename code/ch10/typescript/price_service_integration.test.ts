// §10.2.2 — PriceService plus the integration test that wires the real
// (object-backed) implementations of the Catalog and Discounts interfaces together.
import test from "node:test";
import assert from "node:assert/strict";

// Reduce price by percent (0..100). Throws RangeError on bad input.
function applyDiscount(price: number, percent: number): number {
  if (price < 0) throw new RangeError("price must be non-negative");
  if (percent < 0 || percent > 100) throw new RangeError("percent must be in 0..100");
  const cents = Math.round(price * 100);                           // whole cents, held exactly
  return Math.floor((cents * (100 - percent) + 50) / 100) / 100;  // + 50 rounds a half cent up
}

interface Catalog { priceOf(item: string): number; }
interface Discounts { percentFor(item: string): number; }

class PriceService {
  catalog: Catalog;      // unit A: name -> base price
  discounts: Discounts;  // unit B: name -> percent off
  constructor(catalog: Catalog, discounts: Discounts) {
    this.catalog = catalog;
    this.discounts = discounts;
  }

  quote(item: string): number {
    const base = this.catalog.priceOf(item);
    const pct = this.discounts.percentFor(item);
    return applyDiscount(base, pct);
  }
}

// the real (object-backed) components
class MapCatalog implements Catalog {
  prices: Record<string, number>;
  constructor(prices: Record<string, number>) { this.prices = prices; }
  priceOf(item: string): number { return this.prices[item]; }
}
class MapDiscounts implements Discounts {
  percents: Record<string, number>;
  constructor(percents: Record<string, number>) { this.percents = percents; }
  percentFor(item: string): number {
    return Object.hasOwn(this.percents, item) ? this.percents[item] : 0;
  }
}

test("quote integrates catalog and discounts", () => {
  const catalog: Catalog = new MapCatalog({ mug: 12.0 });
  const discounts: Discounts = new MapDiscounts({ mug: 25 });
  const svc = new PriceService(catalog, discounts);
  assert.equal(svc.quote("mug"), 9.0);  // 12.0 * (1 - 0.25)
});
