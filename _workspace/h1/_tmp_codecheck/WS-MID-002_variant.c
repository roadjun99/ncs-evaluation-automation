#include <stdio.h>

char determine_grade(float average) {
    char grade;
    if (average >= 90)       grade = 'A';
    else if (average>=80)      grade = 'B';
    else if (average >= 70)  grade = 'C';
    else                     grade = (char)'F' ;
    return grade;
}

int main(void) {
    printf("%c\n", determine_grade(85.5f));
    return 0;
}