package calc

import "testing"

func TestDouble(t *testing.T) {
	if got := Double(2); got != 4 {
		t.Fatal(got)
	}
}

func TestTotal(t *testing.T) {
	if got := Total([]int{1, 2}); got != 6 {
		t.Fatal(got)
	}
}

func TestAccount(t *testing.T) {
	account := &Account{Balance: 1}
	if got := account.Deposit(2); got != 3 {
		t.Fatal(got)
	}
}
