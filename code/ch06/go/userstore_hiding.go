// Chapter 6, §6.2.1 (The Modularity Principle) — information hiding.
// The same UserStore interface with two different secrets; the caller never changes.
// Run: go run userstore_hiding.go
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"log"
	"os"
	"path/filepath"
)

var ErrNotFound = errors.New("no such user")

type User struct{ ID, Name string }
type UserStore interface { // the promise, spelled out as a type
	Find(id string) (User, error) // ErrNotFound for an unknown id
	Save(record User) error
}

type FileStore struct{ path string } // the secret: one JSON file of all users
func (s FileStore) Find(id string) (User, error) {
	users, err := s.load()
	if err != nil {
		return User{}, err
	}
	u, ok := users[id]
	if !ok {
		return User{}, ErrNotFound
	}
	return u, nil
}
func (s FileStore) Save(record User) error {
	users, err := s.load()
	if err != nil {
		return err
	}
	users[record.ID] = record
	data, err := json.Marshal(users)
	if err != nil {
		return err
	}
	return os.WriteFile(s.path, data, 0o600)
}
func (s FileStore) load() (map[string]User, error) {
	users := map[string]User{}
	data, err := os.ReadFile(s.path)
	if errors.Is(err, fs.ErrNotExist) {
		return users, nil // no file yet: no users yet
	}
	if err != nil {
		return nil, err
	}
	return users, json.Unmarshal(data, &users)
}

// MemStore never says "implements UserStore" — Go interfaces are satisfied implicitly.
type MemStore map[string]User // the new secret: an in-memory table
func (s MemStore) Find(id string) (User, error) {
	u, ok := s[id]
	if !ok {
		return User{}, ErrNotFound
	}
	return u, nil
}
func (s MemStore) Save(record User) error {
	s[record.ID] = record
	return nil
}

func main() {
	dir, err := os.MkdirTemp("", "userstore")
	if err != nil {
		log.Fatal(err)
	}
	defer os.RemoveAll(dir) // cleanup

	for _, store := range []UserStore{FileStore{filepath.Join(dir, "users.json")}, MemStore{}} {
		if err := store.Save(User{ID: "u7", Name: "Kati"}); err != nil { // the identical caller
			log.Fatal(err)
		}
		u, err := store.Find("u7")
		if err != nil {
			log.Fatal(err)
		}
		fmt.Println(u.Name) // Kati
		if _, err := store.Find("nobody"); !errors.Is(err, ErrNotFound) {
			log.Fatal("unknown id should report ErrNotFound")
		}
	}
	fmt.Println("both versions satisfy the same caller: OK")
}
