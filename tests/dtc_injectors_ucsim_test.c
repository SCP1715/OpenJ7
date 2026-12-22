#include "diagnostics.h"
#include "hal.h"
#include "dtc_flag_fixture.h"

static const OPENJ7_CODE_CONST uint8_t pair_shift[] = { 4u, 2u, 0u, 6u };
static const OPENJ7_CODE_CONST uint16_t codes[3][4] = {
    { 0x0261u, 0x0264u, 0x0267u, 0x0270u },
    { 0x0201u, 0x0202u, 0x0203u, 0x0204u },
    { 0x0262u, 0x0265u, 0x0268u, 0x0271u }
};
static OPENJ7_XDATA uint8_t injector_test_status;
static OPENJ7_XDATA uint8_t injector_test_cylinder;
static OPENJ7_XDATA uint8_t injector_test_fault;

int main(void)
{
    Diagnostics_Init();
    Diagnostics_Clear_All_DTCs();
    Diagnostics_Test_Set_DTC_Mask(5u, 0xFFu);
    Diagnostics_Test_Set_DTC_Mask(6u, 0x0Fu);

    do {
        g_da10_diagnostic_status[0] = injector_test_status;
        Diagnostics_Process();
        for (injector_test_cylinder = 0u;
                injector_test_cylinder < 4u; ++injector_test_cylinder) {
            uint8_t expected = (uint8_t)((injector_test_status
                >> pair_shift[injector_test_cylinder]) & 3u);
            for (injector_test_fault = 0u;
                    injector_test_fault < 3u; ++injector_test_fault) {
                if ((Diagnostics_Is_DTC_Active(
                        codes[injector_test_fault][injector_test_cylinder]) != 0u)
                        != (injector_test_fault == expected)) {
                    return 1;
                }
            }
        }
    } while (++injector_test_status != 0u);

    /* У одного цилиндра замыкание на массу. Соседние биты маски его не включают. */
    g_da10_diagnostic_status[0] = 0xFCu;
    Diagnostics_Test_Set_DTC_Mask(5u, 0xBFu);
    Diagnostics_Process();
    if (Diagnostics_Is_DTC_Active(0x0267u) != 0u) {
        return 2;
    }
    Diagnostics_Test_Set_DTC_Mask(5u, 0x40u);
    Diagnostics_Process();
    return Diagnostics_Is_DTC_Active(0x0267u) != 0u ? 0 : 3;
}
