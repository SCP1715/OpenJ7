; Preserve J7 application IDATA 0x91..0xC3 in on-chip XRAM before using that
; upper IDATA window for the C return stack. The stack starts at 0x90.

	.area HOME    (CODE)
	.area CSEG    (CODE)
	.area GSINIT0 (CODE)
	.area GSINIT1 (CODE)
	.area GSINIT2 (CODE)
	.area GSINIT3 (CODE)
	.area GSINIT4 (CODE)
	.area GSINIT5 (CODE)
	.area GSINIT  (CODE)
	.area GSFINAL (CODE)

	.globl __sdcc_program_startup
	.globl ___sdcc_external_startup

	.area GSINIT0 (CODE)

__sdcc_gsinit_startup::
	clr	0xAF
	mov	0xB1, #0x00
	mov	r0, #0x91
	mov	r7, #0x33
	mov	dptr, #0xFF00
__sdcc_copy_legacy_idata:
	mov	a, @r0
	movx	@dptr, a
	inc	r0
	inc	dptr
	djnz	r7, __sdcc_copy_legacy_idata
	mov	sp, #0x90

	.area GSINIT2 (CODE)

	lcall	___sdcc_external_startup
	mov	a, dpl
	jz	__sdcc_init_data
	ljmp	__sdcc_program_startup
__sdcc_init_data:
