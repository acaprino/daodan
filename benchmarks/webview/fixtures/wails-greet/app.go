package main

import (
	"context"
	"fmt"
)

// App is the struct the page's bindings reach (`window.go.main.App`).
type App struct {
	ctx context.Context
}

func NewApp() *App {
	return &App{}
}

func (a *App) startup(ctx context.Context) {
	a.ctx = ctx
}

// Greet is the Go function the page's button reaches: what a click must start.
func (a *App) Greet(name string) string {
	return fmt.Sprintf("Hello, %s! You've been greeted from Go!", name)
}
