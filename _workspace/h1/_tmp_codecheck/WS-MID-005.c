#include <stdio.h>
#define ADULT_PRICE 12000
#define TEEN_PRICE  9000

int calculate_total_price(int adults, int teens) {
    int total = (adults * ADULT_PRICE) + (teens * TEEN_PRICE) ;
    return total;
}

void print_title(int movie_choice) {
    switch (movie_choice) {
        case 1: printf("범죄도시5\n"); break;
        case 2: printf("슈퍼 마리오\n"); break;
        case 3 : printf("인사이드 아웃 3\n"); break;
    }
}

int main(void) {
    printf("%d\n", calculate_total_price(2, 3));
    print_title(2);
    return 0;
}