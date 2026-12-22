#ifndef OPENJ7_OLT_H
#define OPENJ7_OLT_H

#include "common.h"

#define OLT_SERVICE_RAM_MODE 0x30u
#define OLT_SERVICE_RAM_READ 0x23u
#define OLT_SERVICE_RAM_WRITE 0x3Du
#define OLT_SERVICE_SOFTWARE_BENCH 0x73u
#define OLT_COMMAND_IGNITION_OVERRIDE 0x4Au

#define OLT_STATUS_IDLE 0u
#define OLT_STATUS_BAD_HEADER 1u
#define OLT_STATUS_BAD_LENGTH 2u
#define OLT_STATUS_BAD_CHECKSUM 3u
#define OLT_STATUS_UNSUPPORTED 4u
#define OLT_STATUS_READ_UNQUALIFIED 5u
#define OLT_STATUS_WRITE_REJECTED 6u
#define OLT_STATUS_MODE_UNQUALIFIED 7u
#define OLT_STATUS_MODE_RESPONSE_QUEUED 8u
#define OLT_STATUS_TX_QUEUE_FULL 9u
#define OLT_STATUS_READ_REJECTED 10u
#define OLT_STATUS_READ_RESPONSE_QUEUED 11u
#define OLT_STATUS_TX_BUSY 12u
#define OLT_STATUS_WRITE_ACCEPTED 13u
#define OLT_STATUS_WRITE_UNQUALIFIED 14u
#define OLT_STATUS_BOOTLOADER_REJECTED 15u
#define OLT_STATUS_BOOTLOADER_READY 16u
#define OLT_STATUS_BOOTLOADER_STARTED 17u
#define OLT_STATUS_BOOTLOADER_SAVE_FAILED 18u
#define OLT_STATUS_BOOTLOADER_CLEAR_FAILED 19u
#define OLT_STATUS_BOOTLOADER_TX_TIMEOUT 20u
#define OLT_STATUS_BENCH_ACCEPTED 21u
#define OLT_STATUS_BENCH_NOT_ENABLED 22u
#define OLT_STATUS_BENCH_BAD_CHANNEL 23u
#define OLT_STATUS_BENCH_BAD_VALUE 24u
#define OLT_STATUS_BENCH_SESSION_REQUIRED 25u
#define OLT_STATUS_EXTENDED_RESPONSE_QUEUED 26u
#define OLT_STATUS_EXTENDED_STATUS_QUEUED 27u

/* UART складывает байты в RX-кольцо; главный цикл разбирает кадры пачками. */
void OLT_Init(void);
void OLT_Receive_Byte(uint8_t byte);
void OLT_Notify_20ms_Tick(void);
void Process_OLT(void);
void OLT_Handle_Request(void);
OPENJ7_BIT OLT_Tx_Queue_Byte(uint8_t byte);
uint8_t OLT_XRAM_Image_CRC_Valid(void);
void OLT_HSP_Observe_Capture(uint16_t timer2_capture, uint8_t r7);
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
uint8_t OLT_Tx_Try_Pop(uint8_t *byte);
#endif
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
uint8_t OLT_Get_Last_Status(void);
uint8_t OLT_Get_Last_Service(void);
#endif
extern OPENJ7_BIT volatile g_olt_ram_mode;
extern OPENJ7_XDATA volatile uint8_t g_olt_capture_mode;

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
uint8_t OLT_Smoke_Check(void);
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
uint8_t OLT_Bench_Smoke_Check(void);
#endif

#endif /* OPENJ7_OLT_H */
