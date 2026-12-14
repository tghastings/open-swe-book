// Chapter 6, §6.2.1 (The Modularity Principle) — information hiding.
// The same UserStore surface with two different secrets; the caller never changes.
// Run: node userstore_hiding.js
const fs = require("node:fs"), os = require("node:os"), path = require("node:path");
const assert = require("node:assert");

class FileUserStore {                   // the secret: one JSON file of all users
  constructor(path) { this.path = path; }
  find(id) {                            // undefined for an unknown id; own keys only,
    const users = this.load();          // so "constructor" from the prototype is no user
    return Object.hasOwn(users, id) ? users[id] : undefined;
  }
  save(record) {
    const users = { ...this.load(), [record.id]: record };
    fs.writeFileSync(this.path, JSON.stringify(users));
  }
  load() {
    if (!fs.existsSync(this.path)) return {};   // no file yet: no users yet
    return JSON.parse(fs.readFileSync(this.path, "utf8"));
  }
}

class MemoryUserStore {                        // the new secret: an in-memory table.
  constructor() { this.records = new Map(); }  // No interface to declare — any object
  find(id) { return this.records.get(id); }    // shaped like find/save will do.
  save(record) { this.records.set(record.id, record); }
}

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "userstore-"));
for (const store of [new FileUserStore(path.join(dir, "users.json")), new MemoryUserStore()]) {
  store.save({ id: "u7", name: "Kati" });        // the identical caller, untouched
  assert.strictEqual(store.find("u7").name, "Kati");
  assert.strictEqual(store.find("nobody"), undefined);
  assert.strictEqual(store.find("constructor"), undefined);   // no inherited keys
}

// Saved keys survive a reload, and empty stores report inherited names as absent.
assert.strictEqual(new FileUserStore(path.join(dir, "users.json")).find("u7").name, "Kati");
for (const empty of [new FileUserStore(path.join(dir, "none.json")), new MemoryUserStore()]) {
  for (const key of ["constructor", "__proto__", "toString", "hasOwnProperty"]) {
    assert.strictEqual(empty.find(key), undefined);
  }
}

fs.rmSync(dir, { recursive: true, force: true }); // cleanup
console.log("both versions satisfy the same caller: OK");
