/* Orphane HIL : le controleur compile (controller.c du paquet verifie) tourne sur la carte ;
 * l'environnement tourne sur l'ordinateur, relie par la liaison serie du ST-Link (USART2, PA2/PA3, 115200 8N1, horloge HSI 16 MHz).
 * Protocole (octets) :  'I' -> "ORPHANE-HIL1" + N_STATES + N_OBS      ;  'R' -> 'K' (etat remis a l'initial)
 *                       'S', obs -> cmd, etat, cycles(u32 LE)  [cycles DWT autour de l'appel step uniquement]
 * Les adresses de registres viennent de ma connaissance de la famille STM32F4 : NON verifiees sur carte. */
#include <stdint.h>
#include CONTROLLER_C
#define REG(a) (*(volatile uint32_t *)(a))
#define RCC_AHB1ENR REG(0x40023830u)
#define RCC_APB1ENR REG(0x40023840u)
#define GPIOA_MODER REG(0x40020000u)
#define GPIOA_AFRL  REG(0x40020020u)
#define U_SR  REG(0x40004400u)
#define U_DR  REG(0x40004404u)
#define U_BRR REG(0x40004408u)
#define U_CR1 REG(0x4000440Cu)
#define DEMCR REG(0xE000EDFCu)
#define DWT_CTRL REG(0xE0001000u)
#define DWT_CYC REG(0xE0001004u)
#define STEP  CAT(PFX, _step)
#define INIT  CAT(PFX, _initial)
#define CAT(a, b) CAT_(a, b)
#define CAT_(a, b) a##b
static void tx(uint8_t b) { while (!(U_SR & (1u << 7))) { } U_DR = b; }
static uint8_t rx(void) { while (!(U_SR & (1u << 5))) { } return (uint8_t)U_DR; }
int main(void) {
    unsigned state = INIT();
    RCC_AHB1ENR |= 1u; RCC_APB1ENR |= (1u << 17);
    GPIOA_MODER = (GPIOA_MODER & ~((3u << 4) | (3u << 6))) | (2u << 4) | (2u << 6);
    GPIOA_AFRL = (GPIOA_AFRL & ~((15u << 8) | (15u << 12))) | (7u << 8) | (7u << 12);
    U_BRR = 139u; U_CR1 = (1u << 13) | (1u << 3) | (1u << 2);
    DEMCR |= (1u << 24); DWT_CYC = 0; DWT_CTRL |= 1u;
    for (;;) {
        uint8_t c = rx();
        if (c == 'I') { const char *s = "ORPHANE-HIL1"; while (*s) tx((uint8_t)*s++); tx(CAT(PFX, _N_STATES_B)); tx(CAT(PFX, _N_OBS_B)); }
        else if (c == 'R') { state = INIT(); tx('K'); }
        else if (c == 'S') {
            unsigned o = rx(); uint32_t t0 = DWT_CYC; unsigned cmd = STEP(&state, o); uint32_t dt = DWT_CYC - t0;
            tx((uint8_t)cmd); tx((uint8_t)state); tx((uint8_t)dt); tx((uint8_t)(dt >> 8)); tx((uint8_t)(dt >> 16)); tx((uint8_t)(dt >> 24));
        }
    }
}
