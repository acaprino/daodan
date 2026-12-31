package main

import (
	"encoding/json"
	"unsafe"

	"github.com/google/osv-scalibr/log"
)

// silent drops SCALIBR's messages, which quote the lines of a lockfile. A file it could not read is marked `failed`.
type silent struct{}

func (silent) Errorf(string, ...any) {}
func (silent) Error(...any)          {}
func (silent) Warnf(string, ...any)  {}
func (silent) Warn(...any)           {}
func (silent) Infof(string, ...any)  {}
func (silent) Info(...any)           {}
func (silent) Debugf(string, ...any) {}
func (silent) Debug(...any)          {}

func init() { log.SetLogger(silent{}) }

// The module is a library (`-buildmode=c-shared`): nothing calls main.
func main() {}

// The text the host writes and the answer it reads. Holding them here keeps the garbage collector away.
var question, reply []byte

//go:wasmexport ask
func ask(size uint32) unsafe.Pointer {
	question = make([]byte, size)
	return unsafe.Pointer(unsafe.SliceData(question))
}

// read answers the question, `{path: text}`, with the JSON of the lockfiles it read, and gives its size: 0 when there
// is no answer.
//
//go:wasmexport read
func read() uint32 {
	reply = nil
	var texts map[string]string
	if json.Unmarshal(question, &texts) != nil {
		return 0
	}
	files := make(map[string][]byte, len(texts))
	for path, text := range texts {
		files[path] = []byte(text)
	}
	if found, err := Read(files); err == nil {
		reply, _ = json.Marshal(found)
	}
	return uint32(len(reply))
}

//go:wasmexport answer
func answer() unsafe.Pointer { return unsafe.Pointer(unsafe.SliceData(reply)) }
