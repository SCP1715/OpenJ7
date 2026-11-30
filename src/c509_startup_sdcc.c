#if !defined(__SDCC_mcs51)
#error "c509_startup_sdcc requires SDCC MCS-51"
#endif

__sfr __at (0xB1) OPENJ7_STARTUP_SYSCON;
__sbit __at (0xAF) OPENJ7_STARTUP_EAL;

/*
 * SDCC calls this after setting the internal stack pointer but before
 * initializing any static/global XDATA objects. Enable the C509's internal
 * XRAM and keep interrupts disabled until the runtime image is initialized.
 */
unsigned char __sdcc_external_startup(void) __nonbanked
{
    OPENJ7_STARTUP_EAL = 0;
    OPENJ7_STARTUP_SYSCON = 0U;
    return 0U;
}
