	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	sq3_exp
	.p2align	2
	.type	sq3_exp,@function
sq3_exp:
	slli	a5, a0, 1
	srli	a5, a5, 1
	lui	a1, 798720
	add	a1, a5, a1
	srli	a1, a1, 26
	bnez	a1, .LBB0_3
	addi	sp, sp, -16
	sw	s0, 12(sp)
	slli	a3, a0, 9
	lui	a1, 2048
	srli	a5, a5, 23
	li	a6, 134
	lui	a7, 1
	lui	a4, 32768
	srai	a0, a0, 31
	lui	t0, 685167
	lui	t1, 8
	lui	t3, 3
	li	a2, 545
	li	t4, 82
	li	t2, 1826
	lui	t5, 5
	srli	t6, a3, 9
	addi	s0, a5, -119
	sub	a6, a6, a5
	addi	a3, a7, 456
	addi	a7, t0, 1028
	addi	a5, t1, -1
	addi	t0, t3, -1440
	addi	t1, t5, -395
	or	a1, t6, a1
	addi	t3, a3, 1357
	addi	t5, a5, -1511
	srl	a6, a1, a6
	sll	t6, a1, s0
	mul	a1, a6, t3
	add	a1, a1, a4
	srli	a1, a1, 28
	mul	a4, a1, a7
	add	a4, a4, t6
	xor	a4, a4, a0
	sub	a7, a4, a0
	srai	a4, a7, 31
	xor	a6, a7, a4
	sub	a6, a6, a4
	srli	t3, a6, 15
	and	t6, a6, a5
	srli	a6, a6, 5
	mul	s0, t3, t3
	mul	t3, t3, t6
	mul	t4, a6, t4
	srli	a6, t3, 14
	add	s0, a6, s0
	srli	a6, s0, 1
	srli	s0, s0, 16
	and	t3, a6, a5
	mul	t5, s0, t5
	mul	t6, t3, t0
	add	t5, t6, t5
	addi	t6, a3, 1601
	mul	t0, s0, t0
	mul	t3, t3, s0
	mul	s0, s0, s0
	srli	t3, t3, 14
	add	t3, t3, s0
	srli	s0, a7, 31
	add	s0, s0, a7
	srli	t5, t5, 15
	add	t0, t5, t0
	srli	t5, t3, 16
	slli	t3, t3, 16
	srli	t0, t0, 1
	srli	t3, t3, 17
	add	a7, t0, a7
	mul	t0, t5, a2
	mul	t6, t5, t6
	mul	t1, t5, t1
	mul	t5, t5, t2
	mul	a2, t3, a2
	mul	t2, t3, t2
	add	a2, a2, t6
	li	t3, 222
	add	t1, t2, t1
	lui	t2, 524288
	srli	a2, a2, 15
	add	a2, a2, t0
	li	t0, 64
	srli	t1, t1, 15
	add	t1, t1, t5
	li	t5, 128
	srli	t4, t4, 26
	srli	a2, a2, 1
	srli	t1, t1, 1
	add	a2, a7, a2
	add	t1, s0, t1
	xor	a2, a2, a4
	sub	a2, a2, a4
	srli	a7, a2, 15
	and	a2, a2, a5
	mul	t6, a7, a7
	mul	a2, a7, a2
	srli	a2, a2, 14
	add	a2, a2, t6
	srli	a7, a2, 1
	srli	a2, a2, 2
	sub	a6, a7, a6
	add	a2, t1, a2
	xor	a6, a6, a4
	add	a2, a2, t2
	sub	a6, a6, a4
	srli	a7, a6, 15
	and	a5, a6, a5
	mul	a6, a7, t3
	mul	a3, a7, a3
	mul	a5, a5, t3
	add	a3, a3, a5
	srli	a3, a3, 15
	add	a3, a3, a6
	srli	a3, a3, 1
	add	a3, a3, t4
	xor	a3, a3, a4
	add	a2, a2, a3
	srli	a3, a2, 31
	sll	a4, t0, a3
	sll	a5, t5, a3
	add	a2, a4, a2
	addi	a4, a5, -1
	addi	a6, a2, -15
	and	a4, a6, a4
	addi	a5, a5, -30
	lw	s0, 12(sp)
	addi	sp, sp, 16
	bgeu	a4, a5, .LBB0_3
	addi	a4, a3, 7
	xor	a1, a1, a0
	sub	a1, a1, a0
	li	a0, 24
	sub	a0, a0, a3
	li	a3, -1
	srl	a2, a2, a4
	slli	a1, a1, 23
	sll	a0, a3, a0
	add	a0, a1, a0
	add	a0, a0, a2
	lui	a1, 260096
	add	a0, a0, a1
	ret
.LBB0_3:
	li	a0, 0
	ret
.Lfunc_end0:
	.size	sq3_exp, .Lfunc_end0-sq3_exp

	.globl	sq3_reduced
	.p2align	2
	.type	sq3_reduced,@function
sq3_reduced:
	srli	a2, a0, 31
	srai	a1, a0, 31
	lui	a4, 8
	lui	a6, 3
	li	a3, 545
	lui	a5, 1
	li	a7, 82
	li	t0, 1826
	xor	t1, a0, a1
	addi	a4, a4, -1
	addi	t2, a6, -1440
	sub	a6, t1, a1
	addi	t1, a4, -1511
	srli	t3, a6, 15
	and	t4, a6, a4
	srli	a6, a6, 5
	mul	t5, t3, t3
	mul	t3, t3, t4
	mul	a7, a6, a7
	srli	a6, t3, 14
	add	t5, a6, t5
	srli	a6, t5, 1
	srli	t3, t5, 16
	and	t4, a6, a4
	mul	t1, t3, t1
	mul	t5, t4, t2
	add	t1, t5, t1
	lui	t5, 5
	addi	a5, a5, 456
	addi	t5, t5, -395
	add	a2, a2, a0
	mul	t2, t3, t2
	mul	t4, t4, t3
	mul	t3, t3, t3
	srli	t4, t4, 14
	add	t3, t4, t3
	addi	t4, a5, 1601
	srli	t1, t1, 15
	add	t1, t1, t2
	srli	t2, t3, 16
	slli	t3, t3, 16
	srli	t1, t1, 1
	srli	t3, t3, 17
	add	a0, t1, a0
	mul	t1, t2, a3
	mul	t4, t2, t4
	mul	t5, t2, t5
	mul	t2, t2, t0
	mul	a3, t3, a3
	mul	t0, t3, t0
	add	a3, a3, t4
	li	t3, 222
	add	t0, t0, t5
	lui	t4, 524288
	srli	a7, a7, 26
	srli	a3, a3, 15
	srli	t0, t0, 15
	add	a3, a3, t1
	add	t0, t0, t2
	srli	a3, a3, 1
	srli	t0, t0, 1
	add	a0, a0, a3
	add	a2, a2, t0
	xor	a0, a0, a1
	sub	a0, a0, a1
	srli	a3, a0, 15
	and	a0, a0, a4
	mul	t0, a3, a3
	mul	a0, a3, a0
	srli	a0, a0, 14
	add	a0, a0, t0
	srli	a3, a0, 1
	srli	a0, a0, 2
	sub	a3, a3, a6
	add	a0, a2, a0
	xor	a3, a3, a1
	sub	a3, a3, a1
	srli	a2, a3, 15
	and	a3, a3, a4
	mul	a4, a2, t3
	mul	a2, a2, a5
	mul	a3, a3, t3
	add	a2, a2, a3
	srli	a2, a2, 15
	add	a2, a2, a4
	srli	a2, a2, 1
	add	a2, a2, a7
	xor	a1, a2, a1
	add	a0, a0, t4
	add	a0, a0, a1
	ret
.Lfunc_end1:
	.size	sq3_reduced, .Lfunc_end1-sq3_reduced

	.section	".note.GNU-stack","",@progbits
