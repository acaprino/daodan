package calc

func Add(a, b int) int { return a + b }

func Double(x int) int { return Add(x, x) }

func Total(values []int) int {
	sum := 0
	for _, value := range values {
		sum = Add(sum, Double(value))
	}
	return sum
}

type Account struct{ Balance int }

func (a *Account) Deposit(amount int) int {
	a.Balance = Add(a.Balance, amount)
	return a.Balance
}
