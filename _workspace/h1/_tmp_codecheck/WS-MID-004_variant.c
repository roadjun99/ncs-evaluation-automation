#include <stdio.h>

void get_ticket_counts(int *adults, int *teens) {
    printf("인원수를 입력하세요.\n");
    do {
        printf("  - 어른 (명): ");
        scanf("%d", (adults));
        if ((*adults) < 0) {
            printf("  [에러] 인원수는 0 이상의 정수여야 합니다.\n");
        }
    } while ((*adults) < 0);

    do {
        printf("  - 청소년 (명): ");
        scanf("%d", teens);
        if (*teens < 0) {
            printf("  [에러] 인원수는 0 이상의 정수여야 합니다.\n");
        }
    } while (*teens < 0);
}