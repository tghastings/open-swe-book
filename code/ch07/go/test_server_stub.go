// §7.5.2 Deploying Test Servers — a stub HTTP server that fails under /outage and
// otherwise answers with an empty schedule, asserting that the clinic client keeps an
// outage ("unavailable") apart from a day with no appointments.
package main

import (
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
)

var ErrUnavailable = errors.New("schedule unavailable")

// the stub: requests under /outage/ fail; the rest get 200 and an empty schedule
func stub(w http.ResponseWriter, r *http.Request) {
	if strings.HasPrefix(r.URL.Path, "/outage/") {
		http.Error(w, "boom", 500)
	}
}
func fetchAppointments(baseURL string) ([]byte, error) {
	resp, err := http.Get(baseURL + "/appointments")
	if err != nil {
		return nil, ErrUnavailable // no connection: unavailable, not a crash
	}
	defer resp.Body.Close() // release the connection on every path
	if resp.StatusCode >= 400 {
		return nil, ErrUnavailable // error status: unavailable too
	}
	return io.ReadAll(resp.Body) // an empty body: no appointments
}

func main() {
	srv := httptest.NewServer(http.HandlerFunc(stub))
	defer srv.Close()
	if _, err := fetchAppointments(srv.URL + "/outage"); !errors.Is(err, ErrUnavailable) {
		panic("a 500 should report the schedule as unavailable")
	}
	if body, err := fetchAppointments(srv.URL); err != nil || len(body) != 0 {
		panic("an empty 200 should yield an empty schedule")
	}
	fmt.Println("client kept an outage apart from an empty schedule")
}
