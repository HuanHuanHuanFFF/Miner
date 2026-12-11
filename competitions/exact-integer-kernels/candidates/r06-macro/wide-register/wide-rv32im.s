	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	wr_exp
	.p2align	2
	.type	wr_exp,@function
wr_exp:
	slli	a5, a0, 1
	srli	t0, a5, 25
	li	a1, 61
	bltu	t0, a1, .LBB0_2
	li	a0, 0
	ret
.LBB0_2:
	srli	a6, a5, 24
	li	a1, 127
	srli	a3, a0, 31
	sub	a7, a1, a6
	sub	a2, a7, a3
	li	a4, 24
	lui	a1, 260096
	bgeu	a4, a2, .LBB0_4
	mv	a0, a1
	ret
.LBB0_4:
	srai	a1, a0, 31
	lui	a4, 2048
	addi	t1, a4, -1
	and	t2, a0, t1
	li	t3, 56
	or	a4, t2, a4
	bltu	t3, t0, .LBB0_6
	addi	a5, a6, -102
	li	a6, 1
	slti	a0, a0, 0
	addi	a7, a2, -1
	add	t1, t2, t1
	lui	t0, 260096
	sll	a5, a6, a5
	sll	a6, a6, a7
	neg	a7, a0
	addi	a0, a0, -1
	add	a3, a3, t0
	and	a7, a7, a5
	and	a0, a0, a5
	sub	a4, a4, a7
	add	a0, t1, a0
	add	a4, a4, a6
	add	a0, a0, a6
	srl	a4, a4, a2
	srl	a0, a0, a2
	xor	a1, a4, a1
	xor	a0, a4, a0
	add	a1, a1, a3
	j	.LBB0_10
.LBB0_6:
	srli	t0, a4, 8
	li	t1, 135
	slli	t2, a7, 1
	sltiu	t3, a6, 115
	li	t4, 512
	sub	t1, t1, a6
	mul	t5, t0, t0
	srl	a6, t4, a7
	add	a7, t2, a7
	addi	t2, t2, 7
	srl	t1, t5, t1
	srli	t4, t5, 16
	mul	t0, t4, t0
	srl	t0, t0, t2
	lui	t2, 3
	srli	a5, a5, 27
	addi	t2, t2, -1365
	addi	t3, t3, -1
	sltiu	a5, a5, 15
	addi	a7, a7, 8
	addi	a5, a5, -1
	mul	t4, t4, t4
	srl	a7, t4, a7
	mul	t0, t0, t2
	mul	a7, a7, t2
	srli	t0, t0, 15
	srli	a7, a7, 15
	and	t0, t3, t0
	and	a5, a5, a7
	add	a5, a5, t1
	add	a4, t0, a4
	bgez	a0, .LBB0_8
	sub	a4, a4, a5
	sub	a0, a4, a6
	addi	a0, a0, -4
	addi	a4, a4, 3
	j	.LBB0_9
.LBB0_8:
	add	a0, a4, a5
	add	a4, a6, a0
	addi	a4, a4, 7
.LBB0_9:
	addi	a5, a2, -1
	li	a6, 1
	sll	a5, a6, a5
	lui	a6, 260096
	add	a3, a3, a6
	add	a0, a0, a5
	add	a4, a5, a4
	srl	a0, a0, a2
	addi	a4, a4, -1
	srl	a2, a4, a2
	xor	a1, a0, a1
	add	a1, a1, a3
	xor	a0, a0, a2
.LBB0_10:
	snez	a0, a0
	addi	a0, a0, -1
	and	a0, a0, a1
	ret
.Lfunc_end0:
	.size	wr_exp, .Lfunc_end0-wr_exp

	.globl	wr_sigmoid
	.p2align	2
	.type	wr_sigmoid,@function
wr_sigmoid:
	slli	a3, a0, 1
	srli	a1, a3, 25
	li	a2, 61
	bltu	a1, a2, .LBB1_2
	li	a0, 0
	ret
.LBB1_2:
	srli	a5, a3, 24
	srli	a2, a0, 31
	add	a4, a5, a2
	li	a6, 104
	lui	a1, 258048
	bgeu	a4, a6, .LBB1_4
	mv	a0, a1
	ret
.LBB1_4:
	srai	a1, a0, 31
	li	a6, 128
	slli	a0, a0, 9
	lui	a7, 2048
	srli	t0, a3, 26
	srli	a0, a0, 9
	or	a3, a0, a7
	li	a7, 28
	sub	a0, a6, a4
	bltu	a7, t0, .LBB1_6
	not	a4, a4
	li	a5, -1
	sll	a4, a5, a4
	lui	a5, 258048
	not	a4, a4
	add	a3, a3, a4
	srl	a0, a3, a0
	xor	a0, a0, a1
	add	a1, a2, a5
	add	a0, a0, a1
	ret
.LBB1_6:
	srli	a6, a3, 8
	slli	a5, a5, 1
	li	a7, 6
	not	a4, a4
	sub	a5, a7, a5
	li	a7, 1
	sll	a4, a7, a4
	lui	a7, 258048
	add	a2, a2, a7
	lui	a7, 3
	add	a3, a3, a4
	mul	a4, a6, a6
	addi	a7, a7, -1365
	srli	a4, a4, 16
	mul	a4, a4, a6
	srl	a4, a4, a5
	mul	a4, a4, a7
	srli	a4, a4, 15
	sub	a3, a3, a4
	addi	a4, a3, -2
	srl	a3, a3, a0
	srl	a0, a4, a0
	xor	a1, a0, a1
	xor	a0, a0, a3
	add	a1, a1, a2
	snez	a0, a0
	addi	a0, a0, -1
	and	a0, a0, a1
	ret
.Lfunc_end1:
	.size	wr_sigmoid, .Lfunc_end1-wr_sigmoid

	.globl	wr_tanh
	.p2align	2
	.type	wr_tanh,@function
wr_tanh:
	slli	a1, a0, 1
	srli	a2, a1, 25
	li	a3, 61
	bltu	a2, a3, .LBB2_2
	li	a0, 0
	ret
.LBB2_2:
	srli	a1, a1, 24
	li	a2, 115
	bgeu	a1, a2, .LBB2_4
	ret
.LBB2_4:
	li	a2, 127
	srli	a3, a0, 8
	lui	a4, 8
	li	a5, 11
	lui	a6, 1046528
	lui	a7, 1032192
	sub	a2, a2, a1
	or	a3, a3, a4
	and	a1, a0, a6
	slli	a3, a3, 16
	slli	a4, a2, 1
	add	a1, a1, a7
	srli	a3, a3, 16
	addi	a6, a4, 1
	addi	a4, a4, -12
	mul	a7, a3, a3
	srl	a4, a5, a4
	srli	a5, a7, 16
	mul	a7, a5, a3
	srl	a6, a7, a6
	lui	a7, 85
	addi	a7, a7, 1366
	mul	a5, a5, a5
	srli	a5, a5, 16
	mul	a3, a5, a3
	srli	a5, a6, 7
	andi	a6, a6, 127
	mul	a5, a5, a7
	mul	a6, a6, a7
	lui	a7, 1
	slli	a0, a0, 9
	addi	a7, a7, -1911
	slli	a2, a2, 2
	addi	a2, a2, -2
	srl	a3, a3, a2
	mul	a3, a3, a7
	lui	a7, 524288
	srli	a0, a0, 4
	addi	a7, a7, 16
	sltiu	a2, a2, 32
	neg	a2, a2
	srli	a6, a6, 7
	add	a5, a6, a5
	srli	a3, a3, 15
	srli	a5, a5, 13
	and	a2, a2, a3
	sub	a2, a2, a5
	add	a0, a2, a0
	sub	a2, a0, a4
	addi	a0, a0, 2
	addi	a2, a2, -3
	srli	a3, a0, 31
	srli	a4, a2, 31
	sll	a0, a0, a3
	sll	a2, a2, a4
	add	a0, a0, a7
	add	a2, a2, a7
	srli	a0, a0, 5
	srli	a2, a2, 5
	add	a1, a1, a2
	xor	a0, a2, a0
	snez	a0, a0
	addi	a0, a0, -1
	and	a0, a0, a1
	ret
.Lfunc_end2:
	.size	wr_tanh, .Lfunc_end2-wr_tanh

	.section	".note.GNU-stack","",@progbits
