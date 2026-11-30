#ifndef OPENJ7_CALIBRATION_FIXED_H
#define OPENJ7_CALIBRATION_FIXED_H
#include "common.h"
#define OPENJ7_CALIBRATION_ROM __code
/* Автогенерация: tools/gen_calibration_fixed.py. */
extern __code __at (0x5EF0) const uint8_t Calibration_Scalar_J7_351_min_napryazhenie_atsp_dad_dlya_diagnostiki[1];
extern __code __at (0x5EF1) const uint8_t Calibration_Scalar_J7_352_maks_napryazhenie_atsp_dad_dlya_diagnostiki[1];
extern __code __at (0x5EF2) const uint16_t Calibration_Scalar_J7_347_minimum_dlya_kvantovaniya_davleniya[1];
extern __code __at (0x5EF4) const uint8_t Calibration_Scalar_J7_348_diapazon_kvantovaniya_davleniya[1];
extern __code __at (0x5EF6) const uint8_t Calibration_Scalar_J7_303_delta_indikatsii_otsechki_lampoy_ce[1];
extern __code __at (0x5EF7) const uint8_t Calibration_Scalar_J7_304_delta_gasheniya_lampy_ce[1];
extern __code __at (0x5EF8) const uint8_t Calibration_Scalar_J7_300_temperatura_peregretogo_dvigatelya[1];
extern __code __at (0x5F07) const uint8_t Calibration_Scalar_J7_172_koeffitsient_filtra[1];
extern __code __at (0x5F08) const uint8_t Calibration_Scalar_J7_166_koeffitsient_filtra[1];
extern __code __at (0x5F09) const uint8_t Calibration_Scalar_J7_167_koeffitsient_filtra_dlya_khkh[1];
extern __code __at (0x5F0A) const uint8_t Map_J7_312_porog_vklyucheniya_lampy[6];
extern __code __at (0x5F10) const uint8_t Map_J7_313_porog_vyklyucheniya_lampy[6];
extern __code __at (0x5F16) const uint8_t Map_J7_204_otskok_uoz_v_rezhime_launch[7];
extern __code __at (0x5F1D) const uint16_t Calibration_Scalar_J7_138_porog_nechuvstvitelnosti_po_skachku_davleniya_padenie[1];
extern __code __at (0x5F1F) const uint8_t Calibration_Scalar_J7_139_koeffitsient_umensheniya_gtc_1_padenie[1];
extern __code __at (0x5F20) const uint16_t Calibration_Scalar_J7_140_porog_nechuvstvitelnosti_po_skachku_davleniya_statsionar[1];
extern __code __at (0x5F22) const uint8_t Calibration_Scalar_J7_141_koeffitsient_umensheniya_gtc_2_statsionarnost[1];
extern __code __at (0x5F24) const uint8_t Calibration_Injector_Static_Coefficient_Bytes[2];
extern __code __at (0x5F30) const uint8_t Calibration_Scalar_J7_489_period_otpravki_soobscheniy[1];
extern __code __at (0x5F50) const uint8_t Calibration_Scalar_J7_264_nachalnyy_porog_detonatsii[1];
extern __code __at (0x5F51) const uint8_t Calibration_Scalar_J7_247_nachalnyy_sredniy_uroven_shuma_dvigatelya[1];
extern __code __at (0x5F52) const uint8_t Calibration_Scalar_J7_249_koeffitsient_obschego_filtra_shuma_dvigatelya[1];
extern __code __at (0x5F53) const int8_t Calibration_Scalar_J7_257_nachalnaya_faza_nachala_izmereniya_detonatsii[1];
extern __code __at (0x5F54) const int8_t Calibration_Scalar_J7_259_nachalnaya_faza_okonchaniya_izmereniya_detonatsii[1];
extern __code __at (0x5F55) const uint8_t Calibration_Scalar_J7_241_min_porog_shuma_dlya_pereklyucheniya_attenyuatora_na_uvelichenie[1];
extern __code __at (0x5F56) const uint8_t Calibration_Scalar_J7_242_maks_porog_shuma_dlya_pereklyucheniya_attenyuatora_na_umenshenie[1];
extern __code __at (0x5F57) const uint8_t Calibration_Scalar_J7_044_koeffitsient_1_perekhodnogo_rezhima_kohdits[1];
extern __code __at (0x5F58) const uint8_t Calibration_Scalar_J7_407_minimalnoe_smeschenie_oborotov_pri_konditsionirovanii[1];
extern __code __at (0x5F59) const uint8_t Calibration_Scalar_J7_406_nachalnoe_smeschenie_oborotov_pri_vklyuchenii_konditsionera[1];
extern __code __at (0x5F5A) const uint8_t Calibration_Scalar_J7_411_dopolnitelnoe_smeschenie_rkhkh[1];
extern __code __at (0x5F5B) const uint8_t Calibration_Scalar_J7_412_temperatura_vklyucheniya_dopolnitelnogo_smescheniya_rkhkh[1];
extern __code __at (0x5F5C) const uint8_t Calibration_Scalar_J7_410_smeschenie_rkhkh_pri_vklyuchenii_konditsionera[1];
extern __code __at (0x5F5D) const uint8_t Calibration_Scalar_J7_417_granitsa_vklyucheniya_po_drosselyu[1];
extern __code __at (0x5F5E) const uint8_t Calibration_Scalar_J7_416_granitsa_otklyucheniya_po_drosselyu[1];
extern __code __at (0x5F5F) const uint8_t Calibration_Scalar_J7_413_zaderzhka_adaptatsii_khkh_pri_vkl_konditsionera[1];
extern __code __at (0x5F60) const uint8_t Calibration_Scalar_J7_414_zaderzhka_vklyucheniya_posle_puska_dvigatelya[1];
extern __code __at (0x5F61) const uint8_t Calibration_Scalar_J7_415_zaderzhka_otklyucheniya_konditsionera[1];
extern __code __at (0x5F62) const uint8_t Calibration_Scalar_J7_368_maksimalnoe_polozhenie_rkhkh_dlya_sinkhronizatsii[1];
extern __code __at (0x5F63) const uint8_t Calibration_Scalar_J7_377_chislo_impulsov_u_dsa[1];
extern __code __at (0x5F64) const uint16_t Calibration_Scalar_J7_250_porog_detektora_oshibki_nizkogo_urovnya_shuma_dvigatelya[1];
extern __code __at (0x5F66) const uint16_t Calibration_Scalar_J7_251_porog_sbrosa_oshibki_nizkogo_urovnya_shuma[1];
extern __code __at (0x5F68) const uint8_t Calibration_Scalar_J7_148_koeffitsient_dinamicheskoy_korrektsii_gbc_posle_puska[1];
extern __code __at (0x5F69) const uint8_t Calibration_Scalar_J7_063_oshibka_zapreschayuschaya_regulirovanie[1];
extern __code __at (0x5F6A) const uint8_t Calibration_Scalar_J7_279_chislo_stabilnykh_tsiklov_dlya_obucheniya[1];
extern __code __at (0x5F6B) const uint8_t Calibration_Scalar_J7_127_koeffitsient_umensheniya_gtcdr_1_pri_obogaschenii[1];
extern __code __at (0x5F6C) const uint8_t Calibration_Scalar_J7_128_koeffitsient_umensheniya_gtcdr_2_pri_obogaschenii[1];
extern __code __at (0x5F6E) const uint8_t Calibration_Scalar_J7_501_koeffitsient_dinamicheskoy_korrektsii_uacc[1];
extern __code __at (0x5F6F) const uint8_t Calibration_Scalar_J7_248_porog_temperatury_dlya_aktivizatsii_kalibrovki_urovnya_shuma[1];
extern __code __at (0x5F70) const uint8_t Calibration_Scalar_J7_272_temperatura_vklyucheniya_kontrolya_detonatsii[1];
extern __code __at (0x5F71) const uint8_t Calibration_Scalar_J7_152_k_d_k_gbc_na_oborotakh_vyshe_5010[1];
extern __code __at (0x5F72) const uint8_t Calibration_Scalar_J7_154_chislo_tsiklov_dinamicheskoy_korrektsii[1];
extern __code __at (0x5F73) const uint8_t Calibration_Scalar_J7_130_ekstrapoliruyuschiy_koeffitsient_perescheta_gbc_dlya_obedneniya[1];
extern __code __at (0x5F74) const uint8_t Calibration_Scalar_J7_131_zona_nechuvstvitelnosti_po_drosselyu[1];
extern __code __at (0x5F75) const uint8_t Calibration_Scalar_J7_132_koeffitsient_umensheniya_gtcdl_1_pri_obednenii[1];
extern __code __at (0x5F76) const uint8_t Calibration_Scalar_J7_133_koeffitsient_umensheniya_gtcdl_2_pri_obednenii[1];
extern __code __at (0x5F77) const uint8_t Calibration_Scalar_J7_213_temperatura_og_zapreta_otklyucheniya_topliva[1];
extern __code __at (0x5F78) const uint16_t Calibration_Scalar_J7_252_porog_detektora_oshibki_vysokogo_urovnya_shuma_dvigatelya[1];
extern __code __at (0x5F7A) const uint16_t Calibration_Scalar_J7_253_porog_sbrosa_oshibki_vysokogo_urovnya_shuma[1];
extern __code __at (0x5F7C) const uint8_t Calibration_Scalar_J7_261_koeffitsient_potsilindrovogo_filtra_shuma_dvigatelya[1];
extern __code __at (0x5F7D) const uint8_t Calibration_Scalar_J7_437_nizhniy_porog_temperatury_ozh_dlya_tochki_rosy[1];
extern __code __at (0x5F7E) const uint8_t Calibration_Scalar_J7_438_verkhniy_porog_temperatury_ozh_dlya_tochki_rosy[1];
extern __code __at (0x5F7F) const uint8_t Calibration_Scalar_J7_439_porog_1_summarnoy_massy_vozdukha_dlya_tochki_rosy[1];
extern __code __at (0x5F80) const uint8_t Calibration_Scalar_J7_440_porog_2_summarnoy_massy_vozdukha_dlya_tochki_rosy[1];
extern __code __at (0x5F81) const uint8_t Calibration_Scalar_J7_386_minimalnoe_napryazhenie_gotovnosti[1];
extern __code __at (0x5F82) const uint8_t Calibration_Scalar_J7_387_maksimalnoe_napryazhenie_gotovnosti[1];
extern __code __at (0x5F83) const uint8_t Calibration_Scalar_J7_388_zaderzhka_gotovnosti[1];
extern __code __at (0x5F84) const uint8_t Calibration_Scalar_J7_455_koeffitsient_kvantovaniya_mrv_na_32[1];
extern __code __at (0x5F85) const uint8_t Calibration_Scalar_J7_433_ozhidaemaya_temperatura_og_v_rezhime_otsechki_topliva[1];
extern __code __at (0x5F86) const uint8_t Calibration_Scalar_J7_434_ozhidaemaya_temperatura_og_v_tochke_rosy[1];
extern __code __at (0x5F87) const uint8_t Calibration_Scalar_J7_382_temperatura_og_dlya_otklyucheniya_nagrevatelya[1];
extern __code __at (0x5F88) const uint8_t Calibration_Scalar_J7_408_shag_umensheniya_ustavki_oborotov_pri_konditsionirovanii[1];
extern __code __at (0x5F89) const uint8_t Calibration_Scalar_J7_431_napryazhenie_otklyucheniya_nagruzok_pri_otkaze_rr[1];
extern __code __at (0x5F8A) const uint8_t Calibration_Scalar_J7_383_temperatura_ozh_dlya_razresheniya_otklyucheniya_nagrevatelya[1];
extern __code __at (0x5F8B) const uint8_t Calibration_Scalar_J7_084_maksimalnoe_operezhenie_dinamicheskoy_korektsii[1];
extern __code __at (0x5F8C) const uint8_t Calibration_Scalar_J7_207_davlenie_blokirovki_vpryska[1];
extern __code __at (0x5F8D) const uint8_t Calibration_Scalar_J7_037_temperatura_aktivatsii_uoz_pri_dvizhenii[1];
extern __code __at (0x5F8E) const uint8_t Calibration_Scalar_J7_441_temperatura_og_dlya_zaschity_neytralizatora[1];
extern __code __at (0x5F8F) const uint8_t Calibration_Scalar_J7_442_korrektsiya_sostava_smesi_dlya_zaschity_neytralizatora[1];
extern __code __at (0x5F90) const uint8_t Calibration_Scalar_J7_480_vremya_dlya_fiksatsii_oshibki_dk[1];
extern __code __at (0x5F91) const uint8_t Calibration_Scalar_J7_474_maks_vremya_neakt_dk_diag_nagrevatelya[1];
extern __code __at (0x5F92) const uint8_t Calibration_Scalar_J7_389_maksimalnoe_vremya_raboty_podogrevatelya_do_gotovnosti[1];
extern __code __at (0x5F93) const uint8_t Calibration_Scalar_J7_384_vremya_vklyucheniya_nagrevatelya[1];
extern __code __at (0x5F96) const uint8_t Calibration_Scalar_J7_280_temperatura_razresheniya_obucheniya[1];
extern __code __at (0x5F97) const uint8_t Calibration_Scalar_J7_291_zaderzhka_po_dopolnitelnomu_toplivu[1];
extern __code __at (0x5F98) const uint8_t Calibration_Scalar_J7_292_zaderzhka_posle_otsechki[1];
extern __code __at (0x5F99) const uint8_t Calibration_Scalar_J7_475_period_diagnostiki_nagrevatelya_dk[1];
extern __code __at (0x5F9A) const uint8_t Calibration_Scalar_J7_296_porog_nechuvstvitelnosti[1];
extern __code __at (0x5F9B) const uint8_t Calibration_Scalar_J7_295_chislo_oprosov_shdk[1];
extern __code __at (0x5F9C) const uint8_t Calibration_Scalar_J7_243_nachalnyy_nomer_tochki_nastroyki_filtra[1];
extern __code __at (0x5FA0) const uint8_t Calibration_Scalar_J7_486_porog_zapreta_diagnostiki_datchika_faz[1];
extern __code __at (0x5FA1) const uint8_t Calibration_Scalar_J7_481_period_diagn_oshibki_nizkogo_urovnya_dk[1];
extern __code __at (0x5FA2) const uint8_t Calibration_Scalar_J7_482_period_diagn_oshibki_vysokogo_urovnya_dk[1];
extern __code __at (0x5FA3) const uint8_t Calibration_Scalar_J7_364_minimalnoe_polozhenie_rkhkh[1];
extern __code __at (0x5FA4) const uint8_t Calibration_Scalar_J7_182_period_skorosti_izmeneniya_uoz[1];
extern __code __at (0x5FA5) const uint8_t Calibration_Scalar_J7_278_porog_temperatury_dlya_otklyucheniya_regulirovaniya[1];
extern __code __at (0x5FA6) const uint8_t Calibration_Scalar_J7_484_smeschenie_napr_dmrv_dlya_diagnostiki_dpkv[1];
extern __code __at (0x5FA7) const uint8_t Calibration_Scalar_J7_485_period_dlya_diagnostiki_dpkv[1];
extern __code __at (0x5FA8) const uint8_t Calibration_Injector_Minimum_Time_Bytes[2];
extern __code __at (0x5FAA) const uint8_t Calibration_Scalar_J7_113_ctatsionarnost_po_gbc_dlya_zapreta_raschetov_plenki[1];
extern __code __at (0x5FAB) const uint8_t Calibration_Scalar_J7_193_maksimalnoe_smeschenie_uoz_po_d_k[1];
extern __code __at (0x5FAF) const uint8_t Calibration_Scalar_J7_483_period_diagnostiki_urovnya_bort_napryazheniya[1];
extern __code __at (0x5FB7) const uint8_t Calibration_Scalar_J7_476_period_diagnostiki_rkhkh[1];
extern __code __at (0x5FB8) const uint8_t Calibration_Scalar_J7_478_period_diagnostiki_rele_benzonasosa[1];
extern __code __at (0x5FB9) const uint8_t Calibration_Scalar_J7_479_period_diagn_rele_ventilyatora_okhlazhdeniya[1];
extern __code __at (0x5FBA) const uint8_t Calibration_Scalar_J7_418_temperatura_zapreta_vklyucheniya_konditsionera[1];
extern __code __at (0x5FBB) const uint8_t Calibration_Scalar_J7_419_temperatura_prinuditelnogo_otklyucheniya_konditsionera[1];
extern __code __at (0x5FE1) const uint8_t Calibration_Scalar_J7_487_vremya_do_gasheniya_lampy_ce_pri_vkl_zazhiganiya[1];
extern __code __at (0x5FE2) const uint8_t Calibration_Scalar_J7_409_minimalnoe_polozhenie_rkhkh_pri_konditsionirovanii[1];
extern __code __at (0x5FE3) const uint8_t Calibration_Scalar_J7_422_skorost_vozobnovleniya_konditsionirovaniya[1];
extern __code __at (0x5FE4) const uint8_t Calibration_Scalar_J7_421_maksimalnoe_vremya_nepreryvnoy_raboty_konditsionera[1];
extern __code __at (0x5FE5) const uint8_t Calibration_Scalar_J7_420_skorost_prinuditelnogo_otklyucheniya_konditsionera[1];
extern __code __at (0x5FE6) const uint8_t Calibration_Scalar_J7_428_vremya_kontrolya_2_napryazheniya_pitaniya[1];
extern __code __at (0x5FE7) const uint8_t Calibration_Scalar_J7_392_napryazhenie_pereklyucheniya_lean_rich_2[1];
extern __code __at (0x5FE8) const uint8_t Calibration_Scalar_J7_393_napryazhenie_pereklyucheniya_rich_lean_2[1];
extern __code __at (0x5FEE) const uint8_t Calibration_Scalar_J7_477_porog_napr_dlya_zapreta_diagn_rkhkh[1];
extern __code __at (0x5FEF) const uint8_t Calibration_Scalar_J7_283_zaderzhka_pri_pervom_tsentrirovanii[1];
extern __code __at (0x5FF0) const uint8_t Calibration_Scalar_J7_284_zaderzhka_pri_posleduyuschem_tsentrirovanii[1];
extern __code __at (0x5FF1) const uint8_t Calibration_Scalar_J7_429_zaderzhka_otklyucheniya_pitaniya[1];
extern __code __at (0x5FF2) const uint8_t Calibration_Scalar_J7_465_period_dlya_diagnostiki_dpdz[1];
extern __code __at (0x5FF3) const uint8_t Calibration_Scalar_J7_087_statsionarnost_po_oborotam[1];
extern __code __at (0x5FF4) const uint8_t Calibration_Scalar_J7_090_maksimalnoe_zapazdyvanie_po_d_k_uoz_na_razgone[1];
extern __code __at (0x5FF6) const uint8_t Calibration_Scalar_J7_082_vremya_perekhoda_s_khkh_na_rabochie_rezhimy[1];
extern __code __at (0x5FFD) const uint8_t Calibration_Scalar_J7_085_chislo_tsiklov_d_k_uoz_na_razgone[1];
extern __code __at (0x5FFE) const uint8_t Calibration_Scalar_J7_086_chislo_tsiklov_d_k_uoz_na_tormozhenii[1];
extern __code __at (0x5FFF) const uint8_t Calibration_Scalar_J7_491_sostav_smesi_v_avariynom_rezhime[1];
extern __code __at (0x6050) const uint8_t Calibration_Scalar_J7_214_skorost_avtomobilya_dlya_zapreta_otklyucheniya_topliva[1];
extern __code __at (0x6054) const uint8_t Calibration_Scalar_J7_126_zona_nechuvstvitelnosti_po_drosselyu[1];
extern __code __at (0x6057) const uint8_t Calibration_Scalar_J7_325_staticheskaya_proizvoditelnost_forsunki_ne_ispolzuetsya[1];
extern __code __at (0x6058) const uint8_t Calibration_Scalar_J7_016_chislo_taktov_s_bolshey_podachey[1];
extern __code __at (0x6059) const uint8_t Calibration_Scalar_J7_015_puskovoy_period[1];
extern __code __at (0x605A) const uint8_t Calibration_Scalar_J7_022_oboroty_nachala_vykhoda_iz_rezhima_puska[1];
extern __code __at (0x605C) const uint8_t Calibration_Scalar_J7_203_oboroty_blokirovki_vpryska[1];
#define Calibration_Scalar_J7_208_oboroty_blokirovki_vpryska ((__code const uint8_t *)((__code const uint8_t *)Calibration_Scalar_J7_203_oboroty_blokirovki_vpryska + 0u))
#define Calibration_Scalar_J7_302_oboroty_blokirovki_vpryska ((__code const uint8_t *)((__code const uint8_t *)Calibration_Scalar_J7_203_oboroty_blokirovki_vpryska + 0u))
extern __code __at (0x605D) const int8_t Calibration_Scalar_J7_189_korrektsiya_zaderzhki_uoz_pri_10240_ob_min[1];
extern __code __at (0x605E) const int8_t Calibration_Scalar_J7_198_korrektsiya_zaderzhki_fazy_pri_10240_ob_min[1];
extern __code __at (0x605F) const int8_t Calibration_Scalar_J7_196_minimalnaya_faza_vpryska[1];
extern __code __at (0x6060) const int8_t Calibration_Scalar_J7_197_maksimalnaya_faza_vpryska[1];
extern __code __at (0x6061) const int8_t Calibration_Scalar_J7_020_faza_vpryska_na_puske[1];
extern __code __at (0x6062) const uint8_t Calibration_Scalar_J7_457_minimalnyy_raskhod_vozdukha_dlya_diagnostiki_dmrv[1];
extern __code __at (0x6063) const uint8_t Calibration_Scalar_J7_458_maksimalnyy_raskhod_vozdukha_dlya_diagnostiki_dmrv[1];
extern __code __at (0x6064) const uint16_t Calibration_Scalar_J7_144_minimum_dlya_kvantovaniya_gbc[1];
extern __code __at (0x6066) const uint8_t Calibration_Scalar_J7_145_shag_kvantovaniya_gbc[1];
extern __code __at (0x6067) const uint8_t Calibration_Scalar_J7_336_nachalnoe_polozhenie_dpdz[1];
extern __code __at (0x6068) const uint8_t Calibration_Scalar_J7_338_koeffitsient_tarirovki_dpdz[1];
extern __code __at (0x6069) const uint8_t Calibration_Scalar_J7_337_shirina_polosy_adaptatsii_dpdz[1];
extern __code __at (0x606A) const uint8_t Calibration_Scalar_J7_340_maksimalnoe_polozhenie_drosselya[1];
extern __code __at (0x606B) const uint8_t Calibration_Scalar_J7_463_minimalnoe_napryazhenie_dpdz[1];
extern __code __at (0x606C) const uint8_t Calibration_Scalar_J7_464_maksimalnoe_napryazhenie_dpdz[1];
extern __code __at (0x606D) const uint8_t Calibration_Scalar_J7_341_skorost_izmeneniya_polozheniya_drosselya[1];
extern __code __at (0x606E) const uint8_t Calibration_Scalar_J7_024_vremya_raboty_benzonasosa_do_puska[1];
extern __code __at (0x606F) const uint8_t Calibration_Scalar_J7_021_vremya_zaderzhki_sinkhronizatsii[1];
extern __code __at (0x6070) const uint16_t Calibration_Scalar_J7_018_tsilindrovoe_gbc_na_puske[1];
extern __code __at (0x6072) const uint16_t Calibration_Scalar_J7_146_maksimalnoe_gbc[1];
extern __code __at (0x6074) const uint8_t Calibration_Scalar_J7_151_koeffitsient_dinamicheskoy_korrektsii_gbc[1];
extern __code __at (0x6075) const uint8_t Calibration_Scalar_J7_202_skorost_vkhoda_v_rezhim_launch_km_ch[1];
extern __code __at (0x6076) const uint8_t Calibration_Scalar_J7_359_maksimalnaya_skorost_zakrytiya[1];
extern __code __at (0x6077) const uint8_t Calibration_Scalar_J7_101_maks_skorost_obedneniya_smesi[1];
extern __code __at (0x6078) const uint8_t Calibration_Scalar_J7_102_maks_skorost_obogascheniya_smesi[1];
extern __code __at (0x6079) const uint8_t Calibration_Scalar_J7_218_korrektsiya_sostava_smesi_pri_vozobnovlenii_toplivopodachi[1];
extern __code __at (0x607A) const uint8_t Calibration_Scalar_J7_219_skorost_izmeneniya_korrektsii_sostava_smesi[1];
extern __code __at (0x607B) const uint8_t Calibration_Scalar_J7_211_skorost_razresheniya_otklyucheniya_topliva[1];
extern __code __at (0x607D) const uint8_t Calibration_Scalar_J7_098_nachalnaya_temperatura_progretogo_dvigatelya[1];
extern __code __at (0x607E) const int8_t Calibration_Scalar_J7_183_minimalnyy_realizuemyy_uoz[1];
extern __code __at (0x607F) const int8_t Calibration_Scalar_J7_184_maksimalnyy_realizuemyy_uoz_nomer_1[1];
extern __code __at (0x6080) const uint8_t Calibration_Scalar_J7_181_maks_skorost_izmeneniya_uoz[1];
extern __code __at (0x6082) const uint8_t Calibration_Idle_Max_Steps[1];
extern __code __at (0x6084) const uint8_t Calibration_Scalar_J7_055_minimalnyy_raskhod_vozdukha[1];
extern __code __at (0x6085) const uint8_t Calibration_Scalar_J7_065_maksimalnyy_raskhod_vozdukha[1];
extern __code __at (0x6086) const uint8_t Calibration_Scalar_J7_043_koeffitsient_1_perekhodnogo_rezhima[1];
extern __code __at (0x6087) const uint8_t Calibration_Scalar_J7_045_koeffitsient_2_perekhodnogo_rezhima[1];
extern __code __at (0x6088) const uint8_t Calibration_Scalar_J7_191_temperatura_razresheniya_dinamicheskoy_korrektsii[1];
extern __code __at (0x608A) const uint8_t Calibration_Scalar_J7_212_temperatura_razresheniya_otklyucheniya_topliva[1];
extern __code __at (0x608D) const uint8_t Calibration_Scalar_J7_215_hachalnaya_zaderzhka_otklyucheniya_toplivopodachi[1];
extern __code __at (0x608E) const uint8_t Calibration_Scalar_J7_217_zaderzhka_korrektsii_uoz_pri_otklyuchenii_toplivopodachi[1];
extern __code __at (0x608F) const uint8_t Calibration_Scalar_J7_027_smeschenie_oborotov_khkh_posle_puska[1];
extern __code __at (0x6091) const uint8_t Calibration_Scalar_J7_309_temperatura_vklyucheniya[1];
extern __code __at (0x6092) const uint8_t Calibration_Scalar_J7_310_temperatura_vyklyucheniya[1];
extern __code __at (0x6093) const uint8_t Calibration_Scalar_J7_071_proportsionalnyy_koeffitsient_1[1];
extern __code __at (0x6094) const uint8_t Calibration_Scalar_J7_072_proportsionalnyy_koeffitsient_2[1];
extern __code __at (0x6095) const uint8_t Calibration_Scalar_J7_070_zona_nechuvstvitelnosti[1];
extern __code __at (0x6096) const int8_t Calibration_Scalar_J7_073_minimalnoe_smeschenie_uoz[1];
extern __code __at (0x6097) const int8_t Calibration_Scalar_J7_074_maksimalnoe_smeschenie_uoz[1];
extern __code __at (0x6098) const uint16_t Calibration_Scalar_J7_345_haklon_kharakteristiki_dad[1];
extern __code __at (0x609A) const int16_t Calibration_Scalar_J7_346_smeschenie_kharakteristiki_dad[1];
extern __code __at (0x609C) const uint8_t Calibration_Scalar_J7_330_koeffitsient_kvantovaniya_dtozh[1];
extern __code __at (0x609D) const uint8_t Calibration_Scalar_J7_270_nachalnyy_period_vosstanovleniya_uoz[1];
extern __code __at (0x609E) const uint8_t Calibration_Scalar_J7_391_napryazhenie_pereklyucheniya_rich_lean[1];
extern __code __at (0x609F) const uint8_t Calibration_Scalar_J7_390_napryazhenie_pereklyucheniya_lean_rich[1];
extern __code __at (0x60A0) const uint8_t Calibration_Scalar_J7_381_temperatura_izmeneniya_vremeni_progreva[1];
extern __code __at (0x60A1) const uint8_t Calibration_Scalar_J7_379_vremya_progreva_pri_nizkoy_temperature[1];
extern __code __at (0x60A2) const uint8_t Calibration_Scalar_J7_380_vremya_progreva_pri_vysokoy_temperature[1];
extern __code __at (0x60A3) const uint8_t Calibration_Scalar_J7_277_temperatura_vklyucheniya_regulirovaniya[1];
extern __code __at (0x60A4) const uint8_t Calibration_Scalar_J7_107_nachalnoe_znachenie_korrektsii_vremeni_vpryska[1];
extern __code __at (0x60A5) const uint8_t Calibration_Scalar_J7_075_otklonenie_oborotov_dlya_blokirovki_integratora[1];
extern __code __at (0x60A6) const uint8_t Calibration_Scalar_J7_285_dopusk_na_statsionarnost_dlya_obucheniya[1];
extern __code __at (0x60A7) const uint8_t Calibration_Scalar_J7_286_gradient_tablitsy_obucheniya[1];
extern __code __at (0x60A8) const uint8_t Calibration_Scalar_J7_287_tsiklovaya_zaderzhka_pri_regulirovanii[1];
extern __code __at (0x60A9) const uint8_t Calibration_Scalar_J7_293_tsiklovaya_zaderzhka[1];
extern __code __at (0x60AA) const uint8_t Calibration_Scalar_J7_453_vremya_analiza_sostoyaniya_klyucha_zazhiganiya[1];
extern __code __at (0x60AB) const uint8_t Calibration_Scalar_J7_294_tsiklovaya_zaderzhka_na_khkh[1];
extern __code __at (0x60AC) const uint8_t Calibration_Scalar_J7_091_maksimalnoe_operezhenie_po_d_k_uoz_na_tormozhenii[1];
extern __code __at (0x60AD) const uint16_t Calibration_Scalar_J7_349_tsilindrovyy_obem_dvigatelya[1];
extern __code __at (0x60B1) const uint8_t Calibration_Scalar_J7_459_min_napryazhenie_atsp_dtozh_dlya_diagnostiki[1];
extern __code __at (0x60B2) const uint8_t Calibration_Scalar_J7_460_maks_napryazhenie_atsp_dtozh_dlya_diagnostiki[1];
extern __code __at (0x60B3) const uint8_t Calibration_Scalar_J7_365_minimalnoe_polozhenie_rkhkh_pri_dvizhenii[1];
extern __code __at (0x60B4) const uint8_t Calibration_Scalar_J7_180_ogranichenie_smescheniya_uoz_pri_oshibkakh_urovnya_shuma[1];
extern __code __at (0x60B5) const uint8_t Calibration_Scalar_J7_329_zaderzhka_kontrolya_temperatury_dvigatelya_posle_puska[1];
extern __code __at (0x60B6) const uint8_t Calibration_Scalar_J7_461_min_napryazhenie_atsp_dtv_dlya_diagnostiki[1];
extern __code __at (0x60B7) const uint8_t Calibration_Scalar_J7_462_maks_napryazhenie_atsp_dtv_dlya_diagnostiki[1];
extern __code __at (0x60B8) const uint8_t Calibration_Scalar_J7_333_zaderzhka_kontrolya_temperatury_vozdukha_posle_puska[1];
extern __code __at (0x60B9) const uint8_t Calibration_Scalar_J7_500_raschetnaya_temperatura_pri_avarii_dtv[1];
extern __code __at (0x60BA) const uint8_t Calibration_Scalar_J7_471_minimalnoe_napryazhenie_bortovoy_seti[1];
extern __code __at (0x60BB) const uint8_t Calibration_Scalar_J7_472_maksimalnoe_napryazhenie_bortovoy_seti[1];
extern __code __at (0x60BC) const uint8_t Calibration_Scalar_J7_424_smeschenie_pri_kvantovanii_napryazheniya[1];
extern __code __at (0x60BD) const uint8_t Calibration_Scalar_J7_425_koeffitsient_kvantovaniya_napryazheniya[1];
extern __code __at (0x60BE) const uint8_t Calibration_Scalar_J7_504_granichnye_oboroty_vybora_napryazheniya_pri_oshibke[1];
extern __code __at (0x60BF) const uint8_t Calibration_Scalar_J7_502_napryazhenie_1_bortovoy_seti_pri_oshibke[1];
extern __code __at (0x60C0) const uint8_t Calibration_Scalar_J7_503_napryazhenie_2_bortovoy_seti_pri_oshibke[1];
extern __code __at (0x60C4) const uint8_t Calibration_Scalar_J7_089_koeffitsient_dinamicheskoy_korrektsii_tormozheniya[1];
extern __code __at (0x60C7) const uint8_t Calibration_Scalar_J7_371_temperatura_vyklyucheniya_ventilyatora[1];
extern __code __at (0x60C8) const uint8_t Calibration_Scalar_J7_370_temperatura_vklyucheniya_ventilyatora[1];
extern __code __at (0x60C9) const uint8_t Calibration_Scalar_J7_430_vremya_zaderzhki_otklyucheniya_pitaniya[1];
extern __code __at (0x60CA) const uint8_t Calibration_Scalar_J7_426_napryazhenie_otklyucheniya_pitaniya[1];
extern __code __at (0x60CC) const uint8_t Calibration_Scalar_J7_362_kolichestvo_shagov_razgona_ostanovki[1];
extern __code __at (0x60CD) const uint8_t Calibration_Scalar_J7_363_napravlenie_dvizheniya_rkhkh[1];
extern __code __at (0x60CE) const uint8_t Calibration_Scalar_J7_397_vremya_kholodnoy_produvki[1];
extern __code __at (0x60CF) const uint8_t Calibration_Scalar_J7_398_vremya_goryachey_produvki[1];
extern __code __at (0x60D0) const uint8_t Calibration_Scalar_J7_399_vremya_mezhdu_produvkami[1];
extern __code __at (0x60D1) const uint8_t Calibration_Scalar_J7_400_temperatura_kholodnoy_produvki[1];
extern __code __at (0x60D2) const uint8_t Calibration_Scalar_J7_028_popravka_alf_obogaschenie_pri_puske[1];
extern __code __at (0x60D3) const uint8_t Calibration_Scalar_J7_149_vremya_deystviya_poslepuskovogo_k_d_k_gbc[1];
extern __code __at (0x60D4) const uint8_t Calibration_Scalar_J7_450_tsiklovaya_dobavka_vremeni_vpryska_dlya_immitatora[1];
extern __code __at (0x60D5) const uint8_t Calibration_Scalar_J7_469_min_napryazhenie_atsp_dk_dlya_diagnostiki[1];
extern __code __at (0x60D6) const uint8_t Calibration_Scalar_J7_470_maks_napryazhenie_atsp_dk_dlya_diagnostiki[1];
extern __code __at (0x60D7) const uint8_t Calibration_Scalar_J7_186_uslovie_2_go_ogranicheniya_po_temperature[1];
extern __code __at (0x60D8) const uint8_t Calibration_Scalar_J7_031_vremya_blokirovaniya_rezhima_khkh[1];
extern __code __at (0x60D9) const uint8_t Calibration_Injector_Paired_Addition[1];
extern __code __at (0x60DF) const uint8_t Calibration_Scalar_J7_497_gb_pri_odnovremennom_otkaze_dmrv_i_dpdz[1];
extern __code __at (0x60E0) const uint8_t Calibration_Scalar_J7_273_oboroty_otklyucheniya_kontrolya_detonatsii[1];
extern __code __at (0x60E1) const uint8_t Calibration_Scalar_J7_206_koeffitsient_filtra_davleniya[1];
extern __code __at (0x60E4) const uint8_t Calibration_Scalar_J7_150_koeffitsient_dinamicheskoy_korrektsii_gbc_dlya_khkh[1];
extern __code __at (0x60E6) const uint8_t Calibration_Scalar_J7_268_nachalnoe_minimalnoe_vremya_mezhdu_tsiklami_detonatsii[1];
extern __code __at (0x60E7) const uint8_t Calibration_Scalar_J7_262_nachalnyy_otnositelnyy_porog_detonatsii[1];
extern __code __at (0x60E8) const uint8_t Calibration_Scalar_J7_187_uslovie_2_go_ogranicheniya_po_oborotam_khkh[1];
extern __code __at (0x60E9) const uint8_t Calibration_Cutoff_Resume_Threshold[1];
extern __code __at (0x60EA) const uint8_t Calibration_Cutoff_Entry_Threshold[1];
extern __code __at (0x60EB) const uint8_t Calibration_Scalar_J7_057_ogranichenie_oshibki_p_regulyatora[1];
extern __code __at (0x60ED) const uint8_t Calibration_Scalar_J7_373_smeschenie_rkhkh_pri_vklyucheniya_ventilyatora[1];
extern __code __at (0x60EE) const uint8_t Calibration_Scalar_J7_372_zaderzhka_vklyucheniya_ventilyatora[1];
extern __code __at (0x60EF) const uint8_t Calibration_Scalar_J7_066_zaderzhka_adaptatsii_rkhkh_goryachego_dvigatelya[1];
extern __code __at (0x60F0) const uint8_t Calibration_Scalar_J7_375_nizhniy_porog_skorosti_priznaka_dvizheniya[1];
extern __code __at (0x60F1) const uint8_t Calibration_Scalar_J7_376_verkhniy_porog_skorosti_priznaka_dvizheniya[1];
extern __code __at (0x60F2) const uint8_t Calibration_Scalar_J7_466_nomer_rezhimnoy_tochki_po_rpm_dlya_diagnostiki_dsa[1];
extern __code __at (0x60F3) const uint8_t Calibration_Scalar_J7_467_nomer_rezhimnoy_tochki_po_gbc_dlya_diagnostiki_dsa[1];
extern __code __at (0x60F4) const uint8_t Calibration_Scalar_J7_468_vremya_dlya_diagnostiki_dsa[1];
extern __code __at (0x60F5) const uint8_t Calibration_Scalar_J7_067_zaderzhka_adaptatsii_rkhkh_kholodnogo_dvigatelya[1];
extern __code __at (0x60F6) const uint8_t Calibration_Scalar_J7_367_maksimalnoe_polozhenie_rkhkh_kholodnogo_dvigatelya[1];
extern __code __at (0x60F7) const uint8_t Calibration_Scalar_J7_056_temperatura_kholodnogo_puska_dlya_regulirovaniya[1];
extern __code __at (0x60F8) const uint8_t Calibration_Scalar_J7_188_uslovie_2_go_ogranicheniya_po_skorosti[1];
extern __code __at (0x60F9) const int8_t Calibration_Scalar_J7_185_maksimalnyy_realizuemyy_uoz_nomer_2[1];
extern __code __at (0x60FE) const uint16_t Calibration_Scalar_J7_451_ves_1_impulsa_drt_v_edenitsakh_vremeni_vpryska[1];
extern __code __at (0x6104) const uint8_t Map_Coolant_ADC_Calibration_33[33];
extern __code __at (0x6126) const uint8_t Map_J7_332_tarirovka_dtv[17];
extern __code __at (0x6137) const uint8_t Map_J7_361_dinamika_razgona_rkhkh[5];
extern __code __at (0x613C) const uint8_t Map_Rpm_Quantizer_256[256];
extern __code __at (0x623C) const uint8_t Map_J7_225_bazovyy_duty_wgdc[32];
extern __code __at (0x625C) const uint8_t Map_J7_226_korrektsiya_wgdc_po_peredache[6];
extern __code __at (0x6265) const uint8_t Map_J7_227_korrektsiya_wgdc_po_tvozdukha[39];
extern __code __at (0x628D) const uint8_t Calibration_Scalar_J7_231_perekhodnaya_zona_po_oborotam_nachalo[1];
extern __code __at (0x628E) const uint8_t Calibration_Scalar_J7_232_perekhodnaya_zona_po_oborotam_konets[1];
extern __code __at (0x628F) const uint8_t Calibration_Scalar_J7_233_perekhodnaya_zona_po_davleniyu_nachalo[1];
extern __code __at (0x6290) const uint8_t Calibration_Scalar_J7_234_perekhodnaya_zona_po_davleniyu_konets[1];
extern __code __at (0x62AC) const uint8_t Map_J7_395_tarirovka_shdk[256];
extern __code __at (0x63AC) const uint8_t Map_Fuel_Temperature_Coolant_39[39];
extern __code __at (0x63D3) const uint8_t Map_J7_254_zona_kontrolya_detonatsii[256];
#define Map_J7_276_zona_regulirovaniya ((__code const uint8_t *)((__code const uint8_t *)Map_J7_254_zona_kontrolya_detonatsii + 0u))
#define Map_J7_315_zona_srabatyvaniya_po_oborotam_drosselyu ((__code const uint8_t *)((__code const uint8_t *)Map_J7_254_zona_kontrolya_detonatsii + 0u))
#define Map_J7_316_zona_srabatyvaniya_po_oborotam_davleniyu ((__code const uint8_t *)((__code const uint8_t *)Map_J7_254_zona_kontrolya_detonatsii + 0u))
extern __code __at (0x64D3) const int8_t Map_J7_195_faza_vpryska[256];
extern __code __at (0x65D3) const int8_t Map_J7_258_faza_nachala_izmereniya_detonatsii[32];
extern __code __at (0x65F3) const int8_t Map_J7_260_faza_okonchaniya_izmereniya_detonatsii[32];
extern __code __at (0x6613) const uint8_t Map_Fuel_Temperature_Throttle_Select_16x16[256];
extern __code __at (0x6713) const uint8_t Map_J7_121_koeffitsient_vesovoy_korrektsii_ot_tozh[256];
extern __code __at (0x6813) const uint8_t Map_J7_493_popravka_tsh_pri_avarii_dpdz[256];
extern __code __at (0x6913) const uint8_t Map_J7_058_shag_umensheniya_ustavki_oborotov_1[32];
extern __code __at (0x6933) const uint8_t Map_J7_059_shag_umensheniya_ustavki_oborotov_2[32];
extern __code __at (0x6953) const uint8_t Map_Target_AFR_Throttle_16x16[256];
extern __code __at (0x6A53) const uint8_t Map_J7_094_bazovyy_sostav_smesi[39];
extern __code __at (0x6A7A) const uint8_t Map_J7_095_korrektsiya_bazovogo_sostava_smesi[39];
extern __code __at (0x6AA1) const uint8_t Map_J7_017_polozhenie_rkhkh_pri_puske[39];
extern __code __at (0x6AC8) const int8_t Map_Ignition_Pressure_16x16[256];
extern __code __at (0x6BC8) const uint16_t Map_J7_116_dinamicheskaya_korrektsiya_gtc_po_gbc[128];
extern __code __at (0x6DC8) const int8_t Map_Ignition_Throttle_16x16[256];
extern __code __at (0x6EC8) const int8_t Map_Ignition_Temperature_Coolant_39[39];
extern __code __at (0x6EEF) const uint8_t Map_J7_275_zona_regulirovaniya_po_drosselyu[32];
extern __code __at (0x6F0F) const uint8_t Map_J7_498_polozhenie_rkhkh_pri_otkaze_dpdz[39];
extern __code __at (0x6F36) const uint8_t Map_J7_216_zaderzhka_otklyucheniya_toplivopodachi[32];
extern __code __at (0x6F56) const uint8_t Map_J7_040_zhelaemye_oboroty_khkh[39];
extern __code __at (0x6F7D) const int8_t Map_J7_035_uoz_na_khkh[32];
extern __code __at (0x6F9D) const int8_t Map_J7_036_korrektsiya_uoz_na_khkh[39];
extern __code __at (0x6FC4) const int8_t Map_J7_220_uoz_pri_otklyuchenii_podachi_topliva[32];
extern __code __at (0x6FE4) const uint8_t Map_J7_051_minimalnoe_polozhenie_rkhkh[39];
extern __code __at (0x700B) const uint8_t Map_J7_060_zhestkost_regulyatora_chastoty_vrascheniya[256];
extern __code __at (0x710B) const uint8_t Map_J7_009_malaya_tsiklovaya_podacha[39];
extern __code __at (0x7132) const uint8_t Map_J7_011_korrektsiya_po_rpm[32];
extern __code __at (0x7152) const uint8_t Map_J7_007_asinkhronnaya_tsiklovaya_podacha[39];
extern __code __at (0x7179) const uint8_t Map_J7_010_bolshaya_tsiklovaya_podacha[39];
extern __code __at (0x71A0) const int8_t Map_J7_019_uoz_na_puske[32];
extern __code __at (0x71C4) const uint8_t Calibration_Scalar_J7_319_temperatura_vyklyucheniya_ventilyatora[1];
extern __code __at (0x71C5) const uint8_t Calibration_Scalar_J7_318_temperatura_vklyucheniya_ventilyatora[1];
extern __code __at (0x71C6) const uint8_t Calibration_Scalar_J7_320_zaderzhka_vklyucheniya_ventilyatora[1];
extern __code __at (0x71C7) const uint8_t Calibration_Scalar_J7_321_smeschenie_rkhkh_pri_vklyucheniya_ventilyatora[1];
extern __code __at (0x71D8) const uint8_t Map_Injector_Voltage_Correction_16[16];
extern __code __at (0x71E8) const int8_t Map_J7_179_maksimalnoe_smeschenie_uoz_pri_detonatsii[32];
extern __code __at (0x7208) const uint8_t Map_Throttle_Quantizer_101[101];
extern __code __at (0x726D) const uint8_t Map_J7_495_tsiklovoe_napolnenie_pri_avarii_dmrv[256];
extern __code __at (0x736D) const uint8_t Map_J7_118_dinamicheskaya_korrektsiya_gtc_po_oborotam_i_tozh_2[256];
extern __code __at (0x746D) const uint8_t Map_J7_401_stepen_produvki[256];
extern __code __at (0x756D) const int8_t Map_J7_041_smeschenie_oborotov_khkh_v_dvizhenii[39];
extern __code __at (0x7594) const uint8_t Map_J7_088_koeffitsient_dinamicheskoy_korrektsii_razgona[6];
extern __code __at (0x75A2) const uint8_t Map_Idle_Coolant_Correction_39[39];
extern __code __at (0x75D9) const uint8_t Map_J7_053_period_umensheniya_ustavki_rkhkh[6];
extern __code __at (0x75EF) const uint8_t Map_BCN_Throttle_16x16[256];
extern __code __at (0x76EF) const uint8_t Map_Additive_Throttle_16x16[256];
extern __code __at (0x77EF) const uint8_t Map_J7_473_minimalnyy_obschiy_uroven_shuma_dlya_diagn[32];
extern __code __at (0x780F) const int8_t Map_J7_038_uoz_na_khkh_pri_dvizhenii[32];
extern __code __at (0x782F) const uint8_t Map_J7_097_ogranichenie_sostava_smesi_po_temperature[39];
extern __code __at (0x7856) const uint8_t Map_J7_153_koeffitsient_d_k_gbc_pri_perekhode_ot_khkh_k_nagruzke[8];
extern __code __at (0x7877) const int8_t Map_Ignition_Emergency_16x16[256];
extern __code __at (0x7977) const uint8_t Map_J7_224_zhelaemoe_davlenie_nadduva[256];
extern __code __at (0x7A77) const uint8_t Map_J7_012_korrektsiya_po_drosselyu[16];
extern __code __at (0x7A87) const int8_t Map_J7_228_korrektsiya_wgdc_po_boost_error_turbo_dynamics_td[32];
extern __code __at (0x7AA7) const uint8_t Map_J7_201_oboroty_blokirovki_vpryska_v_rezhim_launch[32];
extern __code __at (0x7AC7) const uint8_t Map_J7_246_zona_adaptatsii_po_shumu[256];
#define Map_J7_255_zona_zapreta_obucheniya_detonatsii ((__code const uint8_t *)((__code const uint8_t *)Map_J7_246_zona_adaptatsii_po_shumu + 0u))
#define Map_J7_256_nomer_zony_po_oborotam_drosselyu ((__code const uint8_t *)((__code const uint8_t *)Map_J7_246_zona_adaptatsii_po_shumu + 0u))
extern __code __at (0x7BC7) const uint16_t Map_J7_266_koeffitsient_perescheta_v_uroven_detonatsii[128];
extern __code __at (0x7CD7) const uint8_t Map_J7_221_dobavka_topliva_na_pervykh_4_taktakh[32];
extern __code __at (0x7CF7) const uint8_t Map_PCN_Throttle_16x16[256];
extern __code __at (0x7EF7) const uint8_t Map_J7_499_raschetnaya_temperatura_pri_avarii_dtozh[16];
extern __code __at (0x7F07) const uint8_t Map_J7_265_porog_detonatsii[32];
extern __code __at (0x7F27) const uint8_t Map_J7_269_minimalnoe_vremya_mezhdu_tsiklami_detonatsii[32];
extern __code __at (0x7F47) const uint8_t Map_J7_271_period_vosstanovleniya_uoz[32];
extern __code __at (0x7F8E) const uint8_t Map_J7_385_vremya_pauzy_nagrevatelya[16];
extern __code __at (0x7F9E) const int8_t Map_J7_229_ogranichenie_td_snizu_po_rpm[32];
extern __code __at (0x7FBE) const uint8_t Map_J7_230_ogranichenie_td_sverkhu_po_rpm[32];
extern __code __at (0x7FDE) const uint8_t Map_J7_236_korrektsiya_wgdc_pri_detonatsii[32];
extern __code __at (0x8193) const uint8_t Map_J7_120_mnozhitel_korrektsii_po_tozh[256];
extern __code __at (0x8393) const uint8_t Map_J7_125_ekstrapoliruyuschiy_koeffitsient_perescheta_gbc_dlya_obogascheni[39];
extern __code __at (0x83BA) const uint8_t Map_Target_AFR_Pressure_16x16[256];
extern __code __at (0x84BA) const int8_t Map_Ignition_Temperature_Air_39[39];
extern __code __at (0x84E1) const uint8_t Map_J7_171_pereschet_tozh_dlya_modeli_tzaryada[39];
extern __code __at (0x8508) const uint8_t Map_J7_135_ekstrapoliruyuschiy_koeffitsient_perescheta_davleniya[39];
#define Map_J7_334_multiplikativnyy_koeff_korrektsii_gbc_po_temperature_vozdukha ((__code const uint8_t *)((__code const uint8_t *)Map_J7_135_ekstrapoliruyuschiy_koeffitsient_perescheta_davleniya + 0u))
extern __code __at (0x852F) const uint8_t Map_J7_117_dinamicheskaya_korrektsiya_gtc_po_oborotam_i_tozh_1[256];
extern __code __at (0x862F) const uint8_t Map_J7_435_ozhidaemaya_temperatura_og_v_rabochikh_rezhimakh[32];
extern __code __at (0x864F) const uint8_t Map_J7_436_postoyannaya_vremeni_vypusknoy_truby[32];
extern __code __at (0x866F) const uint8_t Map_Fuel_Coolant_Correction_39[39];
extern __code __at (0x8696) const uint8_t Map_J7_281_shag_izmeneniya_kr_pri_perekhode[256];
extern __code __at (0x8796) const uint8_t Map_J7_080_koeffitsient_korrektsii_gtcdr_pri_perekhode_ot_twat[39];
extern __code __at (0x87BD) const uint8_t Map_J7_282_shag_izmeneniya_kr_pri_tsentrirovanii[39];
extern __code __at (0x87E4) const uint8_t Map_J7_032_sostav_smesi_na_khkh[39];
extern __code __at (0x880B) const uint8_t Map_J7_288_zaderzhka_regulirovaniya_lean_rich[256];
extern __code __at (0x890B) const uint8_t Map_J7_289_zaderzhka_regulirovaniya_rich_lean[256];
extern __code __at (0x8A0C) const uint8_t Map_J7_049_koeffitsient_filtra[6];
extern __code __at (0x8A12) const uint8_t Map_J7_061_diferentsialnyy_koeffitsient[16];
extern __code __at (0x8A22) const uint8_t Map_J7_062_proportsionalnyy_koeffitsient[16];
extern __code __at (0x8A32) const uint8_t Map_J7_026_koeffitsient_umensheniya_gtc_posle_puska[39];
extern __code __at (0x8A59) const uint8_t Map_J7_014_korrektsiya_po_vremeni_prokrutki[64];
extern __code __at (0x8A99) const uint8_t Map_J7_023_oboroty_polnogo_vykhoda_iz_rezhima_puska[39];
extern __code __at (0x8AC0) const uint8_t Map_J7_343_polozhenie_zakrytogo_drosselya_tablitsa[32];
extern __code __at (0x8AE0) const uint8_t Map_J7_342_polozhenie_otkrytogo_drosselya_tablitsa[32];
extern __code __at (0x8B00) const uint8_t Map_Ignition_Dwell_16x16[256];
extern __code __at (0x8C00) const uint8_t Map_J7_013_korrektsiya_po_temperature_ozh[39];
extern __code __at (0x8C27) const uint8_t Map_Fuel_Coolant_Charge_Correction_39[39];
extern __code __at (0x8C4E) const uint8_t Map_J7_008_korrektsiya_gtca_po_tozh[39];
extern __code __at (0x8C75) const uint8_t Map_J7_123_mnozhitel_korrektsii_po_tvozd[256];
extern __code __at (0x8D75) const uint8_t Map_J7_235_korrektsiya_wgdt_po_drosselyu[101];
extern __code __at (0x8E0A) const uint8_t Map_J7_052_korrektsiya_po_oborotam[32];
extern __code __at (0x8E2A) const uint8_t Map_J7_033_nachalnaya_korrektsiya_vremeni_vpryska_khkh[256];
extern __code __at (0x8F2A) const uint8_t Map_J7_263_otnositelnyy_porog_detonatsii[32];
extern __code __at (0x8F4A) const uint8_t Map_J7_114_koeffitsient_plenki_po_temperature[39];
extern __code __at (0x8F71) const uint8_t Map_J7_112_blokirovka_raschetov_plenki_posle_puska[39];
extern __code __at (0x8F98) const uint8_t Map_J7_496_korrektsiya_avariynogo_tsh_na_khkh[39];
extern __code __at (0x8FBF) const uint8_t Map_J7_029_vremya_deystviya_popravki_alf_obogaschenie_pri_puske[39];
extern __code __at (0x8FE6) const uint8_t Map_J7_115_koeffitsient_plenki_po_temperature_2[39];
extern __code __at (0x900D) const uint8_t Map_J7_122_koeffitsient_vesovoy_korrektsii_po_tvozd[39];
extern __code __at (0x9034) const uint8_t Map_J7_192_koeffitsient_dinamicheskoy_korrektsii[32];
extern __code __at (0x9054) const uint8_t Map_J7_079_gtcdr_pri_perekhode_ot_khkh_k_rabochim_rezhimam[32];
extern __code __at (0x9074) const uint8_t Map_J7_081_koeffitsient_umensheniya_gtc_1_pri_vykhode_iz_khkh[32];
extern __code __at (0x9094) const uint8_t Map_J7_042_smeschenie_oborotov_khkh_po_vremeni[256];
extern __code __at (0x9194) const uint8_t Map_Ignition_Dwell_Paired_16x16[256];
extern __code __at (0x9294) const uint8_t Map_PCN_Pressure_16x16[256];
extern __code __at (0x9694) const uint8_t Map_J7_244_nomer_tochki_nastroyki_filtra_ot_oborotov[32];
extern __code __at (0x96FB) const uint8_t Map_J7_239_tochka_pereklyucheniya_attenyuatora[256];
extern __code __at (0x98A7) const uint8_t Map_J7_444_tarirovka_dtog[256];
extern __code __at (0x99A7) const uint8_t Map_BCN_Pressure_16x16[256];
extern __code __at (0x9AA7) const uint8_t Map_Fuel_Temperature_Pressure_Select_16x16[256];
extern __code __at (0x9BC7) const uint8_t Map_J7_240_korrektsiya_poroga_detonatsii[256];
#define Map_J7_267_korrektsiya_koeffitsienta_perescheta ((__code const uint8_t *)((__code const uint8_t *)Map_J7_240_korrektsiya_poroga_detonatsii + 0u))
extern __code __at (0x9CC7) const uint8_t Map_J7_446_maksimalnoe_vremya_raboty_startera[39];
extern __code __at (0x9CEE) const uint8_t Map_J7_447_oboroty_otklyucheniya_startera[39];
extern __code __at (0x9D15) const uint8_t Map_J7_448_vremya_raboty_startera_posle_poroga_otkl[39];
extern __code __at (0x9D3C) const uint8_t Map_J7_492_immitator_dpdz_pri_avarii[256];
extern __code __at (0x9E3C) const uint8_t Map_J7_199_indeks_po_skorosti_oborotam[32];
extern __code __at (0x9E5C) const uint8_t Map_Idle_Desired_Steps_16x16[256];
extern __code __at (0xA02A) const uint8_t Map_J7_068_oshibka_oborotov_sbrasyvayuschaya_filtr[39];
extern __code __at (0xA051) const uint8_t Map_Injector_Time_Correction_32[32];
extern __code __at (0xA071) const uint8_t Map_Injector_Pressure_Surface_16x16[256];
extern __code __at (0xA1B1) const uint8_t Map_J7_353_imitator_davleniya_pri_otkaze_dad[256];
extern __code __at (0xA2B1) const uint8_t Map_J7_427_vremya_kontrolya_napryazheniya[39];
extern __code __at (0xA2D8) const uint8_t Map_J7_360_pryamaya_kharakteristika_rkhkh[32];
extern __code __at (0xA2F8) const int8_t Map_J7_358_additivnaya_korrektsiya_po_napryazheniyu[16];
extern __code __at (0xA308) const uint8_t Map_J7_357_multiplikativnaya_korrektsiya_po_napryazheniyu[16];
extern __code __at (0xA318) const uint8_t Map_J7_096_obogaschenie_pri_detonatsii[32];
extern __code __at (0xA338) const uint8_t Map_J7_356_kharakteristika_upravleniya[17];
extern __code __at (0xA358) const uint8_t Map_J7_452_tarirovka_dmrv[512];
extern __code __at (0xA560) const uint8_t Map_J7_136_koeffitsient_topliva_po_oborotam[32];
extern __code __at (0xA580) const uint8_t Map_J7_137_koeffitsient_topliva_po_davleniyu[32];
extern __code __at (0xA5A0) const int8_t Map_J7_076_integralnoe_smeschenie_uoz_1[11];
extern __code __at (0xA5AB) const int8_t Map_J7_077_integralnoe_smeschenie_uoz_2[11];
extern __code __at (0xF900) const uint8_t Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt[48];
extern __code __at (0xFD00) const uint8_t Map_J7_103_pamyat_obucheniya_tolko_j7olt[256];
#define Map_J7_007_asinkhronnaya_tsiklovaya_podacha_COUNT 39u
#define Map_J7_008_korrektsiya_gtca_po_tozh_COUNT 39u
#define Map_J7_009_malaya_tsiklovaya_podacha_COUNT 39u
#define Map_J7_010_bolshaya_tsiklovaya_podacha_COUNT 39u
#define Map_J7_011_korrektsiya_po_rpm_COUNT 32u
#define Map_J7_012_korrektsiya_po_drosselyu_COUNT 16u
#define Map_J7_013_korrektsiya_po_temperature_ozh_COUNT 39u
#define Map_J7_014_korrektsiya_po_vremeni_prokrutki_COUNT 64u
#define Map_J7_017_polozhenie_rkhkh_pri_puske_COUNT 39u
#define Map_J7_019_uoz_na_puske_COUNT 32u
#define Map_J7_023_oboroty_polnogo_vykhoda_iz_rezhima_puska_COUNT 39u
#define Map_J7_026_koeffitsient_umensheniya_gtc_posle_puska_COUNT 39u
#define Map_J7_029_vremya_deystviya_popravki_alf_obogaschenie_pri_puske_COUNT 39u
#define Map_J7_032_sostav_smesi_na_khkh_COUNT 39u
#define Map_J7_033_nachalnaya_korrektsiya_vremeni_vpryska_khkh_COUNT 256u
#define Map_J7_035_uoz_na_khkh_COUNT 32u
#define Map_J7_036_korrektsiya_uoz_na_khkh_COUNT 39u
#define Map_J7_038_uoz_na_khkh_pri_dvizhenii_COUNT 32u
#define Map_J7_040_zhelaemye_oboroty_khkh_COUNT 39u
#define Map_J7_041_smeschenie_oborotov_khkh_v_dvizhenii_COUNT 39u
#define Map_J7_042_smeschenie_oborotov_khkh_po_vremeni_COUNT 256u
#define Map_Idle_Desired_Steps_16x16_COUNT 256u
#define Map_Idle_Coolant_Correction_39_COUNT 39u
#define Map_J7_049_koeffitsient_filtra_COUNT 6u
#define Map_J7_051_minimalnoe_polozhenie_rkhkh_COUNT 39u
#define Map_J7_052_korrektsiya_po_oborotam_COUNT 32u
#define Map_J7_053_period_umensheniya_ustavki_rkhkh_COUNT 6u
#define Map_J7_058_shag_umensheniya_ustavki_oborotov_1_COUNT 32u
#define Map_J7_059_shag_umensheniya_ustavki_oborotov_2_COUNT 32u
#define Map_J7_060_zhestkost_regulyatora_chastoty_vrascheniya_COUNT 256u
#define Map_J7_061_diferentsialnyy_koeffitsient_COUNT 16u
#define Map_J7_062_proportsionalnyy_koeffitsient_COUNT 16u
#define Map_J7_068_oshibka_oborotov_sbrasyvayuschaya_filtr_COUNT 39u
#define Map_J7_076_integralnoe_smeschenie_uoz_1_COUNT 11u
#define Map_J7_077_integralnoe_smeschenie_uoz_2_COUNT 11u
#define Map_J7_079_gtcdr_pri_perekhode_ot_khkh_k_rabochim_rezhimam_COUNT 32u
#define Map_J7_080_koeffitsient_korrektsii_gtcdr_pri_perekhode_ot_twat_COUNT 39u
#define Map_J7_081_koeffitsient_umensheniya_gtc_1_pri_vykhode_iz_khkh_COUNT 32u
#define Map_J7_088_koeffitsient_dinamicheskoy_korrektsii_razgona_COUNT 6u
#define Map_J7_094_bazovyy_sostav_smesi_COUNT 39u
#define Map_J7_095_korrektsiya_bazovogo_sostava_smesi_COUNT 39u
#define Map_J7_096_obogaschenie_pri_detonatsii_COUNT 32u
#define Map_J7_097_ogranichenie_sostava_smesi_po_temperature_COUNT 39u
#define Map_Target_AFR_Throttle_16x16_COUNT 256u
#define Map_Target_AFR_Pressure_16x16_COUNT 256u
#define Map_J7_103_pamyat_obucheniya_tolko_j7olt_COUNT 256u
#define Map_Injector_Pressure_Surface_16x16_COUNT 256u
#define Map_Injector_Time_Correction_32_COUNT 32u
#define Map_J7_112_blokirovka_raschetov_plenki_posle_puska_COUNT 39u
#define Map_J7_114_koeffitsient_plenki_po_temperature_COUNT 39u
#define Map_J7_115_koeffitsient_plenki_po_temperature_2_COUNT 39u
#define Map_J7_116_dinamicheskaya_korrektsiya_gtc_po_gbc_COUNT 128u
#define Map_J7_117_dinamicheskaya_korrektsiya_gtc_po_oborotam_i_tozh_1_COUNT 256u
#define Map_J7_118_dinamicheskaya_korrektsiya_gtc_po_oborotam_i_tozh_2_COUNT 256u
#define Map_J7_120_mnozhitel_korrektsii_po_tozh_COUNT 256u
#define Map_J7_121_koeffitsient_vesovoy_korrektsii_ot_tozh_COUNT 256u
#define Map_J7_122_koeffitsient_vesovoy_korrektsii_po_tvozd_COUNT 39u
#define Map_J7_123_mnozhitel_korrektsii_po_tvozd_COUNT 256u
#define Map_J7_125_ekstrapoliruyuschiy_koeffitsient_perescheta_gbc_dlya_obogascheni_COUNT 39u
#define Map_J7_135_ekstrapoliruyuschiy_koeffitsient_perescheta_davleniya_COUNT 39u
#define Map_J7_136_koeffitsient_topliva_po_oborotam_COUNT 32u
#define Map_J7_137_koeffitsient_topliva_po_davleniyu_COUNT 32u
#define Map_J7_153_koeffitsient_d_k_gbc_pri_perekhode_ot_khkh_k_nagruzke_COUNT 8u
#define Map_BCN_Throttle_16x16_COUNT 256u
#define Map_BCN_Pressure_16x16_COUNT 256u
#define Map_PCN_Throttle_16x16_COUNT 256u
#define Map_Fuel_Temperature_Coolant_39_COUNT 39u
#define Map_Additive_Throttle_16x16_COUNT 256u
#define Map_PCN_Pressure_16x16_COUNT 256u
#define Map_Fuel_Coolant_Correction_39_COUNT 39u
#define Map_Fuel_Coolant_Charge_Correction_39_COUNT 39u
#define Map_Fuel_Temperature_Throttle_Select_16x16_COUNT 256u
#define Map_Fuel_Temperature_Pressure_Select_16x16_COUNT 256u
#define Map_J7_171_pereschet_tozh_dlya_modeli_tzaryada_COUNT 39u
#define Map_Ignition_Throttle_16x16_COUNT 256u
#define Map_Ignition_Pressure_16x16_COUNT 256u
#define Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt_COUNT 48u
#define Map_Ignition_Temperature_Coolant_39_COUNT 39u
#define Map_Ignition_Temperature_Air_39_COUNT 39u
#define Map_J7_179_maksimalnoe_smeschenie_uoz_pri_detonatsii_COUNT 32u
#define Map_J7_192_koeffitsient_dinamicheskoy_korrektsii_COUNT 32u
#define Map_J7_195_faza_vpryska_COUNT 256u
#define Map_J7_199_indeks_po_skorosti_oborotam_COUNT 32u
#define Map_J7_201_oboroty_blokirovki_vpryska_v_rezhim_launch_COUNT 32u
#define Map_J7_204_otskok_uoz_v_rezhime_launch_COUNT 7u
#define Map_J7_216_zaderzhka_otklyucheniya_toplivopodachi_COUNT 32u
#define Map_J7_220_uoz_pri_otklyuchenii_podachi_topliva_COUNT 32u
#define Map_J7_221_dobavka_topliva_na_pervykh_4_taktakh_COUNT 32u
#define Map_J7_224_zhelaemoe_davlenie_nadduva_COUNT 256u
#define Map_J7_225_bazovyy_duty_wgdc_COUNT 32u
#define Map_J7_226_korrektsiya_wgdc_po_peredache_COUNT 6u
#define Map_J7_227_korrektsiya_wgdc_po_tvozdukha_COUNT 39u
#define Map_J7_228_korrektsiya_wgdc_po_boost_error_turbo_dynamics_td_COUNT 32u
#define Map_J7_229_ogranichenie_td_snizu_po_rpm_COUNT 32u
#define Map_J7_230_ogranichenie_td_sverkhu_po_rpm_COUNT 32u
#define Map_J7_235_korrektsiya_wgdt_po_drosselyu_COUNT 101u
#define Map_J7_236_korrektsiya_wgdc_pri_detonatsii_COUNT 32u
#define Map_J7_239_tochka_pereklyucheniya_attenyuatora_COUNT 256u
#define Map_J7_240_korrektsiya_poroga_detonatsii_COUNT 256u
#define Map_J7_244_nomer_tochki_nastroyki_filtra_ot_oborotov_COUNT 32u
#define Map_J7_246_zona_adaptatsii_po_shumu_COUNT 256u
#define Map_J7_254_zona_kontrolya_detonatsii_COUNT 256u
#define Map_J7_255_zona_zapreta_obucheniya_detonatsii_COUNT 160u
#define Map_J7_256_nomer_zony_po_oborotam_drosselyu_COUNT 256u
#define Map_J7_258_faza_nachala_izmereniya_detonatsii_COUNT 32u
#define Map_J7_260_faza_okonchaniya_izmereniya_detonatsii_COUNT 32u
#define Map_J7_263_otnositelnyy_porog_detonatsii_COUNT 32u
#define Map_J7_265_porog_detonatsii_COUNT 32u
#define Map_J7_266_koeffitsient_perescheta_v_uroven_detonatsii_COUNT 128u
#define Map_J7_267_korrektsiya_koeffitsienta_perescheta_COUNT 256u
#define Map_J7_269_minimalnoe_vremya_mezhdu_tsiklami_detonatsii_COUNT 32u
#define Map_J7_271_period_vosstanovleniya_uoz_COUNT 32u
#define Map_J7_275_zona_regulirovaniya_po_drosselyu_COUNT 32u
#define Map_J7_276_zona_regulirovaniya_COUNT 256u
#define Map_J7_281_shag_izmeneniya_kr_pri_perekhode_COUNT 256u
#define Map_J7_282_shag_izmeneniya_kr_pri_tsentrirovanii_COUNT 39u
#define Map_J7_288_zaderzhka_regulirovaniya_lean_rich_COUNT 256u
#define Map_J7_289_zaderzhka_regulirovaniya_rich_lean_COUNT 256u
#define Map_J7_312_porog_vklyucheniya_lampy_COUNT 6u
#define Map_J7_313_porog_vyklyucheniya_lampy_COUNT 6u
#define Map_J7_315_zona_srabatyvaniya_po_oborotam_drosselyu_COUNT 256u
#define Map_J7_316_zona_srabatyvaniya_po_oborotam_davleniyu_COUNT 256u
#define Map_Injector_Voltage_Correction_16_COUNT 16u
#define Map_Coolant_ADC_Calibration_33_COUNT 33u
#define Map_J7_332_tarirovka_dtv_COUNT 17u
#define Map_J7_334_multiplikativnyy_koeff_korrektsii_gbc_po_temperature_vozdukha_COUNT 39u
#define Map_Throttle_Quantizer_101_COUNT 101u
#define Map_J7_342_polozhenie_otkrytogo_drosselya_tablitsa_COUNT 32u
#define Map_J7_343_polozhenie_zakrytogo_drosselya_tablitsa_COUNT 32u
#define Map_J7_353_imitator_davleniya_pri_otkaze_dad_COUNT 256u
#define Map_J7_356_kharakteristika_upravleniya_COUNT 17u
#define Map_J7_357_multiplikativnaya_korrektsiya_po_napryazheniyu_COUNT 16u
#define Map_J7_358_additivnaya_korrektsiya_po_napryazheniyu_COUNT 16u
#define Map_J7_360_pryamaya_kharakteristika_rkhkh_COUNT 32u
#define Map_J7_361_dinamika_razgona_rkhkh_COUNT 5u
#define Map_J7_385_vremya_pauzy_nagrevatelya_COUNT 16u
#define Map_J7_395_tarirovka_shdk_COUNT 256u
#define Map_J7_401_stepen_produvki_COUNT 256u
#define Map_Ignition_Dwell_16x16_COUNT 256u
#define Map_Ignition_Dwell_Paired_16x16_COUNT 256u
#define Map_J7_427_vremya_kontrolya_napryazheniya_COUNT 39u
#define Map_J7_435_ozhidaemaya_temperatura_og_v_rabochikh_rezhimakh_COUNT 32u
#define Map_J7_436_postoyannaya_vremeni_vypusknoy_truby_COUNT 32u
#define Map_J7_444_tarirovka_dtog_COUNT 256u
#define Map_J7_446_maksimalnoe_vremya_raboty_startera_COUNT 39u
#define Map_J7_447_oboroty_otklyucheniya_startera_COUNT 39u
#define Map_J7_448_vremya_raboty_startera_posle_poroga_otkl_COUNT 39u
#define Map_J7_452_tarirovka_dmrv_COUNT 256u
#define Map_Rpm_Quantizer_256_COUNT 256u
#define Map_J7_473_minimalnyy_obschiy_uroven_shuma_dlya_diagn_COUNT 32u
#define Map_J7_492_immitator_dpdz_pri_avarii_COUNT 256u
#define Map_J7_493_popravka_tsh_pri_avarii_dpdz_COUNT 256u
#define Map_Ignition_Emergency_16x16_COUNT 256u
#define Map_J7_495_tsiklovoe_napolnenie_pri_avarii_dmrv_COUNT 256u
#define Map_J7_496_korrektsiya_avariynogo_tsh_na_khkh_COUNT 39u
#define Map_J7_498_polozhenie_rkhkh_pri_otkaze_dpdz_COUNT 39u
#define Map_J7_499_raschetnaya_temperatura_pri_avarii_dtozh_COUNT 16u
#define Calibration_Scalar_J7_015_puskovoy_period_COUNT 1u
#define Calibration_Scalar_J7_016_chislo_taktov_s_bolshey_podachey_COUNT 1u
#define Calibration_Scalar_J7_018_tsilindrovoe_gbc_na_puske_COUNT 1u
#define Calibration_Scalar_J7_020_faza_vpryska_na_puske_COUNT 1u
#define Calibration_Scalar_J7_021_vremya_zaderzhki_sinkhronizatsii_COUNT 1u
#define Calibration_Scalar_J7_022_oboroty_nachala_vykhoda_iz_rezhima_puska_COUNT 1u
#define Calibration_Scalar_J7_024_vremya_raboty_benzonasosa_do_puska_COUNT 1u
#define Calibration_Scalar_J7_027_smeschenie_oborotov_khkh_posle_puska_COUNT 1u
#define Calibration_Scalar_J7_028_popravka_alf_obogaschenie_pri_puske_COUNT 1u
#define Calibration_Scalar_J7_031_vremya_blokirovaniya_rezhima_khkh_COUNT 1u
#define Calibration_Scalar_J7_037_temperatura_aktivatsii_uoz_pri_dvizhenii_COUNT 1u
#define Calibration_Scalar_J7_043_koeffitsient_1_perekhodnogo_rezhima_COUNT 1u
#define Calibration_Scalar_J7_044_koeffitsient_1_perekhodnogo_rezhima_kohdits_COUNT 1u
#define Calibration_Scalar_J7_045_koeffitsient_2_perekhodnogo_rezhima_COUNT 1u
#define Calibration_Scalar_J7_055_minimalnyy_raskhod_vozdukha_COUNT 1u
#define Calibration_Scalar_J7_056_temperatura_kholodnogo_puska_dlya_regulirovaniya_COUNT 1u
#define Calibration_Scalar_J7_057_ogranichenie_oshibki_p_regulyatora_COUNT 1u
#define Calibration_Scalar_J7_063_oshibka_zapreschayuschaya_regulirovanie_COUNT 1u
#define Calibration_Scalar_J7_065_maksimalnyy_raskhod_vozdukha_COUNT 1u
#define Calibration_Scalar_J7_066_zaderzhka_adaptatsii_rkhkh_goryachego_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_067_zaderzhka_adaptatsii_rkhkh_kholodnogo_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_070_zona_nechuvstvitelnosti_COUNT 1u
#define Calibration_Scalar_J7_071_proportsionalnyy_koeffitsient_1_COUNT 1u
#define Calibration_Scalar_J7_072_proportsionalnyy_koeffitsient_2_COUNT 1u
#define Calibration_Scalar_J7_073_minimalnoe_smeschenie_uoz_COUNT 1u
#define Calibration_Scalar_J7_074_maksimalnoe_smeschenie_uoz_COUNT 1u
#define Calibration_Scalar_J7_075_otklonenie_oborotov_dlya_blokirovki_integratora_COUNT 1u
#define Calibration_Scalar_J7_082_vremya_perekhoda_s_khkh_na_rabochie_rezhimy_COUNT 1u
#define Calibration_Scalar_J7_084_maksimalnoe_operezhenie_dinamicheskoy_korektsii_COUNT 1u
#define Calibration_Scalar_J7_085_chislo_tsiklov_d_k_uoz_na_razgone_COUNT 1u
#define Calibration_Scalar_J7_086_chislo_tsiklov_d_k_uoz_na_tormozhenii_COUNT 1u
#define Calibration_Scalar_J7_087_statsionarnost_po_oborotam_COUNT 1u
#define Calibration_Scalar_J7_089_koeffitsient_dinamicheskoy_korrektsii_tormozheniya_COUNT 1u
#define Calibration_Scalar_J7_090_maksimalnoe_zapazdyvanie_po_d_k_uoz_na_razgone_COUNT 1u
#define Calibration_Scalar_J7_091_maksimalnoe_operezhenie_po_d_k_uoz_na_tormozhenii_COUNT 1u
#define Calibration_Scalar_J7_098_nachalnaya_temperatura_progretogo_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_101_maks_skorost_obedneniya_smesi_COUNT 1u
#define Calibration_Scalar_J7_102_maks_skorost_obogascheniya_smesi_COUNT 1u
#define Calibration_Injector_Minimum_Time_Bytes_COUNT 2u
#define Calibration_Injector_Paired_Addition_COUNT 1u
#define Calibration_Scalar_J7_107_nachalnoe_znachenie_korrektsii_vremeni_vpryska_COUNT 1u
#define Calibration_Scalar_J7_113_ctatsionarnost_po_gbc_dlya_zapreta_raschetov_plenki_COUNT 1u
#define Calibration_Scalar_J7_126_zona_nechuvstvitelnosti_po_drosselyu_COUNT 1u
#define Calibration_Scalar_J7_127_koeffitsient_umensheniya_gtcdr_1_pri_obogaschenii_COUNT 1u
#define Calibration_Scalar_J7_128_koeffitsient_umensheniya_gtcdr_2_pri_obogaschenii_COUNT 1u
#define Calibration_Scalar_J7_130_ekstrapoliruyuschiy_koeffitsient_perescheta_gbc_dlya_obedneniya_COUNT 1u
#define Calibration_Scalar_J7_131_zona_nechuvstvitelnosti_po_drosselyu_COUNT 1u
#define Calibration_Scalar_J7_132_koeffitsient_umensheniya_gtcdl_1_pri_obednenii_COUNT 1u
#define Calibration_Scalar_J7_133_koeffitsient_umensheniya_gtcdl_2_pri_obednenii_COUNT 1u
#define Calibration_Scalar_J7_138_porog_nechuvstvitelnosti_po_skachku_davleniya_padenie_COUNT 1u
#define Calibration_Scalar_J7_139_koeffitsient_umensheniya_gtc_1_padenie_COUNT 1u
#define Calibration_Scalar_J7_140_porog_nechuvstvitelnosti_po_skachku_davleniya_statsionar_COUNT 1u
#define Calibration_Scalar_J7_141_koeffitsient_umensheniya_gtc_2_statsionarnost_COUNT 1u
#define Calibration_Scalar_J7_144_minimum_dlya_kvantovaniya_gbc_COUNT 1u
#define Calibration_Scalar_J7_145_shag_kvantovaniya_gbc_COUNT 1u
#define Calibration_Scalar_J7_146_maksimalnoe_gbc_COUNT 1u
#define Calibration_Scalar_J7_148_koeffitsient_dinamicheskoy_korrektsii_gbc_posle_puska_COUNT 1u
#define Calibration_Scalar_J7_149_vremya_deystviya_poslepuskovogo_k_d_k_gbc_COUNT 1u
#define Calibration_Scalar_J7_150_koeffitsient_dinamicheskoy_korrektsii_gbc_dlya_khkh_COUNT 1u
#define Calibration_Scalar_J7_151_koeffitsient_dinamicheskoy_korrektsii_gbc_COUNT 1u
#define Calibration_Scalar_J7_152_k_d_k_gbc_na_oborotakh_vyshe_5010_COUNT 1u
#define Calibration_Scalar_J7_154_chislo_tsiklov_dinamicheskoy_korrektsii_COUNT 1u
#define Calibration_Scalar_J7_166_koeffitsient_filtra_COUNT 1u
#define Calibration_Scalar_J7_167_koeffitsient_filtra_dlya_khkh_COUNT 1u
#define Calibration_Scalar_J7_172_koeffitsient_filtra_COUNT 1u
#define Calibration_Scalar_J7_180_ogranichenie_smescheniya_uoz_pri_oshibkakh_urovnya_shuma_COUNT 1u
#define Calibration_Scalar_J7_181_maks_skorost_izmeneniya_uoz_COUNT 1u
#define Calibration_Scalar_J7_182_period_skorosti_izmeneniya_uoz_COUNT 1u
#define Calibration_Scalar_J7_183_minimalnyy_realizuemyy_uoz_COUNT 1u
#define Calibration_Scalar_J7_184_maksimalnyy_realizuemyy_uoz_nomer_1_COUNT 1u
#define Calibration_Scalar_J7_185_maksimalnyy_realizuemyy_uoz_nomer_2_COUNT 1u
#define Calibration_Scalar_J7_186_uslovie_2_go_ogranicheniya_po_temperature_COUNT 1u
#define Calibration_Scalar_J7_187_uslovie_2_go_ogranicheniya_po_oborotam_khkh_COUNT 1u
#define Calibration_Scalar_J7_188_uslovie_2_go_ogranicheniya_po_skorosti_COUNT 1u
#define Calibration_Scalar_J7_189_korrektsiya_zaderzhki_uoz_pri_10240_ob_min_COUNT 1u
#define Calibration_Scalar_J7_191_temperatura_razresheniya_dinamicheskoy_korrektsii_COUNT 1u
#define Calibration_Scalar_J7_193_maksimalnoe_smeschenie_uoz_po_d_k_COUNT 1u
#define Calibration_Scalar_J7_196_minimalnaya_faza_vpryska_COUNT 1u
#define Calibration_Scalar_J7_197_maksimalnaya_faza_vpryska_COUNT 1u
#define Calibration_Scalar_J7_198_korrektsiya_zaderzhki_fazy_pri_10240_ob_min_COUNT 1u
#define Calibration_Scalar_J7_202_skorost_vkhoda_v_rezhim_launch_km_ch_COUNT 1u
#define Calibration_Scalar_J7_203_oboroty_blokirovki_vpryska_COUNT 1u
#define Calibration_Scalar_J7_206_koeffitsient_filtra_davleniya_COUNT 1u
#define Calibration_Scalar_J7_207_davlenie_blokirovki_vpryska_COUNT 1u
#define Calibration_Scalar_J7_208_oboroty_blokirovki_vpryska_COUNT 1u
#define Calibration_Cutoff_Entry_Threshold_COUNT 1u
#define Calibration_Cutoff_Resume_Threshold_COUNT 1u
#define Calibration_Scalar_J7_211_skorost_razresheniya_otklyucheniya_topliva_COUNT 1u
#define Calibration_Scalar_J7_212_temperatura_razresheniya_otklyucheniya_topliva_COUNT 1u
#define Calibration_Scalar_J7_213_temperatura_og_zapreta_otklyucheniya_topliva_COUNT 1u
#define Calibration_Scalar_J7_214_skorost_avtomobilya_dlya_zapreta_otklyucheniya_topliva_COUNT 1u
#define Calibration_Scalar_J7_215_hachalnaya_zaderzhka_otklyucheniya_toplivopodachi_COUNT 1u
#define Calibration_Scalar_J7_217_zaderzhka_korrektsii_uoz_pri_otklyuchenii_toplivopodachi_COUNT 1u
#define Calibration_Scalar_J7_218_korrektsiya_sostava_smesi_pri_vozobnovlenii_toplivopodachi_COUNT 1u
#define Calibration_Scalar_J7_219_skorost_izmeneniya_korrektsii_sostava_smesi_COUNT 1u
#define Calibration_Scalar_J7_231_perekhodnaya_zona_po_oborotam_nachalo_COUNT 1u
#define Calibration_Scalar_J7_232_perekhodnaya_zona_po_oborotam_konets_COUNT 1u
#define Calibration_Scalar_J7_233_perekhodnaya_zona_po_davleniyu_nachalo_COUNT 1u
#define Calibration_Scalar_J7_234_perekhodnaya_zona_po_davleniyu_konets_COUNT 1u
#define Calibration_Scalar_J7_241_min_porog_shuma_dlya_pereklyucheniya_attenyuatora_na_uvelichenie_COUNT 1u
#define Calibration_Scalar_J7_242_maks_porog_shuma_dlya_pereklyucheniya_attenyuatora_na_umenshenie_COUNT 1u
#define Calibration_Scalar_J7_243_nachalnyy_nomer_tochki_nastroyki_filtra_COUNT 1u
#define Calibration_Scalar_J7_247_nachalnyy_sredniy_uroven_shuma_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_248_porog_temperatury_dlya_aktivizatsii_kalibrovki_urovnya_shuma_COUNT 1u
#define Calibration_Scalar_J7_249_koeffitsient_obschego_filtra_shuma_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_250_porog_detektora_oshibki_nizkogo_urovnya_shuma_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_251_porog_sbrosa_oshibki_nizkogo_urovnya_shuma_COUNT 1u
#define Calibration_Scalar_J7_252_porog_detektora_oshibki_vysokogo_urovnya_shuma_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_253_porog_sbrosa_oshibki_vysokogo_urovnya_shuma_COUNT 1u
#define Calibration_Scalar_J7_257_nachalnaya_faza_nachala_izmereniya_detonatsii_COUNT 1u
#define Calibration_Scalar_J7_259_nachalnaya_faza_okonchaniya_izmereniya_detonatsii_COUNT 1u
#define Calibration_Scalar_J7_261_koeffitsient_potsilindrovogo_filtra_shuma_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_262_nachalnyy_otnositelnyy_porog_detonatsii_COUNT 1u
#define Calibration_Scalar_J7_264_nachalnyy_porog_detonatsii_COUNT 1u
#define Calibration_Scalar_J7_268_nachalnoe_minimalnoe_vremya_mezhdu_tsiklami_detonatsii_COUNT 1u
#define Calibration_Scalar_J7_270_nachalnyy_period_vosstanovleniya_uoz_COUNT 1u
#define Calibration_Scalar_J7_272_temperatura_vklyucheniya_kontrolya_detonatsii_COUNT 1u
#define Calibration_Scalar_J7_273_oboroty_otklyucheniya_kontrolya_detonatsii_COUNT 1u
#define Calibration_Scalar_J7_277_temperatura_vklyucheniya_regulirovaniya_COUNT 1u
#define Calibration_Scalar_J7_278_porog_temperatury_dlya_otklyucheniya_regulirovaniya_COUNT 1u
#define Calibration_Scalar_J7_279_chislo_stabilnykh_tsiklov_dlya_obucheniya_COUNT 1u
#define Calibration_Scalar_J7_280_temperatura_razresheniya_obucheniya_COUNT 1u
#define Calibration_Scalar_J7_283_zaderzhka_pri_pervom_tsentrirovanii_COUNT 1u
#define Calibration_Scalar_J7_284_zaderzhka_pri_posleduyuschem_tsentrirovanii_COUNT 1u
#define Calibration_Scalar_J7_285_dopusk_na_statsionarnost_dlya_obucheniya_COUNT 1u
#define Calibration_Scalar_J7_286_gradient_tablitsy_obucheniya_COUNT 1u
#define Calibration_Scalar_J7_287_tsiklovaya_zaderzhka_pri_regulirovanii_COUNT 1u
#define Calibration_Scalar_J7_291_zaderzhka_po_dopolnitelnomu_toplivu_COUNT 1u
#define Calibration_Scalar_J7_292_zaderzhka_posle_otsechki_COUNT 1u
#define Calibration_Scalar_J7_293_tsiklovaya_zaderzhka_COUNT 1u
#define Calibration_Scalar_J7_294_tsiklovaya_zaderzhka_na_khkh_COUNT 1u
#define Calibration_Scalar_J7_295_chislo_oprosov_shdk_COUNT 1u
#define Calibration_Scalar_J7_296_porog_nechuvstvitelnosti_COUNT 1u
#define Calibration_Scalar_J7_300_temperatura_peregretogo_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_302_oboroty_blokirovki_vpryska_COUNT 1u
#define Calibration_Scalar_J7_303_delta_indikatsii_otsechki_lampoy_ce_COUNT 1u
#define Calibration_Scalar_J7_304_delta_gasheniya_lampy_ce_COUNT 1u
#define Calibration_Scalar_J7_309_temperatura_vklyucheniya_COUNT 1u
#define Calibration_Scalar_J7_310_temperatura_vyklyucheniya_COUNT 1u
#define Calibration_Scalar_J7_318_temperatura_vklyucheniya_ventilyatora_COUNT 1u
#define Calibration_Scalar_J7_319_temperatura_vyklyucheniya_ventilyatora_COUNT 1u
#define Calibration_Scalar_J7_320_zaderzhka_vklyucheniya_ventilyatora_COUNT 1u
#define Calibration_Scalar_J7_321_smeschenie_rkhkh_pri_vklyucheniya_ventilyatora_COUNT 1u
#define Calibration_Injector_Static_Coefficient_Bytes_COUNT 2u
#define Calibration_Scalar_J7_325_staticheskaya_proizvoditelnost_forsunki_ne_ispolzuetsya_COUNT 1u
#define Calibration_Scalar_J7_329_zaderzhka_kontrolya_temperatury_dvigatelya_posle_puska_COUNT 1u
#define Calibration_Scalar_J7_330_koeffitsient_kvantovaniya_dtozh_COUNT 1u
#define Calibration_Scalar_J7_333_zaderzhka_kontrolya_temperatury_vozdukha_posle_puska_COUNT 1u
#define Calibration_Scalar_J7_336_nachalnoe_polozhenie_dpdz_COUNT 1u
#define Calibration_Scalar_J7_337_shirina_polosy_adaptatsii_dpdz_COUNT 1u
#define Calibration_Scalar_J7_338_koeffitsient_tarirovki_dpdz_COUNT 1u
#define Calibration_Scalar_J7_340_maksimalnoe_polozhenie_drosselya_COUNT 1u
#define Calibration_Scalar_J7_341_skorost_izmeneniya_polozheniya_drosselya_COUNT 1u
#define Calibration_Scalar_J7_345_haklon_kharakteristiki_dad_COUNT 1u
#define Calibration_Scalar_J7_346_smeschenie_kharakteristiki_dad_COUNT 1u
#define Calibration_Scalar_J7_347_minimum_dlya_kvantovaniya_davleniya_COUNT 1u
#define Calibration_Scalar_J7_348_diapazon_kvantovaniya_davleniya_COUNT 1u
#define Calibration_Scalar_J7_349_tsilindrovyy_obem_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_351_min_napryazhenie_atsp_dad_dlya_diagnostiki_COUNT 1u
#define Calibration_Scalar_J7_352_maks_napryazhenie_atsp_dad_dlya_diagnostiki_COUNT 1u
#define Calibration_Scalar_J7_359_maksimalnaya_skorost_zakrytiya_COUNT 1u
#define Calibration_Scalar_J7_362_kolichestvo_shagov_razgona_ostanovki_COUNT 1u
#define Calibration_Scalar_J7_363_napravlenie_dvizheniya_rkhkh_COUNT 1u
#define Calibration_Scalar_J7_364_minimalnoe_polozhenie_rkhkh_COUNT 1u
#define Calibration_Scalar_J7_365_minimalnoe_polozhenie_rkhkh_pri_dvizhenii_COUNT 1u
#define Calibration_Idle_Max_Steps_COUNT 1u
#define Calibration_Scalar_J7_367_maksimalnoe_polozhenie_rkhkh_kholodnogo_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_368_maksimalnoe_polozhenie_rkhkh_dlya_sinkhronizatsii_COUNT 1u
#define Calibration_Scalar_J7_370_temperatura_vklyucheniya_ventilyatora_COUNT 1u
#define Calibration_Scalar_J7_371_temperatura_vyklyucheniya_ventilyatora_COUNT 1u
#define Calibration_Scalar_J7_372_zaderzhka_vklyucheniya_ventilyatora_COUNT 1u
#define Calibration_Scalar_J7_373_smeschenie_rkhkh_pri_vklyucheniya_ventilyatora_COUNT 1u
#define Calibration_Scalar_J7_375_nizhniy_porog_skorosti_priznaka_dvizheniya_COUNT 1u
#define Calibration_Scalar_J7_376_verkhniy_porog_skorosti_priznaka_dvizheniya_COUNT 1u
#define Calibration_Scalar_J7_377_chislo_impulsov_u_dsa_COUNT 1u
#define Calibration_Scalar_J7_379_vremya_progreva_pri_nizkoy_temperature_COUNT 1u
#define Calibration_Scalar_J7_380_vremya_progreva_pri_vysokoy_temperature_COUNT 1u
#define Calibration_Scalar_J7_381_temperatura_izmeneniya_vremeni_progreva_COUNT 1u
#define Calibration_Scalar_J7_382_temperatura_og_dlya_otklyucheniya_nagrevatelya_COUNT 1u
#define Calibration_Scalar_J7_383_temperatura_ozh_dlya_razresheniya_otklyucheniya_nagrevatelya_COUNT 1u
#define Calibration_Scalar_J7_384_vremya_vklyucheniya_nagrevatelya_COUNT 1u
#define Calibration_Scalar_J7_386_minimalnoe_napryazhenie_gotovnosti_COUNT 1u
#define Calibration_Scalar_J7_387_maksimalnoe_napryazhenie_gotovnosti_COUNT 1u
#define Calibration_Scalar_J7_388_zaderzhka_gotovnosti_COUNT 1u
#define Calibration_Scalar_J7_389_maksimalnoe_vremya_raboty_podogrevatelya_do_gotovnosti_COUNT 1u
#define Calibration_Scalar_J7_390_napryazhenie_pereklyucheniya_lean_rich_COUNT 1u
#define Calibration_Scalar_J7_391_napryazhenie_pereklyucheniya_rich_lean_COUNT 1u
#define Calibration_Scalar_J7_392_napryazhenie_pereklyucheniya_lean_rich_2_COUNT 1u
#define Calibration_Scalar_J7_393_napryazhenie_pereklyucheniya_rich_lean_2_COUNT 1u
#define Calibration_Scalar_J7_397_vremya_kholodnoy_produvki_COUNT 1u
#define Calibration_Scalar_J7_398_vremya_goryachey_produvki_COUNT 1u
#define Calibration_Scalar_J7_399_vremya_mezhdu_produvkami_COUNT 1u
#define Calibration_Scalar_J7_400_temperatura_kholodnoy_produvki_COUNT 1u
#define Calibration_Scalar_J7_406_nachalnoe_smeschenie_oborotov_pri_vklyuchenii_konditsionera_COUNT 1u
#define Calibration_Scalar_J7_407_minimalnoe_smeschenie_oborotov_pri_konditsionirovanii_COUNT 1u
#define Calibration_Scalar_J7_408_shag_umensheniya_ustavki_oborotov_pri_konditsionirovanii_COUNT 1u
#define Calibration_Scalar_J7_409_minimalnoe_polozhenie_rkhkh_pri_konditsionirovanii_COUNT 1u
#define Calibration_Scalar_J7_410_smeschenie_rkhkh_pri_vklyuchenii_konditsionera_COUNT 1u
#define Calibration_Scalar_J7_411_dopolnitelnoe_smeschenie_rkhkh_COUNT 1u
#define Calibration_Scalar_J7_412_temperatura_vklyucheniya_dopolnitelnogo_smescheniya_rkhkh_COUNT 1u
#define Calibration_Scalar_J7_413_zaderzhka_adaptatsii_khkh_pri_vkl_konditsionera_COUNT 1u
#define Calibration_Scalar_J7_414_zaderzhka_vklyucheniya_posle_puska_dvigatelya_COUNT 1u
#define Calibration_Scalar_J7_415_zaderzhka_otklyucheniya_konditsionera_COUNT 1u
#define Calibration_Scalar_J7_416_granitsa_otklyucheniya_po_drosselyu_COUNT 1u
#define Calibration_Scalar_J7_417_granitsa_vklyucheniya_po_drosselyu_COUNT 1u
#define Calibration_Scalar_J7_418_temperatura_zapreta_vklyucheniya_konditsionera_COUNT 1u
#define Calibration_Scalar_J7_419_temperatura_prinuditelnogo_otklyucheniya_konditsionera_COUNT 1u
#define Calibration_Scalar_J7_420_skorost_prinuditelnogo_otklyucheniya_konditsionera_COUNT 1u
#define Calibration_Scalar_J7_421_maksimalnoe_vremya_nepreryvnoy_raboty_konditsionera_COUNT 1u
#define Calibration_Scalar_J7_422_skorost_vozobnovleniya_konditsionirovaniya_COUNT 1u
#define Calibration_Scalar_J7_424_smeschenie_pri_kvantovanii_napryazheniya_COUNT 1u
#define Calibration_Scalar_J7_425_koeffitsient_kvantovaniya_napryazheniya_COUNT 1u
#define Calibration_Scalar_J7_426_napryazhenie_otklyucheniya_pitaniya_COUNT 1u
#define Calibration_Scalar_J7_428_vremya_kontrolya_2_napryazheniya_pitaniya_COUNT 1u
#define Calibration_Scalar_J7_429_zaderzhka_otklyucheniya_pitaniya_COUNT 1u
#define Calibration_Scalar_J7_430_vremya_zaderzhki_otklyucheniya_pitaniya_COUNT 1u
#define Calibration_Scalar_J7_431_napryazhenie_otklyucheniya_nagruzok_pri_otkaze_rr_COUNT 1u
#define Calibration_Scalar_J7_433_ozhidaemaya_temperatura_og_v_rezhime_otsechki_topliva_COUNT 1u
#define Calibration_Scalar_J7_434_ozhidaemaya_temperatura_og_v_tochke_rosy_COUNT 1u
#define Calibration_Scalar_J7_437_nizhniy_porog_temperatury_ozh_dlya_tochki_rosy_COUNT 1u
#define Calibration_Scalar_J7_438_verkhniy_porog_temperatury_ozh_dlya_tochki_rosy_COUNT 1u
#define Calibration_Scalar_J7_439_porog_1_summarnoy_massy_vozdukha_dlya_tochki_rosy_COUNT 1u
#define Calibration_Scalar_J7_440_porog_2_summarnoy_massy_vozdukha_dlya_tochki_rosy_COUNT 1u
#define Calibration_Scalar_J7_441_temperatura_og_dlya_zaschity_neytralizatora_COUNT 1u
#define Calibration_Scalar_J7_442_korrektsiya_sostava_smesi_dlya_zaschity_neytralizatora_COUNT 1u
#define Calibration_Scalar_J7_450_tsiklovaya_dobavka_vremeni_vpryska_dlya_immitatora_COUNT 1u
#define Calibration_Scalar_J7_451_ves_1_impulsa_drt_v_edenitsakh_vremeni_vpryska_COUNT 1u
#define Calibration_Scalar_J7_453_vremya_analiza_sostoyaniya_klyucha_zazhiganiya_COUNT 1u
#define Calibration_Scalar_J7_455_koeffitsient_kvantovaniya_mrv_na_32_COUNT 1u
#define Calibration_Scalar_J7_457_minimalnyy_raskhod_vozdukha_dlya_diagnostiki_dmrv_COUNT 1u
#define Calibration_Scalar_J7_458_maksimalnyy_raskhod_vozdukha_dlya_diagnostiki_dmrv_COUNT 1u
#define Calibration_Scalar_J7_459_min_napryazhenie_atsp_dtozh_dlya_diagnostiki_COUNT 1u
#define Calibration_Scalar_J7_460_maks_napryazhenie_atsp_dtozh_dlya_diagnostiki_COUNT 1u
#define Calibration_Scalar_J7_461_min_napryazhenie_atsp_dtv_dlya_diagnostiki_COUNT 1u
#define Calibration_Scalar_J7_462_maks_napryazhenie_atsp_dtv_dlya_diagnostiki_COUNT 1u
#define Calibration_Scalar_J7_463_minimalnoe_napryazhenie_dpdz_COUNT 1u
#define Calibration_Scalar_J7_464_maksimalnoe_napryazhenie_dpdz_COUNT 1u
#define Calibration_Scalar_J7_465_period_dlya_diagnostiki_dpdz_COUNT 1u
#define Calibration_Scalar_J7_466_nomer_rezhimnoy_tochki_po_rpm_dlya_diagnostiki_dsa_COUNT 1u
#define Calibration_Scalar_J7_467_nomer_rezhimnoy_tochki_po_gbc_dlya_diagnostiki_dsa_COUNT 1u
#define Calibration_Scalar_J7_468_vremya_dlya_diagnostiki_dsa_COUNT 1u
#define Calibration_Scalar_J7_469_min_napryazhenie_atsp_dk_dlya_diagnostiki_COUNT 1u
#define Calibration_Scalar_J7_470_maks_napryazhenie_atsp_dk_dlya_diagnostiki_COUNT 1u
#define Calibration_Scalar_J7_471_minimalnoe_napryazhenie_bortovoy_seti_COUNT 1u
#define Calibration_Scalar_J7_472_maksimalnoe_napryazhenie_bortovoy_seti_COUNT 1u
#define Calibration_Scalar_J7_474_maks_vremya_neakt_dk_diag_nagrevatelya_COUNT 1u
#define Calibration_Scalar_J7_475_period_diagnostiki_nagrevatelya_dk_COUNT 1u
#define Calibration_Scalar_J7_476_period_diagnostiki_rkhkh_COUNT 1u
#define Calibration_Scalar_J7_477_porog_napr_dlya_zapreta_diagn_rkhkh_COUNT 1u
#define Calibration_Scalar_J7_478_period_diagnostiki_rele_benzonasosa_COUNT 1u
#define Calibration_Scalar_J7_479_period_diagn_rele_ventilyatora_okhlazhdeniya_COUNT 1u
#define Calibration_Scalar_J7_480_vremya_dlya_fiksatsii_oshibki_dk_COUNT 1u
#define Calibration_Scalar_J7_481_period_diagn_oshibki_nizkogo_urovnya_dk_COUNT 1u
#define Calibration_Scalar_J7_482_period_diagn_oshibki_vysokogo_urovnya_dk_COUNT 1u
#define Calibration_Scalar_J7_483_period_diagnostiki_urovnya_bort_napryazheniya_COUNT 1u
#define Calibration_Scalar_J7_484_smeschenie_napr_dmrv_dlya_diagnostiki_dpkv_COUNT 1u
#define Calibration_Scalar_J7_485_period_dlya_diagnostiki_dpkv_COUNT 1u
#define Calibration_Scalar_J7_486_porog_zapreta_diagnostiki_datchika_faz_COUNT 1u
#define Calibration_Scalar_J7_487_vremya_do_gasheniya_lampy_ce_pri_vkl_zazhiganiya_COUNT 1u
#define Calibration_Scalar_J7_489_period_otpravki_soobscheniy_COUNT 1u
#define Calibration_Scalar_J7_491_sostav_smesi_v_avariynom_rezhime_COUNT 1u
#define Calibration_Scalar_J7_497_gb_pri_odnovremennom_otkaze_dmrv_i_dpdz_COUNT 1u
#define Calibration_Scalar_J7_500_raschetnaya_temperatura_pri_avarii_dtv_COUNT 1u
#define Calibration_Scalar_J7_501_koeffitsient_dinamicheskoy_korrektsii_uacc_COUNT 1u
#define Calibration_Scalar_J7_502_napryazhenie_1_bortovoy_seti_pri_oshibke_COUNT 1u
#define Calibration_Scalar_J7_503_napryazhenie_2_bortovoy_seti_pri_oshibke_COUNT 1u
#define Calibration_Scalar_J7_504_granichnye_oboroty_vybora_napryazheniya_pri_oshibke_COUNT 1u
uint16_t Calibration_Fixed_MAF_Read(uint8_t index);
extern __code __at (0x6002) const uint8_t openj7_ctp_signature[12];
extern __code __at (0x6020) const uint8_t openj7_ctp_vehicle_identifier[8];
extern __code __at (0x6030) const uint8_t openj7_ctp_programming_date[10];
extern __code __at (0x6040) const uint8_t openj7_ctp_blank_supplier_number[4];
extern __code __at (0x8042) const uint8_t openj7_ctp_openolt_signature[8];
#define Map_Firing_Order_COUNT 4u
extern __code const uint8_t Map_Firing_Order[4];
#define Sync_Crank_TDC_Tooth_COUNT 1u
extern __code const uint8_t Sync_Crank_TDC_Tooth[1];
#define Sync_Cam_Marker_Tooth_COUNT 1u
extern __code const uint8_t Sync_Cam_Marker_Tooth[1];
#endif
