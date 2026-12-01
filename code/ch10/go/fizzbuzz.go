// Ch. 10 exercises — fizzbuzz, the subject of the draw-a-CFG exercise.
package discount

import "strconv"

func fizzbuzz(n int) string {
	if n%15 == 0 {
		return "FizzBuzz"
	} else if n%3 == 0 {
		return "Fizz"
	} else if n%5 == 0 {
		return "Buzz"
	} else {
		return strconv.Itoa(n)
	}
}
