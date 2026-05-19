public class Student {
    String name;
    int studentId;

    public void introduce() {
        System.out.println("안녕하세요, 제 이름은 " + this.name + "이고, 학번은 " + this.studentId + "입니다.");
    }

    public static void main(String[] args) {
        Student student1 = new Student() ;
        student1.name = "김철수";
        student1.studentId = 2024001;
        student1.introduce();
    }
}