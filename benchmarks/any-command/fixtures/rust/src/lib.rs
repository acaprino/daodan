pub fn add(a: i64, b: i64) -> i64 {
    a + b
}

pub fn double(x: i64) -> i64 {
    add(x, x)
}

pub fn total(values: &[i64]) -> i64 {
    let mut sum = 0;
    for value in values {
        sum = add(sum, double(*value));
    }
    sum
}

pub struct Account {
    pub balance: i64,
}

impl Account {
    pub fn deposit(&mut self, amount: i64) -> i64 {
        self.balance = add(self.balance, amount);
        self.balance
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn doubles() {
        let got = double(2);
        assert_eq!(got, 4);
    }

    #[test]
    fn totals() {
        let got = total(&[1, 2]);
        assert_eq!(got, 6);
    }

    #[test]
    fn deposits() {
        let mut account = Account { balance: 1 };
        let got = account.deposit(2);
        assert_eq!(got, 3);
    }
}
