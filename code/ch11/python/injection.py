# Chapter 11, §11.2.2 A05: Injection — the unsafe and parameterized lookups, run
# against a real (in-memory) SQLite database with two synthetic patients.
import sqlite3


def find_unsafe(db, name):
    query = "SELECT * FROM appointments WHERE patient_name = '" + name + "'"
    return db.execute(query).fetchall()  # A05:2025 Injection


def find_safe(db, name):
    query = "SELECT * FROM appointments WHERE patient_name = ?"
    return db.execute(query, (name,)).fetchall()


db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE appointments (patient_name TEXT, starts_at TEXT)")
db.executemany("INSERT INTO appointments VALUES (?, ?)",
               [("Ada Park", "2026-09-01T09:00"), ("Sam O'Brien", "2026-09-01T09:30")])

# An ordinary lookup works either way.
assert len(find_unsafe(db, "Ada Park")) == 1
assert len(find_safe(db, "Ada Park")) == 1

# The injected condition is true for every row: the unsafe query leaks the whole table,
# while the bound value is just a name that matches nobody.
attack = "' OR '1'='1"
assert len(find_unsafe(db, attack)) == 2
assert find_safe(db, attack) == []

# An honest apostrophe breaks the unsafe query and works with binding.
try:
    find_unsafe(db, "Sam O'Brien")
    raise AssertionError("expected a syntax error")
except sqlite3.OperationalError:
    pass
assert len(find_safe(db, "Sam O'Brien")) == 1

# The classic stacked DROP TABLE payload does not run through sqlite3's execute(),
# which accepts one statement per call; the table survives.
try:
    find_unsafe(db, "x'; DROP TABLE appointments; --")
    raise AssertionError("expected a refusal")
except (sqlite3.ProgrammingError, sqlite3.OperationalError):
    pass
assert len(find_safe(db, "Ada Park")) == 1

print("ok")
