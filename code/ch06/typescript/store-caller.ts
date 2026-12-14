// Chapter 6, §6.2.1 — the caller depends only on the promise (find, save), including
// what find returns for an unknown id. (store.ts runs it against both stores.)
import * as assert from "node:assert";

interface User { id: string; name: string; }
interface Store {                         // the promise, spelled out as a type
  find(id: string): User | undefined;     // undefined for an unknown id
  save(record: User): void;
}

class MemoryUserStore implements Store {
  private records = new Map<string, User>();
  find(id: string) { return this.records.get(id); }
  save(record: User) { this.records.set(record.id, record); }
}

const store: Store = new MemoryUserStore();
store.save({ id: "u7", name: "Kati" });
assert.strictEqual(store.find("u7")!.name, "Kati");
assert.strictEqual(store.find("nobody"), undefined);
assert.strictEqual(store.find("constructor"), undefined);   // no inherited keys
console.log("ok");
