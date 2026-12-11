	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	cm_cell
	.p2align	2
	.type	cm_cell,@function
cm_cell:
	andi	a3, a0, 255
	mul	a3, a2, a3
	addi	a2, a2, -1
	sub	a1, a1, a3
	srli	a3, a2, 1
	add	a1, a1, a3
	andi	a2, a2, -2
	sltu	a1, a2, a1
	addi	a1, a1, -1
	and	a0, a1, a0
	ret
.Lfunc_end0:
	.size	cm_cell, .Lfunc_end0-cm_cell

	.globl	cm_sigmoid
	.p2align	2
	.type	cm_sigmoid,@function
cm_sigmoid:
	slli	a4, a1, 9
	srli	a4, a4, 9
	beqz	a4, .LBB1_5
	lui	a6, 2048
	srli	a5, a1, 23
	li	a7, 32
	or	a6, a4, a6
	lui	a4, 262144
	bgeu	a3, a7, .LBB1_3
	srl	a7, a2, a3
	add	a4, a7, a4
.LBB1_3:
	mul	a6, a4, a6
	add	a3, a5, a3
	li	a5, 22
	srai	a0, a0, 31
	srli	a4, a4, 1
	sub	a5, a5, a3
	lui	a3, 8192
	sll	a2, a2, a5
	lui	a5, 16384
	and	a0, a0, a2
	sub	a6, a0, a6
	srli	a0, a6, 31
	srai	a2, a6, 31
	xor	a6, a2, a6
	sub	a4, a0, a4
	add	a4, a4, a6
	add	a3, a4, a3
	addi	a5, a5, 1
	bltu	a3, a5, .LBB1_5
	not	a3, a3
	srli	a3, a3, 31
	xor	a2, a2, a3
	add	a0, a0, a1
	add	a0, a0, a2
	ret
.LBB1_5:
	li	a0, 0
	ret
.Lfunc_end1:
	.size	cm_sigmoid, .Lfunc_end1-cm_sigmoid

	.globl	cm_tanh
	.p2align	2
	.type	cm_tanh,@function
cm_tanh:
	slli	a0, a1, 9
	srli	a0, a0, 9
	beqz	a0, .LBB2_8
	lui	a4, 1046528
	slli	a5, a1, 1
	li	a6, 150
	sub	a4, a4, a0
	li	a7, 32
	srli	a5, a5, 24
	sub	a5, a6, a5
	lui	a0, 262144
	bgeu	a3, a7, .LBB2_3
	srl	a6, a2, a3
	add	a0, a6, a0
.LBB2_3:
	mul	a4, a0, a4
	bltu	a5, a3, .LBB2_5
	sub	a5, a5, a3
	sll	a2, a2, a5
	j	.LBB2_6
.LBB2_5:
	sub	a3, a3, a5
	srl	a2, a2, a3
.LBB2_6:
	sub	a4, a4, a2
	srli	a3, a0, 1
	srli	a0, a4, 31
	srai	a2, a4, 31
	xor	a4, a2, a4
	sub	a3, a0, a3
	add	a3, a3, a4
	lui	a4, 40960
	addi	a4, a4, 2
	add	a3, a3, a4
	lui	a4, 81920
	addi	a4, a4, 5
	bltu	a3, a4, .LBB2_9
	not	a3, a3
	srli	a3, a3, 31
	xor	a2, a2, a3
	add	a0, a0, a1
	add	a0, a0, a2
.LBB2_8:
	ret
.LBB2_9:
	li	a0, 0
	ret
.Lfunc_end2:
	.size	cm_tanh, .Lfunc_end2-cm_tanh

	.globl	cm_exp
	.p2align	2
	.type	cm_exp,@function
cm_exp:
	slli	a3, a1, 9
	srli	a3, a3, 9
	beqz	a3, .LBB3_6
	bltz	a0, .LBB3_3
	lui	a0, 1046528
	srli	a4, a2, 1
	sub	a0, a0, a3
	mul	a3, a0, a2
	srli	a0, a3, 31
	srai	a2, a3, 31
	xor	a3, a2, a3
	sub	a4, a0, a4
	add	a3, a4, a3
	lui	a4, 4096
	add	a3, a3, a4
	j	.LBB3_4
.LBB3_3:
	slli	a2, a2, 23
	slli	a0, a1, 30
	lui	a3, 921600
	sub	a4, a2, a0
	srli	a0, a4, 31
	srai	a2, a4, 31
	xor	a4, a2, a4
	add	a3, a0, a3
	add	a3, a4, a3
.LBB3_4:
	lui	a4, 8192
	addi	a4, a4, 1
	bltu	a3, a4, .LBB3_6
	not	a3, a3
	srli	a3, a3, 31
	xor	a2, a2, a3
	add	a0, a0, a1
	add	a0, a0, a2
	ret
.LBB3_6:
	li	a0, 0
	ret
.Lfunc_end3:
	.size	cm_exp, .Lfunc_end3-cm_exp

	.section	".note.GNU-stack","",@progbits
