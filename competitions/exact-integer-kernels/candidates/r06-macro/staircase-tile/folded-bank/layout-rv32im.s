	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	flat_sigmoid
	.p2align	2
	.type	flat_sigmoid,@function
flat_sigmoid:
	lui	a1, 790192
	add	a0, a0, a1
	srli	a1, a0, 13
	beqz	a1, .LBB0_2
	li	a0, 0
	ret
.LBB0_2:
	lui	a1, 1048543
	lui	a2, 2193
	addi	a1, a1, -1257
	addi	a2, a2, 424
	mul	a1, a0, a1
	add	a1, a1, a2
	lui	a2, 118
	addi	a2, a2, -1050
	srai	a1, a1, 25
	add	a1, a1, a2
	lui	a2, 57
	mul	a0, a1, a0
	lui	a1, 258628
	addi	a2, a2, -1289
	add	a0, a0, a2
	srli	a0, a0, 21
	addi	a1, a1, -1122
	add	a0, a0, a1
	ret
.Lfunc_end0:
	.size	flat_sigmoid, .Lfunc_end0-flat_sigmoid

	.globl	bank_sigmoid
	.p2align	2
	.type	bank_sigmoid,@function
bank_sigmoid:
	lui	a1, 790192
	add	a0, a0, a1
	srli	a1, a0, 23
	li	a2, 2
	bltu	a2, a1, .LBB1_4
	slli	a0, a0, 9
	srli	a0, a0, 9
	srli	a2, a0, 13
	bnez	a2, .LBB1_4
	beqz	a1, .LBB1_5
	li	a2, 5
	beq	a1, a2, .LBB1_5
.LBB1_4:
	li	a0, 0
	ret
.LBB1_5:
	li	a2, 20
	lui	a3, %hi(bank)
	addi	a3, a3, %lo(bank)
	mul	a1, a1, a2
	add	a1, a3, a1
	lw	a2, 0(a1)
	lw	a3, 4(a1)
	lw	a4, 8(a1)
	lw	a5, 12(a1)
	lw	a1, 16(a1)
	slli	a6, a3, 13
	srli	a3, a3, 19
	mul	a4, a4, a0
	srli	a6, a6, 13
	add	a4, a4, a5
	sra	a3, a4, a3
	add	a3, a3, a6
	mul	a0, a3, a0
	add	a0, a0, a1
	srli	a0, a0, 21
	add	a0, a0, a2
	ret
.Lfunc_end1:
	.size	bank_sigmoid, .Lfunc_end1-bank_sigmoid

	.globl	flat_tanh
	.p2align	2
	.type	flat_tanh,@function
flat_tanh:
	slli	a1, a0, 1
	srli	a1, a1, 1
	lui	a2, 786096
	add	a1, a1, a2
	srli	a2, a1, 13
	beqz	a2, .LBB2_2
	li	a0, 0
	ret
.LBB2_2:
	lui	a2, 1048539
	lui	a3, 524288
	and	a0, a0, a3
	lui	a3, 236
	addi	a2, a2, -1491
	addi	a3, a3, -205
	mul	a2, a1, a2
	add	a2, a2, a3
	lui	a3, 76
	addi	a3, a3, 1564
	srai	a2, a2, 21
	add	a2, a2, a3
	lui	a3, 206
	mul	a1, a2, a1
	lui	a2, 260019
	addi	a3, a3, 1570
	add	a1, a1, a3
	srli	a1, a1, 21
	or	a0, a1, a0
	addi	a1, a2, -442
	add	a0, a0, a1
	ret
.Lfunc_end2:
	.size	flat_tanh, .Lfunc_end2-flat_tanh

	.globl	bank_tanh
	.p2align	2
	.type	bank_tanh,@function
bank_tanh:
	slli	a1, a0, 1
	lui	a3, 790192
	srli	a1, a1, 1
	add	a3, a1, a3
	srli	a1, a3, 23
	li	a2, 2
	bgeu	a2, a1, .LBB3_2
	li	a0, 0
	ret
.LBB3_2:
	slli	a2, a3, 9
	srli	a2, a2, 9
	srli	a4, a2, 13
	li	a1, 0
	bnez	a4, .LBB3_5
	lui	a4, 6144
	and	a3, a3, a4
	lui	a4, 4096
	bne	a3, a4, .LBB3_5
	lui	a1, 1048539
	lui	a3, 524288
	and	a0, a0, a3
	lui	a3, 236
	addi	a1, a1, -1491
	addi	a3, a3, -205
	mul	a1, a2, a1
	add	a1, a1, a3
	lui	a3, 76
	addi	a3, a3, 1564
	srai	a1, a1, 21
	add	a1, a1, a3
	lui	a3, 206
	mul	a1, a1, a2
	lui	a2, 260019
	addi	a3, a3, 1570
	add	a1, a1, a3
	srli	a1, a1, 21
	or	a0, a1, a0
	addi	a1, a2, -442
	add	a1, a0, a1
.LBB3_5:
	mv	a0, a1
	ret
.Lfunc_end3:
	.size	bank_tanh, .Lfunc_end3-bank_tanh

	.globl	integral_2mul_unsafe
	.p2align	2
	.type	integral_2mul_unsafe,@function
integral_2mul_unsafe:
	lui	a2, 260511
	add	a1, a0, a2
	srli	a3, a1, 12
	beqz	a3, .LBB4_2
	li	a0, 0
	ret
.LBB4_2:
	addi	a2, a2, 32
	lui	a3, 788065
	lui	a4, 225
	add	a2, a0, a2
	sub	a0, a0, a3
	lui	a3, 44
	addi	a4, a4, 80
	mul	a1, a1, a4
	lui	a4, 249360
	addi	a3, a3, -1377
	srli	a2, a2, 6
	add	a1, a1, a3
	slli	a3, a2, 5
	sub	a3, a3, a0
	mul	a0, a2, a3
	slli	a0, a0, 4
	add	a0, a1, a0
	srli	a0, a0, 18
	addi	a1, a4, 1274
	sub	a0, a1, a0
	ret
.Lfunc_end4:
	.size	integral_2mul_unsafe, .Lfunc_end4-integral_2mul_unsafe

	.globl	integral_exact
	.p2align	2
	.type	integral_exact,@function
integral_exact:
	lui	a2, 260511
	add	a1, a0, a2
	srli	a3, a1, 12
	beqz	a3, .LBB5_2
	li	a0, 0
	ret
.LBB5_2:
	addi	a2, a2, 32
	lui	a3, 14
	lui	a4, 8
	lui	a5, 540990
	lui	a6, 715390
	lui	a7, 333186
	lui	t0, 16
	add	a2, a0, a2
	addi	a3, a3, 229
	addi	a4, a4, 936
	addi	a5, a5, 229
	addi	a6, a6, 2021
	addi	a7, a7, -2022
	srli	a2, a2, 6
	mul	a3, a1, a3
	addi	t1, a4, 107
	mul	a5, a1, a5
	sltu	a3, a5, a3
	add	a6, a5, a6
	sltu	a5, a7, a5
	slli	a7, a2, 5
	mul	t1, a1, t1
	sub	a1, a1, a7
	lui	a7, 516403
	addi	t0, t0, -8
	addi	a7, a7, 1274
	addi	t0, t0, 7
	srli	t1, t1, 16
	add	a3, a3, a5
	mul	a1, a1, a2
	add	a3, a3, t1
	and	a2, a1, t0
	srli	a1, a1, 16
	mul	a5, a2, a4
	mul	a4, a1, a4
	slli	t0, a2, 1
	sub	a1, a1, a0
	add	a2, t0, a2
	srli	a0, a5, 16
	slli	a5, a5, 16
	slli	t0, a1, 1
	sub	a1, a1, a3
	add	a2, a2, a4
	srli	a5, a5, 16
	add	a1, t0, a1
	add	a0, a2, a0
	srli	a2, a0, 16
	slli	a0, a0, 16
	or	a0, a0, a5
	add	a1, a1, a2
	sltu	a0, a6, a0
	add	a1, a1, a7
	add	a0, a1, a0
	ret
.Lfunc_end5:
	.size	integral_exact, .Lfunc_end5-integral_exact

	.type	bank,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
bank:
	.word	1059339166
	.word	13589478
	.word	4294830871
	.word	8982952
	.word	232183
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.word	1065037382
	.word	11322908
	.word	4294814253
	.word	966451
	.word	845346
	.size	bank, 120

	.section	".note.GNU-stack","",@progbits
