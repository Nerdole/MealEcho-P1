#include <stdint.h>
extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss, _estack; extern int main(void);
void Default_Handler(void) { for (;;) { } }
void Reset_Handler(void) { uint32_t *s = &_sidata, *d = &_sdata; while (d < &_edata) *d++ = *s++; for (d = &_sbss; d < &_ebss; d++) *d = 0; main(); for (;;) { } }
__attribute__((section(".isr_vector"), used)) const void *const hw_vectors[16] = { &_estack, Reset_Handler, Default_Handler, Default_Handler, Default_Handler, Default_Handler, Default_Handler, 0, 0, 0, 0, Default_Handler, Default_Handler, 0, Default_Handler, Default_Handler };
