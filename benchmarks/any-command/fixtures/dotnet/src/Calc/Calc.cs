namespace Calc;

public static class Numbers
{
    public static int Add(int a, int b) => a + b;

    public static int Twice(int x) => Add(x, x);

    public static int Total(int[] values)
    {
        var sum = 0;
        foreach (var value in values) sum = Add(sum, Twice(value));
        return sum;
    }
}

public class Account
{
    public Account(int start) => Balance = start;

    public int Balance { get; private set; }

    public int Deposit(int amount)
    {
        Balance = Numbers.Add(Balance, amount);
        return Balance;
    }
}
