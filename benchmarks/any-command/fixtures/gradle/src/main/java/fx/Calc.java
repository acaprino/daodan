package fx;

public class Calc {
    public static int add(int a, int b) {
        return a + b;
    }

    public static int twice(int x) {
        return add(x, x);
    }

    public static int total(int[] values) {
        int sum = 0;
        for (int value : values) {
            sum = add(sum, twice(value));
        }
        return sum;
    }

    public static class Account {
        private int balance;

        public Account(int start) {
            balance = start;
        }

        public int deposit(int amount) {
            balance = add(balance, amount);
            return balance;
        }
    }
}
