//go:build !wasip1

package main

import (
	"encoding/json"
	"os"

	"github.com/google/osv-scalibr/log"
)

type quiet struct{}

func (quiet) Errorf(string, ...any) {}
func (quiet) Error(...any)          {}
func (quiet) Warnf(string, ...any)  {}
func (quiet) Warn(...any)           {}
func (quiet) Infof(string, ...any)  {}
func (quiet) Info(...any)           {}
func (quiet) Debugf(string, ...any) {}
func (quiet) Debug(...any)          {}

// The probe's native side: [[path, text], ...] on stdin, one answer for each on stdout.
func main() {
	log.SetLogger(quiet{})
	var files [][2]string
	if err := json.NewDecoder(os.Stdin).Decode(&files); err != nil {
		panic(err)
	}
	answers := []any{}
	for _, file := range files {
		found, err := Read(map[string][]byte{file[0]: []byte(file[1])})
		if err != nil {
			panic(err)
		}
		answers = append(answers, found)
	}
	_ = json.NewEncoder(os.Stdout).Encode(answers)
}
