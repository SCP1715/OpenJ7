#include "diagnostics.h"
#include "hal.h"
#include "dtc_flag_fixture.h"

static const OPENJ7_CODE_CONST uint8_t pair_shift[] = { 4u, 2u, 0u, 6u };
static const OPENJ7_CODE_CONST uint16_t codes[3][4] = {
    { 0x0261u, 0x0264u, 0x0267u, 0x0270u },
    { 0x0201u, 0x0202u, 0x0203u, 0x0204u },
    { 0x0262u, 0x0265u, 0x0268u, 0x0271u }
};

int main(void)
{
    uint8_t status = 0u;
    uint8_t cylinder;
    uint8_t fault;

    Diagnostics_Init();
    Diagnostics_Clear_All_DTCs();
    Diagnostics_Test_Set_DTC_Mask(5u, 0xFFu);
    Diagnostics_Test_Set_DTC_Mask(6u, 0x0Fu);

    do {
        g_da10_diagnostic_status[0] = status;
        Diagnostics_Process();
        for (cylinder = 0u; cylinder < 4u; ++cylinder) {
            uint8_t expected = (uint8_t)((status >> pair_shift[cylinder]) & 3u);
            for (fault = 0u; fault < 3u; ++fault) {
                if ((Diagnostics_Is_DTC_Active(codes[fault][cylinder]) != 0u)
                        != (fault == expected)) {
                    return 1;
                }
            }
        }
    } while (++status != 0u);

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
