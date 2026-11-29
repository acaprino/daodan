const test = require("node:test");
const assert = require("node:assert");
const { Account, double, total } = require("../src/calc");

test("double", () => {
  assert.strictEqual(double(2), 4);
});

test("total", () => {
  assert.strictEqual(total([1, 2]), 6);
});

test("account", () => {
  const account = new Account(1);
  assert.strictEqual(account.deposit(2), 3);
});
