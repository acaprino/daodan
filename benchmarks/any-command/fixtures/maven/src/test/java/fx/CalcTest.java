package fx;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class CalcTest {
    @Test
    void twice() {
        int got = Calc.twice(2);
        assertEquals(4, got);
    }

    @Test
    void total() {
        int got = Calc.total(new int[] {1, 2});
        assertEquals(6, got);
    }

    @Test
    void deposit() {
        Calc.Account account = new Calc.Account(1);
        int got = account.deposit(2);
        assertEquals(3, got);
    }
}
