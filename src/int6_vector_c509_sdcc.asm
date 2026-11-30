; INT6 vector bridge. Preserve bank-3 R4:R7 outside the C call: R4:R5 carry
; the live interval and R6:R7 carry the event slot/dispatch state.

	.module openj7_int6_vector_c509
	.globl _openj7_int6_vector_dispatch_c509
	.globl _openj7_int6_vector_entry
	.globl _OPENJ7_INT6_VECTOR_STATE

	.area CSEG (CODE)

_openj7_int6_vector_entry::
	push 0xD0
	push 0xE0
	push 0xF0
	mov 0xD0,#0x18
	push 0x92
	mov 0x92,#0x05

	mov dptr,#_OPENJ7_INT6_VECTOR_STATE
	mov a,r6
	movx @dptr,a
	inc dptr
	mov a,r7
	movx @dptr,a
	inc dptr
	mov a,r4
	movx @dptr,a
	inc dptr
	mov a,r5
	movx @dptr,a

	lcall _openj7_int6_vector_dispatch_c509

	mov dptr,#_OPENJ7_INT6_VECTOR_STATE
	movx a,@dptr
	mov r6,a
	inc dptr
	movx a,@dptr
	mov r7,a
	inc dptr
	movx a,@dptr
	mov r4,a
	inc dptr
	movx a,@dptr
	mov r5,a

	pop 0x92
	pop 0xF0
	pop 0xE0
	pop 0xD0
	reti
