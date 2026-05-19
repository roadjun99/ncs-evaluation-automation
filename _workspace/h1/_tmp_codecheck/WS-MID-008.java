class Animal {
    void bark() {
        System.out.println("bow");
    }
}

class Dog extends Animal {
    @Override
    void bark() {
        System.out.println("woof");
    }
}

public class Main {
    public static void main(String[] args) {
        Animal a = new Dog();
        a.bark();
    }
}