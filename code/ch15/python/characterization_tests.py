# §15.2 Characterization Tests — probe, promote the observed value, probe an edge.
# The book's step-1 probe asserts the deliberately wrong "XXX" and fails under pytest with:
#   AssertionError: assert 'E10' == 'XXX'
# Here the probe is wrapped in try/except so the suite stays green.
# Runs standalone: python3 characterization_tests.py

def legacy_fee_code(visit_type):                    # inherited: no docs, no tests
  return {"exam": "E10", "lab": "L20", "vaccine": "V30"}.get(visit_type, "E10")

def test_probe_fails_as_intended():                 # the book shows the raw probe failing
  try:
    assert legacy_fee_code("phone") == "XXX"        # deliberately wrong
  except AssertionError:
    return
  raise RuntimeError("probe unexpectedly passed")

def test_unknown_type_bills_as_exam():              # observed value, promoted
  assert legacy_fee_code("phone") == "E10"

def test_empty_type_bills_as_exam():                # edge probe: pinned, bug or not
  assert legacy_fee_code("") == "E10"

if __name__ == "__main__":
  test_probe_fails_as_intended()
  print("probe failed as intended; observed value:", legacy_fee_code("phone"))
  test_unknown_type_bills_as_exam()
  test_empty_type_bills_as_exam()
  print("2 promoted characterization tests pass")
