#include <stdio.h>

int main(void) {
    int choice = 0;
    do {
        printf("작업 수행 중...\n");
        printf("0:exit  anyKey:continue : ");
        scanf("%d", &choice);
    } while (choice != 0);
    printf("종료\n");
    return 0;
}