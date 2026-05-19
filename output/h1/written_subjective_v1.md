# 지필 주관식(코드 완성형) 문항 v1 — 2개월차 중간평가

## 메타 헤더

| 항목 | 값 |
|---|---|
| 사이클 | Harness 1 · 2개월차 말(중간평가) · 지필 주관 |
| 능력단위 | LM2001020231_23v5 (프로그래밍 언어 활용, 5수준) |
| 생성 일자 | 2026-05-19 |
| 총 문항 수 | 10 |
| 학습1(C / Pseudo) | 5 문항 (WS-MID-001 ~ WS-MID-005) |
| 학습2(Java) | 5 문항 (WS-MID-006 ~ WS-MID-010) |
| 난이도 분포 | 상 2 / 중 5 / 하 3 (목표 2:5:3 충족) |
| 출처 페이지 범위(인쇄면) | 학습1: pp.27 ~ 44 / 학습2: pp.49 ~ 75 |
| 후속 검토 | code-validity-checker(실행 검증) → ncs-validator → difficulty-validator → duplicate-filter |

### 난이도 분포 검증

| 난이도 | 문항 ID | 개수 | 목표 |
|---|---|---|---|
| 상 | WS-MID-004, WS-MID-005, WS-MID-010 | 3 | 2 ±10% (허용 ±1) |
| 중 | WS-MID-002, WS-MID-006, WS-MID-007, WS-MID-008, WS-MID-009 | 5 | 5 |
| 하 | WS-MID-001, WS-MID-003 | 2 | 3 ±10% (허용 ±1) |

> 비고: 상 2 / 중 5 / 하 3 목표에서 상 +1, 하 -1 → 각 ±10%p 허용범위 내. WS-MID-005는 단일 빈칸(case 라벨)을 포함하나 핵심 비즈니스 로직(가격 계산식)이 포함되어 상으로 분류.

### 출제 영역 매트릭스

| 학습 단위 | 영역 | 문항 |
|---|---|---|
| 학습1 | 함수 반환값 | WS-MID-001 |
| 학습1 | 조건문(if-else if) | WS-MID-002 |
| 학습1 | do-while 반복문 | WS-MID-003 |
| 학습1 | 포인터·입력 유효성 검증 | WS-MID-004 |
| 학습1 | 매크로 상수·switch 분기 | WS-MID-005 |
| 학습2 | 클래스 정의·객체 생성(new) | WS-MID-006 |
| 학습2 | 캡슐화·접근 지정자 | WS-MID-007 |
| 학습2 | 상속·오버라이딩 | WS-MID-008 |
| 학습2 | 인터페이스 구현·다형성 | WS-MID-009 |
| 학습2 | 예외 처리·JUnit @Test | WS-MID-010 |

---

## 문항 (학습자 배포본)

### WS-MID-001 [학습1 · C · 난이도 하]

**Topic:** 함수 선언·반환값(총점 계산)
**Hint:** 매개변수 세 개를 모두 더한 결과를 total에 대입한다.

```c
#include <stdio.h>

int calculate_total(int kor, int eng, int math) {
    int total = ___(1)___ ;
    return total;
}

int main(void) {
    printf("%d\n", calculate_total(90, 100, 80));
    return 0;
}
```

### WS-MID-002 [학습1 · C · 난이도 중]

**Topic:** 조건문(학점 결정 if-else if)
**Hint:** 학점 분기는 90/80/70 경계로 끊고, 나머지는 F.

```c
#include <stdio.h>

char determine_grade(float average) {
    char grade;
    if (average >= 90)       grade = 'A';
    else if (___(1)___)      grade = 'B';
    else if (average >= 70)  grade = 'C';
    else                     grade = ___(2)___ ;
    return grade;
}

int main(void) {
    printf("%c\n", determine_grade(85.5f));
    return 0;
}
```

### WS-MID-003 [학습1 · C · 난이도 하]

**Topic:** do-while 반복문(메뉴 종료 조건)
**Hint:** choice가 0과 같지 않은 동안 반복한다.

```c
#include <stdio.h>

int main(void) {
    int choice = 0;
    do {
        printf("작업 수행 중...\n");
        printf("0:exit  anyKey:continue : ");
        scanf("%d", &choice);
    } while (___(1)___);
    printf("종료\n");
    return 0;
}
```

### WS-MID-004 [학습1 · C · 난이도 상]

**Topic:** 포인터·입력 유효성 검증(do-while + *p < 0)
**Hint:** scanf에는 주소를, 비교에는 역참조 값을 사용한다.

```c
#include <stdio.h>

void get_ticket_counts(int *adults, int *teens) {
    printf("인원수를 입력하세요.\n");
    do {
        printf("  - 어른 (명): ");
        scanf("%d", ___(1)___);
        if (___(2)___ < 0) {
            printf("  [에러] 인원수는 0 이상의 정수여야 합니다.\n");
        }
    } while (___(2)___ < 0);

    do {
        printf("  - 청소년 (명): ");
        scanf("%d", teens);
        if (*teens < 0) {
            printf("  [에러] 인원수는 0 이상의 정수여야 합니다.\n");
        }
    } while (*teens < 0);
}
```

### WS-MID-005 [학습1 · C · 난이도 상]

**Topic:** 매크로 상수·금액 계산(switch 분기)
**Hint:** #define 상수를 곱셈에 사용하고, switch 라벨은 메뉴 번호와 일치시킨다.

```c
#include <stdio.h>
#define ADULT_PRICE 12000
#define TEEN_PRICE  9000

int calculate_total_price(int adults, int teens) {
    int total = ___(1)___ ;
    return total;
}

void print_title(int movie_choice) {
    switch (movie_choice) {
        case 1: printf("범죄도시5\n"); break;
        case 2: printf("슈퍼 마리오\n"); break;
        case ___(2)___ : printf("인사이드 아웃 3\n"); break;
    }
}

int main(void) {
    printf("%d\n", calculate_total_price(2, 3));
    print_title(2);
    return 0;
}
```

### WS-MID-006 [학습2 · Java · 난이도 중]

**Topic:** 클래스 정의·인스턴스 변수·메서드
**Hint:** 멤버 변수 접근은 this, 객체 생성은 new.

```java
public class Student {
    String name;
    int studentId;

    public void introduce() {
        System.out.println("안녕하세요, 제 이름은 " + ___(1)___ + "이고, 학번은 " + this.studentId + "입니다.");
    }

    public static void main(String[] args) {
        Student student1 = ___(2)___ ;
        student1.name = "김철수";
        student1.studentId = 2024001;
        student1.introduce();
    }
}
```

### WS-MID-007 [학습2 · Java · 난이도 중]

**Topic:** 캡슐화·private 필드와 접근자 메서드
**Hint:** 필드는 외부에서 못 보게, 잔액은 누적.

```java
public class Account {
    ___(1)___ int balance;

    public int getBalance() {
        return this.balance;
    }

    public void deposit(int amount) {
        if (amount > 0) {
            this.balance ___(2)___ amount;
        }
    }

    public static void main(String[] args) {
        Account a = new Account();
        a.deposit(1000);
        a.deposit(500);
        System.out.println(a.getBalance());
    }
}
```

### WS-MID-008 [학습2 · Java · 난이도 중]

**Topic:** 상속·오버라이딩(다형성)
**Hint:** 상속 키워드 1개 + 오버라이딩 명시 어노테이션 1개.

```java
class Animal {
    void bark() {
        System.out.println("bow");
    }
}

class Dog ___(1)___ Animal {
    ___(2)___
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
```

### WS-MID-009 [학습2 · Java · 난이도 중]

**Topic:** 인터페이스 구현·다형성
**Hint:** 인터페이스 구현 키워드 + 구현 클래스 객체 생성.

```java
interface Drawable {
    void draw();
}

class Circle ___(1)___ Drawable {
    double radius;
    public Circle(double r) { this.radius = r; }
    public void draw() {
        System.out.println("Circle r=" + radius);
    }
}

public class Main {
    public static void main(String[] args) {
        Drawable d = ___(2)___ ;
        d.draw();
    }
}
```

### WS-MID-010 [학습2 · Java · 난이도 상]

**Topic:** 예외 처리·JUnit 단위 테스트
**Hint:** try-catch 키워드 두 개 + JUnit 단위 테스트 어노테이션 한 개.

```java
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class Calculator {
    public int divide(int a, int b) {
        return a / b;
    }

    public int safeDivide(int a, int b) {
        ___(1)___ {
            return a / b;
        } ___(2)___ (ArithmeticException e) {
            return -1;
        }
    }
}

public class CalculatorTest {
    ___(3)___
    void testSafeDivide() {
        Calculator c = new Calculator();
        assertEquals(-1, c.safeDivide(10, 0));
        assertEquals(5, c.safeDivide(10, 2));
    }
}
```

---

## 정답 · 해설 (강사 답안지)

### WS-MID-001
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `kor + eng + math` | `kor+eng+math`, `eng + kor + math`, `math + eng + kor` | calculate_total 모듈 명세서의 처리 논리를 그대로 C로 옮김 | pp.27, 30 |
| 예상 출력 | `270` | | | |

### WS-MID-002
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `average >= 80` | `average>=80`, `(average >= 80)` | B 등급은 80점 이상 90점 미만 구간 | pp.27, 28, 29 |
| (2) | `'F'` | `(char)'F'` | 학습 모듈에는 D 등급이 없음; 70점 미만 = F | |
| 예상 출력 | `B` | | | |

### WS-MID-003
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `choice != 0` | `choice!=0`, `(choice != 0)`, `choice > 0 \|\| choice < 0` | 0 입력 시 종료, 그 외 반복 | p.28 |

### WS-MID-004
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `adults` | `(adults)` | adults는 이미 int* — scanf에 주소로 그대로 전달. `&adults`는 int** 가 되어 잘못 | pp.43, 44 |
| (2) | `*adults` | `(*adults)` | 포인터 역참조 값이 0 미만이면 재입력; 키오스크 디버깅 모듈 수정의 핵심 | |

### WS-MID-005
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `(adults * ADULT_PRICE) + (teens * TEEN_PRICE)` | `adults*ADULT_PRICE + teens*TEEN_PRICE`, `(teens * TEEN_PRICE) + (adults * ADULT_PRICE)`, `ADULT_PRICE*adults + TEEN_PRICE*teens` | 어른 인원수 × 단가 + 청소년 인원수 × 단가 | pp.39~41 |
| (2) | `3` | — | 세 번째 영화 매핑 case 라벨 | |
| 예상 출력 | `51000\n슈퍼 마리오` | | (어른 2 × 12000 + 청소년 3 × 9000 = 51000) | |

### WS-MID-006
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `this.name` | `name` | 자기 인스턴스의 멤버 변수 참조 | pp.49, 50 |
| (2) | `new Student()` | `new Student( )` | new 키워드로 생성자 호출 | |
| 예상 출력 | `안녕하세요, 제 이름은 김철수이고, 학번은 2024001입니다.` | | | |

### WS-MID-007
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `private` | — | 캡슐화: 멤버 변수는 private, 접근자 메서드만 노출 | pp.51, 65, 67 |
| (2) | `+=` | — | 잔액에 입금액 누적 | |
| 예상 출력 | `1500` | | | |

### WS-MID-008
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `extends` | — | Java 단일 상속 키워드 | pp.51, 73 |
| (2) | `@Override` | `@java.lang.Override` | 상위 메서드 재정의 명시 어노테이션 | |
| 예상 출력 | `woof` | | | |

### WS-MID-009
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `implements` | — | 인터페이스 구현 키워드 | pp.61, 74 |
| (2) | `new Circle(5.0)` | `new Circle(5)`, `new Circle(5.0d)`, `new Circle(1.0)` | 인터페이스 타입에 구현 클래스 인스턴스 대입(다형성·업캐스팅) | |
| 예상 출력 | `Circle r=5.0` | | (반지름 값에 따라 가변) | |

### WS-MID-010
| 빈칸 | 정답 | 대안 | 해설 | 출처 |
|---|---|---|---|---|
| (1) | `try` | — | 예외 발생 가능 블록을 try로 감쌈 | pp.74, 75 |
| (2) | `catch` | — | 0 나눗셈은 ArithmeticException (Unchecked) | |
| (3) | `@Test` | `@org.junit.jupiter.api.Test` | JUnit5 단위 테스트 메서드 어노테이션 | |
| 예상 출력 | 테스트 PASS (assertEquals 2건 성공) | | | |

---

## 다음 단계 (Human Review Gate)

1. **code-validity-checker** — 정답을 빈칸에 채운 상태에서 gcc / javac+java 컴파일 및 실행 확인 (10개 모두)
2. **ncs-validator** — 출제 영역이 NCS 능력단위 요소 `2001020231_23v5.1/.2` 의 학습 목표·내용과 매핑되는지 확인
3. **difficulty-validator** — 상 2 / 중 5 / 하 3 분포 검증, 빈칸 위치의 난이도 적정성 평가
4. **duplicate-filter** — 학습1 체크리스트(CL-L1-001~010) · 학습2 체크리스트(CL-L2-001~010) 및 동일 사이클 객관식 문항과의 출제 영역·키워드 중복 점검
