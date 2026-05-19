public class Account {
    private int balance;

    public int getBalance() {
        return this.balance;
    }

    public void deposit(int amount) {
        if (amount > 0) {
            this.balance +=  amount;
        }
    }

    public static void main(String[] args) {
        Account a = new Account();
        a.deposit(1000);
        a.deposit(500);
        System.out.println(a.getBalance());
    }
}