// Chapter 15, exercise 2 (§15.2) — the inherited, undocumented norm_code, Go variant.
// A nil *string plays Python's None; the ValueError becomes an error return.
// Length counts characters (runes), as every tab does; a bare len(t) would count
// bytes and split non-ASCII codes mid-character.
// Run: go test (norm_code_test.go exercises this file)
package maintenance

import (
	"fmt"
	"strings"
	"unicode"
)

func normCode(s *string, strict bool) (*string, error) {
	if s == nil {
		if strict {
			return nil, nil
		}
		return new(string), nil // ""
	}
	t := strings.ReplaceAll(strings.ToUpper(strings.TrimSpace(*s)), "-", "")
	if r := []rune(t); len(r) > 8 { // count characters, not bytes
		t = string(r[:8])
	}
	if strict && !isAlnum(t) {
		return nil, fmt.Errorf("invalid code: %q", t)
	}
	return &t, nil
}

func isAlnum(s string) bool { // Python's isalnum: nonempty, all letters/numbers
	for _, r := range s {
		if !unicode.IsLetter(r) && !unicode.IsNumber(r) {
			return false
		}
	}
	return s != ""
}
