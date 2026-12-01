// Chapter 6, §6.2.1 — the caller depends only on the promise (find, save), including
// what find returns for an unknown id. (store.ts runs it against both stores.)
import * as assert from "node:assert";

interface User { id: string; name: string; }
interface Store {                         // the promise, spelled out as a type
  find(id: string): User | undefined;     // undefined for an unknown id
  save(record: User): void;
}

class MemoryUserStore implements Store {
  private records: Record<string, User> = {};
  find(id: string) { return this.records[id]; }
  save(record: User) { this.records[record.id] = record; }
}

const store: Store = new MemoryUserStore();
store.save({ id: "u7", name: "Kati" });
assert.strictEqual(store.find("u7")!.name, "Kati");
assert.strictEqual(store.find("nobody"), undefined);
console.log("ok");
