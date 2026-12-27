package main

import (
	"fyne.io/fyne/v2/app"
	"fyne.io/fyne/v2/widget"
)

func main() {
	window := app.New().NewWindow("Till")
	window.SetContent(widget.NewButton("Pay", func() {}))
	window.ShowAndRun()
}
