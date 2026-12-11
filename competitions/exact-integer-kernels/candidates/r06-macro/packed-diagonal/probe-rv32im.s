	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	ordinary17
	.p2align	2
	.type	ordinary17,@function
ordinary17:
	mul	a0, a1, a0
	srli	a0, a0, 15
	ret
.Lfunc_end0:
	.size	ordinary17, .Lfunc_end0-ordinary17

	.globl	negacyclic17
	.p2align	2
	.type	negacyclic17,@function
negacyclic17:
	mul	a2, a1, a0
	mulhu	a0, a1, a0
	lui	a1, 16
	lui	a3, 1048560
	srli	a4, a0, 2
	add	a1, a2, a1
	addi	a3, a3, -1
	sltu	a2, a3, a2
	sltu	a3, a1, a4
	sub	a1, a1, a4
	add	a0, a2, a0
	sub	a0, a0, a3
	slli	a0, a0, 30
	srli	a0, a0, 15
	srli	a1, a1, 17
	or	a0, a0, a1
	ret
.Lfunc_end1:
	.size	negacyclic17, .Lfunc_end1-negacyclic17

	.globl	gift_constant_exp
	.p2align	2
	.type	gift_constant_exp,@function
gift_constant_exp:
	lui	a2, 260480
	add	a0, a0, a2
	srli	a2, a0, 15
	beqz	a2, .LBB2_2
	li	a0, 0
	ret
.LBB2_2:
	slli	a1, a1, 17
	lui	a2, 96
	lui	a3, 16
	lui	a4, 1048560
	or	a0, a1, a0
	addi	a2, a2, 1
	addi	a4, a4, -1
	mul	a1, a0, a2
	mulhu	a0, a0, a2
	srli	a2, a0, 2
	add	a3, a1, a3
	sltu	a1, a4, a1
	sltu	a4, a3, a2
	sub	a3, a3, a2
	lui	a2, 249253
	add	a0, a1, a0
	sub	a0, a0, a4
	srli	a3, a3, 17
	slli	a0, a0, 30
	srli	a0, a0, 15
	or	a0, a3, a0
	addi	a1, a2, -203
	sub	a0, a1, a0
	ret
.Lfunc_end2:
	.size	gift_constant_exp, .Lfunc_end2-gift_constant_exp

	.globl	gift_row_exp
	.p2align	2
	.type	gift_row_exp,@function
gift_row_exp:
	lui	a3, 260480
	add	a0, a0, a3
	srli	a3, a0, 15
	beqz	a3, .LBB3_2
	li	a0, 0
	ret
.LBB3_2:
	slli	a1, a1, 17
	lui	a3, 16
	lui	a4, 1048560
	or	a0, a1, a0
	addi	a4, a4, -1
	mul	a1, a0, a2
	mulhu	a0, a0, a2
	srli	a2, a0, 2
	add	a3, a1, a3
	sltu	a1, a4, a1
	sltu	a4, a3, a2
	sub	a3, a3, a2
	lui	a2, 249253
	add	a0, a1, a0
	sub	a0, a0, a4
	srli	a3, a3, 17
	slli	a0, a0, 30
	srli	a0, a0, 15
	or	a0, a3, a0
	addi	a1, a2, -203
	sub	a0, a1, a0
	ret
.Lfunc_end3:
	.size	gift_row_exp, .Lfunc_end3-gift_row_exp

	.section	".note.GNU-stack","",@progbits
