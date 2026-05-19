interface Drawable {
    void draw();
}

class Circle implements Drawable {
    double radius;
    public Circle(double r) { this.radius = r; }
    public void draw() {
        System.out.println("Circle r=" + radius);
    }
}

public class Main {
    public static void main(String[] args) {
        Drawable d = new Circle(5.0) ;
        d.draw();
    }
}