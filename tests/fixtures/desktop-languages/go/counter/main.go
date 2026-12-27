package main

import (
	"os"

	"gioui.org/app"
	"gioui.org/op"
)

func main() {
	go func() {
		window := new(app.Window)
		window.Option(app.Title("Counter"))
		var ops op.Ops
		for {
			switch event := window.Event().(type) {
			case app.DestroyEvent:
				os.Exit(0)
			case app.FrameEvent:
				event.Frame(app.NewContext(&ops, event).Ops)
			}
		}
	}()
	app.Main()
}
