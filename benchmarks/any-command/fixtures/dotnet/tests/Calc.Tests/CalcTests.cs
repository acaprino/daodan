using Microsoft.VisualStudio.TestTools.UnitTesting;
using Calc;

namespace Calc.Tests;

[TestClass]
public class CalcTests
{
    [TestMethod]
    public void Twice()
    {
        var got = Numbers.Twice(2);
        Assert.AreEqual(4, got);
    }

    [TestMethod]
    public void Total()
    {
        var got = Numbers.Total(new[] { 1, 2 });
        Assert.AreEqual(6, got);
    }

    [TestMethod]
    public void Deposit()
    {
        var account = new Account(1);
        var got = account.Deposit(2);
        Assert.AreEqual(3, got);
    }
}
