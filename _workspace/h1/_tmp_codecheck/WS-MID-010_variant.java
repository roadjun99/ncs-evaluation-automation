import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class Calculator {
    public int divide(int a, int b) {
        return a / b;
    }

    public int safeDivide(int a, int b) {
        try {
            return a / b;
        } catch (ArithmeticException e) {
            return -1;
        }
    }
}

public class CalculatorTest {
    @org.junit.jupiter.api.Test
    void testSafeDivide() {
        Calculator c = new Calculator();
        assertEquals(-1, c.safeDivide(10, 0));
        assertEquals(5, c.safeDivide(10, 2));
    }
}