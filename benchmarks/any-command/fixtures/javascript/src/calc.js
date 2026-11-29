function add(a, b) {
  return a + b;
}

function double(x) {
  return add(x, x);
}

function total(values) {
  return values.map((value) => double(value)).reduce((sum, value) => add(sum, value), 0);
}

class Account {
  constructor(start) {
    this.balance = start;
  }

  deposit(amount) {
    this.balance = add(this.balance, amount);
    return this.balance;
  }
}

module.exports = { add, double, total, Account };
