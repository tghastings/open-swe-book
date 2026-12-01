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
  find(id: string) { return this.load()[id]; }
  save(record: User) {
    fs.writeFileSync(this.path, JSON.stringify({ ...this.load(), [record.id]: record }));
  }
  private load(): Record<string, User> {  // no file yet: no users yet
    return fs.existsSync(this.path) ? JSON.parse(fs.readFileSync(this.path, "utf8")) : {};
  }
}

class MemoryUserStore implements Store {  // the new secret: an in-memory table,
  private records: Record<string, User> = {};   // now behind the same Store type
  find(id: string) { return this.records[id]; }
  save(record: User) { this.records[record.id] = record; }
}

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "userstore-"));
for (const store of [new FileUserStore(path.join(dir, "users.json")), new MemoryUserStore()]) {
  store.save({ id: "u7", name: "Kati" });        // the identical caller, untouched
  assert.strictEqual(store.find("u7")!.name, "Kati");
  assert.strictEqual(store.find("nobody"), undefined);
}

fs.rmSync(dir, { recursive: true, force: true }); // cleanup
console.log("both versions satisfy the same caller: OK");
