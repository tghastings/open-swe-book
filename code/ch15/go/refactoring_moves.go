// §15.3 Refactoring Under Green Tests — two moves on one function:
// Replace Magic Literal, then Replace Nested Conditional with Guard Clauses.
// The same suite runs green before, between, and after the moves.
// Run: go test (refactoring_moves_test.go exercises this file)
package maintenance

type Patient struct{ ID string }
type Slot struct{ Open bool }

// before: magic number, three-deep nesting
func canBook(patient *Patient, slot Slot, bookedToday int) bool {
	if patient != nil {
		if slot.Open {
			if bookedToday < 8 {
				return true
			} else {
				return false
			}
		} else {
			return false
		}
	} else {
		return false
	}
}

// move 1: Replace Magic Literal
const maxDailyBookings = 8

func canBookM1(patient *Patient, slot Slot, bookedToday int) bool {
	if patient != nil {
		if slot.Open {
			if bookedToday < maxDailyBookings {
				return true
			} else {
				return false
			}
		} else {
			return false
		}
	} else {
		return false
	}
}

// move 2: Replace Nested Conditional with Guard Clauses
func canBookM2(patient *Patient, slot Slot, bookedToday int) bool {
	if patient == nil {
		return false
	}
	if !slot.Open {
		return false
	}
	return bookedToday < maxDailyBookings
}
