	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	ac_tanh
	.p2align	2
	.type	ac_tanh,@function
ac_tanh:
	slli	a2, a0, 1
	lui	a3, 784384
	srli	a2, a2, 1
	add	a3, a2, a3
	srli	a3, a3, 23
	li	a4, 504
	bgeu	a4, a3, .LBB0_6
	srli	a2, a2, 23
	srli	a3, a0, 8
	lui	a4, 8
	lui	a5, 16
	srli	a6, a1, 16
	or	a3, a3, a4
	andi	a4, a0, 255
	addi	a5, a5, -1
	mul	a4, a6, a4
	and	a3, a3, a5
	and	a1, a1, a5
	srli	a4, a4, 8
	mul	a5, a3, a6
	mul	a1, a3, a1
	srli	a1, a1, 16
	add	a3, a5, a4
	li	a4, 128
	add	a3, a3, a1
	bne	a2, a4, .LBB0_3
	li	a1, 2
	j	.LBB0_4
.LBB0_3:
	not	a1, a3
	srli	a1, a1, 31
.LBB0_4:
	li	a4, 8
	li	a5, 1
	sub	a4, a4, a1
	sll	a5, a5, a4
	srli	a6, a5, 1
	add	a3, a6, a3
	addi	a6, a5, -1
	and	a6, a3, a6
	addi	a5, a5, -3
	bgeu	a6, a5, .LBB0_6
	lui	a5, 524288
	srl	a3, a3, a4
	not	a1, a1
	and	a0, a0, a5
	add	a1, a2, a1
	slli	a1, a1, 23
	add	a1, a3, a1
	or	a0, a1, a0
	ret
.LBB0_6:
	li	a0, 0
	ret
.Lfunc_end0:
	.size	ac_tanh, .Lfunc_end0-ac_tanh

	.globl	ac_sigmoid
	.p2align	2
	.type	ac_sigmoid,@function
ac_sigmoid:
	slli	a3, a0, 1
	lui	a2, 782336
	srli	a3, a3, 1
	add	a2, a3, a2
	srli	a2, a2, 26
	li	a4, 62
	bltu	a4, a2, .LBB1_3
.LBB1_1:
	li	a0, 0
.LBB1_2:
	ret
.LBB1_3:
	lui	a2, 1046528
	srli	a4, a0, 8
	lui	a5, 8
	lui	a6, 16
	srli	a7, a1, 16
	add	a3, a3, a2
	andi	a2, a0, 255
	or	a4, a4, a5
	addi	a6, a6, -1
	mul	a5, a7, a2
	srli	a2, a3, 23
	and	a4, a4, a6
	and	a1, a1, a6
	srli	a5, a5, 8
	mul	a6, a4, a7
	mul	a1, a4, a1
	srli	a1, a1, 16
	add	a5, a6, a5
	add	a1, a5, a1
	bgez	a0, .LBB1_9
	srli	a3, a3, 24
	li	a4, 63
	bltu	a3, a4, .LBB1_9
	addi	a0, a2, 1
	addi	a3, a2, -126
	lui	a4, 524288
	seqz	a3, a3
	srl	a0, a4, a0
	addi	a3, a3, -1
	and	a0, a3, a0
	sub	a1, a0, a1
	srli	a0, a1, 26
	beqz	a0, .LBB1_2
	lui	a3, %hi(pitch)
	addi	a3, a3, %lo(pitch)
	add	a0, a3, a0
	lbu	a0, 0(a0)
	lui	a3, 1046528
	sll	a3, a3, a0
	add	a3, a3, a1
	li	a4, 4
	bltu	a3, a4, .LBB1_1
	li	a3, 1
	sll	a3, a3, a0
	srli	a4, a3, 1
	add	a1, a1, a4
	addi	a4, a3, -1
	addi	a1, a1, -4
	and	a4, a1, a4
	addi	a3, a3, -3
	bgeu	a4, a3, .LBB1_1
	srl	a1, a1, a0
	add	a0, a2, a0
	slli	a0, a0, 23
	lui	a2, 1028096
	add	a0, a0, a2
	add	a0, a0, a1
	ret
.LBB1_9:
	srai	a3, a0, 31
	li	a4, 1
	sub	a2, a3, a2
	addi	a2, a2, 135
	sll	a4, a4, a2
	srli	a5, a4, 1
	add	a1, a1, a5
	addi	a5, a4, -1
	and	a5, a1, a5
	addi	a4, a4, -3
	bgeu	a5, a4, .LBB1_1
	srli	a0, a0, 31
	srl	a1, a1, a2
	lui	a2, 258048
	xor	a1, a1, a3
	add	a0, a0, a2
	add	a0, a1, a0
	ret
.Lfunc_end1:
	.size	ac_sigmoid, .Lfunc_end1-ac_sigmoid

	.globl	av_tanh
	.p2align	2
	.type	av_tanh,@function
av_tanh:
	slli	a2, a0, 1
	lui	a3, 784384
	srli	a2, a2, 1
	add	a3, a2, a3
	srli	a3, a3, 23
	li	a4, 504
	bgeu	a4, a3, .LBB2_6
	srli	a2, a2, 23
	li	a3, 128
	bne	a2, a3, .LBB2_3
	li	a3, 2
	j	.LBB2_4
.LBB2_3:
	not	a3, a1
	srli	a3, a3, 31
.LBB2_4:
	li	a4, 8
	li	a5, 1
	sub	a4, a4, a3
	sll	a5, a5, a4
	srli	a6, a5, 1
	neg	a5, a5
	add	a1, a6, a1
	or	a5, a1, a5
	li	a6, -1
	beq	a5, a6, .LBB2_6
	lui	a5, 524288
	srl	a1, a1, a4
	not	a3, a3
	and	a0, a0, a5
	add	a2, a2, a3
	slli	a2, a2, 23
	add	a1, a1, a2
	or	a0, a1, a0
	ret
.LBB2_6:
	li	a0, 0
	ret
.Lfunc_end2:
	.size	av_tanh, .Lfunc_end2-av_tanh

	.globl	av_sigmoid
	.p2align	2
	.type	av_sigmoid,@function
av_sigmoid:
	slli	a2, a0, 1
	lui	a3, 782336
	srli	a2, a2, 1
	add	a3, a2, a3
	srli	a3, a3, 26
	li	a4, 62
	bltu	a4, a3, .LBB3_3
.LBB3_1:
	li	a0, 0
.LBB3_2:
	ret
.LBB3_3:
	lui	a3, 1046528
	add	a3, a2, a3
	srli	a2, a3, 23
	bgez	a0, .LBB3_9
	srli	a3, a3, 24
	li	a4, 63
	bltu	a3, a4, .LBB3_9
	addi	a0, a2, 1
	addi	a3, a2, -126
	lui	a4, 524288
	seqz	a3, a3
	srl	a0, a4, a0
	addi	a3, a3, -1
	and	a0, a3, a0
	sub	a1, a0, a1
	srli	a0, a1, 26
	beqz	a0, .LBB3_2
	lui	a3, %hi(pitch)
	addi	a3, a3, %lo(pitch)
	add	a0, a3, a0
	lbu	a0, 0(a0)
	lui	a3, 1046528
	sll	a3, a3, a0
	add	a3, a3, a1
	li	a4, 2
	bltu	a3, a4, .LBB3_1
	li	a3, 1
	sll	a3, a3, a0
	srli	a4, a3, 1
	neg	a3, a3
	add	a1, a1, a4
	addi	a1, a1, -2
	or	a3, a1, a3
	li	a4, -1
	beq	a3, a4, .LBB3_1
	srl	a1, a1, a0
	add	a0, a2, a0
	slli	a0, a0, 23
	lui	a2, 1028096
	add	a0, a0, a2
	add	a0, a0, a1
	ret
.LBB3_9:
	srai	a3, a0, 31
	li	a4, 1
	sub	a2, a3, a2
	addi	a2, a2, 135
	sll	a4, a4, a2
	srli	a5, a4, 1
	neg	a4, a4
	add	a1, a5, a1
	or	a4, a1, a4
	li	a5, -1
	beq	a4, a5, .LBB3_1
	srli	a0, a0, 31
	srl	a1, a1, a2
	lui	a2, 258048
	xor	a1, a1, a3
	add	a0, a0, a2
	add	a0, a1, a0
	ret
.Lfunc_end3:
	.size	av_sigmoid, .Lfunc_end3-av_sigmoid

	.type	pitch,@object
	.section	.rodata,"a",@progbits
pitch:
	.ascii	"\000\003\004\004\005\005\005\005\006\006\006\006\006\006\006\006\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b"
	.size	pitch, 64

	.section	".note.GNU-stack","",@progbits
