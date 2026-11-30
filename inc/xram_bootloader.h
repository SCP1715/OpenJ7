#ifndef OPENJ7_XRAM_BOOTLOADER_H
#define OPENJ7_XRAM_BOOTLOADER_H

#include "common.h"

/* Сбрасывает состояние приёмника после аппаратного сброса. */
void XramBootloader_Init(void);
/* Очищает окно XRAM под образ и переключает приложение в режим приёма. */
void XramBootloader_Arm(void);
#if defined(OPENJ7_XRAM_BOOTLOADER) && defined(__SDCC)
#include "xram_layout.h"
extern __xdata __at (OPENJ7_XRAM_BOOT_STATE) volatile uint8_t xram_receiver_active;
#define XramBootloader_Is_Receiving() (xram_receiver_active)
#else
uint8_t XramBootloader_Is_Receiving(void);
#endif
void XramBootloader_Poll(void);

#endif /* OPENJ7_XRAM_BOOTLOADER_H */
