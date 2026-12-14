// Chapter 6, §6.2.1 — the second listing on its own: the secret changes to an in-memory
// table behind the same Store type. (store.ts runs both stores through one caller.)
interface User { id: string; name: string; }
interface Store { find(id: string): User | undefined; save(record: User): void; }

class MemoryUserStore implements Store {  // the new secret: an in-memory table,
  private records = new Map<string, User>();   // now behind the same Store type
  find(id: string) { return this.records.get(id); }
  save(record: User) { this.records.set(record.id, record); }
}

const store: Store = new MemoryUserStore();
store.save({ id: "u7", name: "Kati" });
if (store.find("u7")!.name !== "Kati") throw new Error("mismatch");
if (store.find("constructor") !== undefined) throw new Error("inherited key");
console.log(store.find("u7")!.name);
