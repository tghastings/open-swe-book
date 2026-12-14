// Chapter 6, §6.2.1 (The Modularity Principle) — information hiding.
// The same Store interface with two different secrets; the caller never changes.
// Run: node --experimental-strip-types store.ts
import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import * as assert from "node:assert";

interface User { id: string; name: string; }
interface Store {                         // the promise, spelled out as a type
  find(id: string): User | undefined;     // undefined for an unknown id
  save(record: User): void;
}
class FileUserStore implements Store {    // the secret: one JSON file of all users
  private path: string;
  constructor(path: string) { this.path = path; }
  find(id: string) {                      // own keys only, so "constructor" from the
    const users = this.load();            // prototype is no user
    return Object.hasOwn(users, id) ? users[id] : undefined;
  }
  save(record: User) {
    fs.writeFileSync(this.path, JSON.stringify({ ...this.load(), [record.id]: record }));
  }
  private load(): Record<string, User> {  // no file yet: no users yet
    return fs.existsSync(this.path) ? JSON.parse(fs.readFileSync(this.path, "utf8")) : {};
  }
}

class MemoryUserStore implements Store {  // the new secret: an in-memory table,
  private records = new Map<string, User>();   // now behind the same Store type
  find(id: string) { return this.records.get(id); }
  save(record: User) { this.records.set(record.id, record); }
}

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "userstore-"));
for (const store of [new FileUserStore(path.join(dir, "users.json")), new MemoryUserStore()]) {
  store.save({ id: "u7", name: "Kati" });        // the identical caller, untouched
  assert.strictEqual(store.find("u7")!.name, "Kati");
  assert.strictEqual(store.find("nobody"), undefined);
  assert.strictEqual(store.find("constructor"), undefined);   // no inherited keys
}

// Saved keys survive a reload, and empty stores report inherited names as absent.
assert.strictEqual(new FileUserStore(path.join(dir, "users.json")).find("u7")!.name, "Kati");
for (const empty of [new FileUserStore(path.join(dir, "none.json")), new MemoryUserStore()]) {
  for (const key of ["constructor", "__proto__", "toString", "hasOwnProperty"]) {
    assert.strictEqual(empty.find(key), undefined);
  }
}

fs.rmSync(dir, { recursive: true, force: true }); // cleanup
console.log("both versions satisfy the same caller: OK");
