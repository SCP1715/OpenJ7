#include "common.h"

#if defined(__SDCC)
/* OpenOLT читает эти поля непосредственно из образа прошивки. */
__code __at (0x0007) const uint8_t OpenJ7_Ram_Capture_Support = 1u;
__code __at (0x0036) const uint8_t OpenJ7_Version_Major_Tens = '1';
__code __at (0x0037) const uint8_t OpenJ7_Version_Major_Ones = '5';
__code __at (0x0039) const uint8_t OpenJ7_Version_Minor = '0';

__code const uint8_t OpenJ7_Identity_Signature[4] = {
    'j', '7', 'e', 's'
};
#if defined(OPENJ7_CTP_SIGNATURE_TEST)
__code __at (0x6002) const uint8_t OpenJ7_Ctp_Id_6002[7] = {
    'I', '6', '6', '6', 'X', '1', '3'
};
__code __at (0x6009) const uint8_t OpenJ7_Ctp_Family_6009[5] = {
    'J', '7', '.', '2', 0u
};
__code __at (0x6030) const uint8_t OpenJ7_Ctp_Build_Date[10] = {
    '2', '9', '.', '1', '1', '.', '2', '0', '2', '6'
};
__code __at (0x6040) const uint8_t OpenJ7_Ctp_Build_Code[4] = {
    '2', '1', '1', '2'
};
__code __at (0x8042) const uint8_t OpenJ7_Ctp_Id_Copy[8] = {
    'I', '6', '6', '6', 'X', '1', '3', 0u
};
#endif
#endif
