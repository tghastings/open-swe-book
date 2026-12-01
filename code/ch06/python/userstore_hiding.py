# Chapter 6, §6.2.1 (The Modularity Principle) — information hiding.
# The same UserStore surface with two different secrets; the caller never changes.
# Run: python3 userstore_hiding.py
import json, os, tempfile


class FileUserStore:
  def __init__(self, path):
    self._path = path                     # the secret: one JSON file of all users

  def find(self, id):
    return self._load().get(id)           # None for an unknown id

  def save(self, record):
    users = self._load()
    users[record["id"]] = record
    with open(self._path, "w") as f:
      json.dump(users, f)

  def _load(self):
    if not os.path.exists(self._path):    # no file yet: no users yet
      return {}
    with open(self._path) as f:
      return json.load(f)


class MemoryUserStore:
  def __init__(self):
    self._records = {}                    # the new secret: an in-memory table

  def find(self, id):
    return self._records.get(id)

  def save(self, record):
    self._records[record["id"]] = record


with tempfile.TemporaryDirectory() as d:  # removed afterward
  for store in [FileUserStore(os.path.join(d, "users.json")), MemoryUserStore()]:
    store.save({"id": "u7", "name": "Kati"})   # the identical caller, untouched
    assert store.find("u7")["name"] == "Kati"
    assert store.find("nobody") is None

print("both versions satisfy the same caller: OK")
