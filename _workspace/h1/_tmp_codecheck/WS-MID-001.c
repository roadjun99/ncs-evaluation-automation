#include <stdio.h>

int calculate_total(int kor, int eng, int math) {
    int total = kor + eng + math ;
    return total;
}

int main(void) {
    printf("%d\n", calculate_total(90, 100, 80));
    return 0;
}