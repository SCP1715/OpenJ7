static uint16_t fuel_apply_static_injector_scale(uint16_t request)
{
    uint16_t coefficient = Calibration_Injector_Static_Coefficient_Bytes[0]
        | ((uint16_t)Calibration_Injector_Static_Coefficient_Bytes[1] << 8);
    return (uint16_t)(((uint32_t)request * coefficient) >> 16);
}
