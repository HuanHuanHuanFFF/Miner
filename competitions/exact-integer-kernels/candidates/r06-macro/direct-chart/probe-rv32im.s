	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	phase_exp
	.p2align	2
	.type	phase_exp,@function
phase_exp:
	mv	a1, a0
	slli	a4, a0, 1
	srli	a4, a4, 1
	lui	a0, 798720
	add	a0, a4, a0
	srli	a2, a0, 26
	li	a0, -1
	bnez	a2, .LBB0_6
	srli	a2, a4, 23
	slli	a3, a1, 9
	lui	a5, 2048
	lui	a6, 259610
	addi	a1, a2, -122
	srli	a3, a3, 9
	addi	t0, a6, 436
	or	a3, a3, a5
	sltu	a2, a4, t0
	sll	a6, a3, a1
	not	a2, a2
	srli	a3, a6, 22
	add	a2, a2, a3
	slli	a3, a2, 2
	slli	a2, a2, 4
	sub	a2, a2, a3
	lui	a3, %hi(rows)
	addi	a3, a3, %lo(rows)
	add	a5, a3, a2
	lw	a2, 4(a5)
	lw	a3, 0(a5)
	lw	a7, 8(a5)
	slli	a5, a2, 4
	srli	a5, a5, 4
	bltu	a4, t0, .LBB0_3
	neg	a5, a5
.LBB0_3:
	srai	a4, a7, 14
	slli	a7, a7, 18
	slli	a6, a6, 10
	lui	t0, 1048064
	srai	a7, a7, 18
	srli	a6, a6, 10
	add	a6, a6, t0
	mul	t0, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t0, t0, 21
	or	a7, t0, a7
	add	a4, a4, a7
	mul	a7, a4, a6
	mulh	a4, a4, a6
	slli	a4, a4, 11
	srli	a7, a7, 21
	or	a4, a7, a4
	add	a4, a5, a4
	mul	a5, a4, a6
	mulh	a4, a4, a6
	slli	a4, a4, 11
	srli	a5, a5, 21
	or	a4, a5, a4
	add	a3, a3, a4
	addi	a4, a3, -6
	addi	a5, a3, 6
	srli	a3, a4, 31
	srli	a6, a4, 30
	srli	a7, a5, 31
	srli	t0, a5, 30
	seqz	a6, a6
	seqz	t0, t0
	sub	a3, a3, a6
	sub	a6, a7, t0
	bne	a3, a6, .LBB0_6
	addi	a6, a3, 6
	srl	a4, a4, a6
	srl	a5, a5, a6
	bne	a4, a5, .LBB0_6
	srli	a2, a2, 28
	slli	a1, a1, 2
	lui	a0, 27032
	slli	a4, a4, 5
	addi	a0, a0, 1893
	srl	a0, a0, a1
	lui	a1, 917504
	sub	a2, a2, a0
	add	a2, a2, a3
	slli	a2, a2, 29
	add	a0, a4, a1
	or	a0, a0, a2
.LBB0_6:
	ret
.Lfunc_end0:
	.size	phase_exp, .Lfunc_end0-phase_exp

	.globl	affine_exp
	.p2align	2
	.type	affine_exp,@function
affine_exp:
	slli	a2, a0, 1
	srli	a2, a2, 1
	lui	a1, 798720
	add	a1, a2, a1
	srli	a1, a1, 26
	bnez	a1, .LBB1_9
	srli	a1, a2, 23
	slli	a3, a0, 9
	lui	a4, 2048
	lui	a5, 259610
	addi	a1, a1, -122
	srli	a3, a3, 9
	addi	t0, a5, 436
	or	a3, a3, a4
	sltu	a4, a2, t0
	sll	a6, a3, a1
	not	a3, a4
	srli	a4, a6, 22
	add	a3, a3, a4
	slli	a4, a3, 2
	slli	a3, a3, 4
	sub	a3, a3, a4
	lui	a4, %hi(rows)
	addi	a4, a4, %lo(rows)
	add	a5, a4, a3
	lw	a3, 4(a5)
	lw	a4, 0(a5)
	lw	a7, 8(a5)
	slli	a5, a3, 4
	srli	a5, a5, 4
	bltu	a2, t0, .LBB1_3
	neg	a5, a5
.LBB1_3:
	srai	t0, a7, 14
	slli	a7, a7, 18
	slli	a6, a6, 10
	lui	t1, 1048064
	srai	a7, a7, 18
	srli	a6, a6, 10
	add	a6, a6, t1
	mul	t1, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t1, t1, 21
	or	a7, t1, a7
	add	a7, t0, a7
	mul	t0, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t0, t0, 21
	or	a7, t0, a7
	add	a5, a5, a7
	mul	a7, a5, a6
	mulh	a5, a5, a6
	slli	a5, a5, 11
	srli	a6, a7, 21
	or	a5, a6, a5
	add	a4, a4, a5
	addi	a5, a4, -6
	addi	a6, a4, 6
	srli	a4, a5, 31
	srli	a7, a5, 30
	srli	t0, a6, 31
	srli	t1, a6, 30
	seqz	a7, a7
	seqz	t1, t1
	sub	a4, a4, a7
	sub	a7, t0, t1
	bne	a4, a7, .LBB1_9
	lui	a7, 259610
	addi	t0, a7, 436
	li	a7, 0
	bltu	a2, t0, .LBB1_10
	bgez	a0, .LBB1_10
	addi	a0, a4, 6
	srl	a2, a5, a0
	srl	a5, a6, a0
	mv	a0, a7
	bne	a2, a5, .LBB1_8
	srli	a3, a3, 28
	lui	a0, 4096
	slli	a5, a2, 5
	lui	a6, 917504
	slli	a1, a1, 2
	add	a5, a5, a6
	lui	a6, 27032
	addi	a6, a6, 1893
	srl	a1, a6, a1
	lui	a6, 233472
	addi	a0, a0, -1
	and	a2, a2, a0
	sub	a3, a3, a1
	andi	a1, a1, 15
	add	a0, a2, a0
	add	a3, a3, a4
	addi	a0, a0, 2
	slli	a3, a3, 29
	srli	a0, a0, 1
	or	a3, a5, a3
	srli	a3, a3, 29
	add	a1, a3, a1
	slli	a1, a1, 23
	add	a0, a0, a6
	add	a0, a0, a1
.LBB1_8:
	ret
.LBB1_9:
	li	a0, 0
	ret
.LBB1_10:
	mv	a0, a7
	ret
.Lfunc_end1:
	.size	affine_exp, .Lfunc_end1-affine_exp

	.globl	nonlinear_exp
	.p2align	2
	.type	nonlinear_exp,@function
nonlinear_exp:
	slli	a4, a0, 1
	srli	a4, a4, 1
	lui	a1, 798720
	add	a1, a4, a1
	srli	a1, a1, 26
	bnez	a1, .LBB2_14
	srli	a1, a4, 23
	slli	a2, a0, 9
	lui	a3, 2048
	lui	a6, 259610
	addi	a5, a1, -122
	srli	a2, a2, 9
	addi	t0, a6, 436
	or	a2, a2, a3
	sltu	a1, a4, t0
	sll	a3, a2, a5
	not	a1, a1
	srli	a2, a3, 22
	add	a1, a1, a2
	slli	a2, a1, 2
	slli	a1, a1, 4
	sub	a1, a1, a2
	lui	a2, %hi(rows)
	addi	a2, a2, %lo(rows)
	add	a2, a2, a1
	lw	a6, 4(a2)
	lw	a1, 0(a2)
	lw	a7, 8(a2)
	slli	a2, a6, 4
	srli	a2, a2, 4
	bltu	a4, t0, .LBB2_3
	neg	a2, a2
.LBB2_3:
	srai	t0, a7, 14
	slli	a7, a7, 18
	slli	a3, a3, 10
	lui	t1, 1048064
	srai	a7, a7, 18
	srli	a3, a3, 10
	add	a3, a3, t1
	mul	t1, a7, a3
	mulh	a7, a7, a3
	slli	a7, a7, 11
	srli	t1, t1, 21
	or	a7, t1, a7
	add	a7, t0, a7
	mul	t0, a7, a3
	mulh	a7, a7, a3
	slli	a7, a7, 11
	srli	t0, t0, 21
	or	a7, t0, a7
	add	a2, a2, a7
	mul	a7, a2, a3
	mulh	a2, a2, a3
	slli	a2, a2, 11
	srli	a3, a7, 21
	or	a2, a3, a2
	add	a1, a1, a2
	addi	a2, a1, -6
	addi	a1, a1, 6
	srli	a3, a2, 31
	srli	a7, a2, 30
	srli	t0, a1, 31
	srli	t1, a1, 30
	seqz	a7, a7
	seqz	t1, t1
	sub	a3, a3, a7
	sub	a7, t0, t1
	bne	a3, a7, .LBB2_14
	lui	a7, 259610
	addi	t0, a7, 436
	li	a7, 0
	bltu	a4, t0, .LBB2_15
	bltz	a0, .LBB2_15
	addi	a0, a3, 6
	srl	t2, a2, a0
	srl	a4, a1, a0
	mv	a0, a7
	bne	t2, a4, .LBB2_18
	srli	a4, a6, 28
	slli	a0, a5, 2
	lui	a6, 27032
	slli	t1, t2, 5
	lui	a7, 917504
	lui	t3, 4096
	lui	t0, %hi(seeds)
	addi	t0, t0, %lo(seeds)
	lui	a5, 524288
	add	t1, t1, a7
	lui	a7, 2048
	addi	a6, a6, 1893
	srl	t4, a6, a0
	addi	a0, t3, -1
	and	a6, t2, a0
	or	a6, a6, t3
	li	t2, 161
	sub	t2, t2, a4
	sub	a4, a4, t4
	andi	t3, t4, 15
	add	a3, a4, a3
	srli	a4, a6, 16
	andi	a4, a4, 510
	add	a4, a4, t0
	slli	t0, a6, 7
	slli	a3, a3, 29
	lh	a4, -256(a4)
	or	a3, t1, a3
	srli	a3, a3, 29
	add	a3, a3, t3
	slli	a4, a4, 16
	mulhu	t1, a4, t0
	sub	t1, a5, t1
	mul	t3, t1, a4
	mulhu	a4, t1, a4
	lui	t1, 280576
	slli	a4, a4, 2
	srli	t3, t3, 30
	or	a4, t3, a4
	mulhu	t3, a4, t0
	sub	a5, a5, t3
	mul	t3, a4, a5
	mulhu	a5, a4, a5
	li	a4, 1
	addi	t1, t1, -1
	neg	t0, t0
	slli	a3, a3, 23
	slli	a5, a5, 2
	srli	t3, t3, 30
	or	a5, t3, a5
	mulhu	a5, a5, t0
	addi	a5, a5, 64
	srli	a5, a5, 7
	add	a5, a5, a7
	slli	a7, a5, 1
	sub	a5, a5, a3
	mulhu	a3, a7, a6
	mul	a7, a7, a6
	add	t0, a7, a6
	sltu	a6, a7, a6
	sltu	a7, t0, a7
	sub	a6, a3, a6
	add	a3, a3, a7
	srli	a6, a6, 17
	srli	a3, a3, 17
	snez	a6, a6
	seqz	a3, a3
	sub	a5, a5, a6
	add	a3, a5, a3
	add	t1, a3, t1
	srli	a5, t1, 23
	slli	t1, t1, 9
	srli	a6, t1, 8
	sub	a5, t2, a5
	add	a0, a6, a0
	sll	a5, a4, a5
	addi	a0, a0, 2
	mulhu	a6, a0, a2
	mulhu	t0, a0, a1
	sltu	a7, a6, a5
	beq	t0, a5, .LBB2_9
	sltu	a4, t0, a5
	xori	a4, a4, 1
.LBB2_9:
	beq	a7, a4, .LBB2_14
	mul	a2, a0, a2
	xor	a4, a6, a5
	or	a2, a2, a4
	beqz	a2, .LBB2_14
	mul	a0, a0, a1
	xor	a1, t0, a5
	or	a1, a0, a1
	li	a0, 0
	beqz	a1, .LBB2_18
	bne	a6, a5, .LBB2_16
	li	a0, 1
	j	.LBB2_17
.LBB2_14:
	li	a0, 0
	ret
.LBB2_15:
	mv	a0, a7
	ret
.LBB2_16:
	xori	a0, a7, 1
.LBB2_17:
	lui	a1, 280576
	sub	a0, a0, a1
	sub	a0, a3, a0
.LBB2_18:
	ret
.Lfunc_end2:
	.size	nonlinear_exp, .Lfunc_end2-nonlinear_exp

	.globl	phase_sigmoid
	.p2align	2
	.type	phase_sigmoid,@function
phase_sigmoid:
	mv	a1, a0
	slli	a4, a0, 1
	srli	a4, a4, 1
	lui	a0, 798720
	add	a0, a4, a0
	srli	a2, a0, 26
	li	a0, -1
	bnez	a2, .LBB3_6
	srli	a2, a4, 23
	slli	a3, a1, 9
	lui	a5, 2048
	lui	a6, 259610
	addi	a1, a2, -122
	srli	a3, a3, 9
	addi	t0, a6, 436
	or	a3, a3, a5
	sltu	a2, a4, t0
	sll	a6, a3, a1
	not	a2, a2
	srli	a3, a6, 22
	add	a2, a2, a3
	slli	a3, a2, 2
	slli	a2, a2, 4
	sub	a2, a2, a3
	lui	a3, %hi(rows)
	addi	a3, a3, %lo(rows)
	add	a5, a3, a2
	lw	a2, 4(a5)
	lw	a3, 0(a5)
	lw	a7, 8(a5)
	slli	a5, a2, 4
	srli	a5, a5, 4
	bltu	a4, t0, .LBB3_3
	neg	a5, a5
.LBB3_3:
	srai	a4, a7, 14
	slli	a7, a7, 18
	slli	a6, a6, 10
	lui	t0, 1048064
	srai	a7, a7, 18
	srli	a6, a6, 10
	add	a6, a6, t0
	mul	t0, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t0, t0, 21
	or	a7, t0, a7
	add	a4, a4, a7
	mul	a7, a4, a6
	mulh	a4, a4, a6
	slli	a4, a4, 11
	srli	a7, a7, 21
	or	a4, a7, a4
	add	a4, a5, a4
	mul	a5, a4, a6
	mulh	a4, a4, a6
	slli	a4, a4, 11
	srli	a5, a5, 21
	or	a4, a5, a4
	add	a3, a3, a4
	addi	a4, a3, -6
	addi	a5, a3, 6
	srli	a3, a4, 31
	srli	a6, a4, 30
	srli	a7, a5, 31
	srli	t0, a5, 30
	seqz	a6, a6
	seqz	t0, t0
	sub	a3, a3, a6
	sub	a6, a7, t0
	bne	a3, a6, .LBB3_6
	addi	a6, a3, 6
	srl	a4, a4, a6
	srl	a5, a5, a6
	bne	a4, a5, .LBB3_6
	srli	a2, a2, 28
	slli	a1, a1, 2
	lui	a0, 27032
	slli	a4, a4, 5
	addi	a0, a0, 1893
	srl	a0, a0, a1
	lui	a1, 917504
	sub	a2, a2, a0
	add	a2, a2, a3
	slli	a2, a2, 29
	add	a0, a4, a1
	or	a0, a0, a2
.LBB3_6:
	ret
.Lfunc_end3:
	.size	phase_sigmoid, .Lfunc_end3-phase_sigmoid

	.globl	affine_sigmoid
	.p2align	2
	.type	affine_sigmoid,@function
affine_sigmoid:
	slli	a3, a0, 1
	srli	a3, a3, 1
	lui	a1, 798720
	add	a1, a3, a1
	srli	a1, a1, 26
	bnez	a1, .LBB4_10
	srli	a1, a3, 23
	slli	a4, a0, 9
	lui	a5, 2048
	lui	a6, 259610
	addi	a2, a1, -122
	srli	a4, a4, 9
	addi	t0, a6, 436
	or	a4, a4, a5
	sltu	a1, a3, t0
	sll	a6, a4, a2
	not	a1, a1
	srli	a4, a6, 22
	add	a1, a1, a4
	slli	a4, a1, 2
	slli	a1, a1, 4
	sub	a1, a1, a4
	lui	a4, %hi(rows)
	addi	a4, a4, %lo(rows)
	add	a5, a4, a1
	lw	a4, 4(a5)
	lw	a1, 0(a5)
	lw	a7, 8(a5)
	slli	a5, a4, 4
	srli	a5, a5, 4
	bltu	a3, t0, .LBB4_3
	neg	a5, a5
.LBB4_3:
	srai	t0, a7, 14
	slli	a7, a7, 18
	slli	a6, a6, 10
	lui	t1, 1048064
	srai	a7, a7, 18
	srli	a6, a6, 10
	add	a6, a6, t1
	mul	t1, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t1, t1, 21
	or	a7, t1, a7
	add	a7, t0, a7
	mul	t0, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t0, t0, 21
	or	a7, t0, a7
	add	a5, a5, a7
	mul	a7, a5, a6
	mulh	a5, a5, a6
	slli	a5, a5, 11
	srli	a6, a7, 21
	or	a5, a6, a5
	add	a1, a1, a5
	addi	a6, a1, -6
	addi	a7, a1, 6
	srli	a1, a6, 31
	srli	a5, a6, 30
	srli	t0, a7, 31
	srli	t1, a7, 30
	seqz	a5, a5
	seqz	t1, t1
	sub	a5, a1, a5
	sub	a1, t0, t1
	bne	a5, a1, .LBB4_10
	lui	a1, 259610
	addi	t0, a1, 435
	li	a1, 0
	bltu	t0, a3, .LBB4_9
	addi	t0, a5, 6
	srl	a3, a6, t0
	srl	a6, a7, t0
	bne	a3, a6, .LBB4_9
	srli	a4, a4, 28
	srli	a1, a0, 31
	slli	a6, a3, 8
	slli	a3, a3, 5
	lui	a7, 917504
	slli	a2, a2, 2
	add	a3, a3, a7
	lui	a7, 27032
	addi	a7, a7, 1893
	srl	a2, a7, a2
	li	a7, 13
	sub	a4, a4, a2
	add	a4, a4, a5
	li	a5, 12
	andi	a2, a2, 15
	add	a1, a2, a1
	li	a2, 1
	slli	a4, a4, 29
	or	a3, a3, a4
	lui	a4, 4096
	srli	a6, a6, 8
	srli	a3, a3, 29
	add	a1, a1, a3
	sub	a3, a7, a1
	sub	a5, a5, a1
	sll	a1, a2, a5
	add	a4, a6, a4
	add	a1, a1, a4
	srl	a1, a1, a3
	bgez	a0, .LBB4_8
	neg	a1, a1
.LBB4_8:
	lui	a0, 258048
	add	a1, a1, a0
.LBB4_9:
	mv	a0, a1
	ret
.LBB4_10:
	li	a0, 0
	ret
.Lfunc_end4:
	.size	affine_sigmoid, .Lfunc_end4-affine_sigmoid

	.globl	phase_tanh
	.p2align	2
	.type	phase_tanh,@function
phase_tanh:
	mv	a1, a0
	slli	a4, a0, 1
	srli	a4, a4, 1
	lui	a0, 800768
	add	a0, a4, a0
	srli	a2, a0, 26
	li	a0, -1
	bnez	a2, .LBB5_6
	lui	a2, 2048
	slli	a1, a1, 9
	lui	a3, 257562
	add	a5, a4, a2
	srli	a1, a1, 9
	addi	t0, a3, 436
	srli	a5, a5, 23
	or	a2, a1, a2
	sltu	a3, a4, t0
	addi	a1, a5, -122
	not	a3, a3
	sll	a6, a2, a1
	srli	a2, a6, 22
	add	a2, a3, a2
	slli	a3, a2, 2
	slli	a2, a2, 4
	sub	a2, a2, a3
	lui	a3, %hi(rows)
	addi	a3, a3, %lo(rows)
	add	a5, a3, a2
	lw	a2, 4(a5)
	lw	a3, 0(a5)
	lw	a7, 8(a5)
	slli	a5, a2, 4
	srli	a5, a5, 4
	bltu	a4, t0, .LBB5_3
	neg	a5, a5
.LBB5_3:
	srai	a4, a7, 14
	slli	a7, a7, 18
	slli	a6, a6, 10
	lui	t0, 1048064
	srai	a7, a7, 18
	srli	a6, a6, 10
	add	a6, a6, t0
	mul	t0, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t0, t0, 21
	or	a7, t0, a7
	add	a4, a4, a7
	mul	a7, a4, a6
	mulh	a4, a4, a6
	slli	a4, a4, 11
	srli	a7, a7, 21
	or	a4, a7, a4
	add	a4, a5, a4
	mul	a5, a4, a6
	mulh	a4, a4, a6
	slli	a4, a4, 11
	srli	a5, a5, 21
	or	a4, a5, a4
	add	a3, a3, a4
	addi	a4, a3, -6
	addi	a5, a3, 6
	srli	a3, a4, 31
	srli	a6, a4, 30
	srli	a7, a5, 31
	srli	t0, a5, 30
	seqz	a6, a6
	seqz	t0, t0
	sub	a3, a3, a6
	sub	a6, a7, t0
	bne	a3, a6, .LBB5_6
	addi	a6, a3, 6
	srl	a4, a4, a6
	srl	a5, a5, a6
	bne	a4, a5, .LBB5_6
	srli	a2, a2, 28
	slli	a1, a1, 2
	lui	a0, 27032
	slli	a4, a4, 5
	addi	a0, a0, 1893
	srl	a0, a0, a1
	lui	a1, 917504
	sub	a2, a2, a0
	add	a2, a2, a3
	slli	a2, a2, 29
	add	a0, a4, a1
	or	a0, a0, a2
.LBB5_6:
	ret
.Lfunc_end5:
	.size	phase_tanh, .Lfunc_end5-phase_tanh

	.globl	affine_tanh
	.p2align	2
	.type	affine_tanh,@function
affine_tanh:
	slli	a2, a0, 1
	srli	a2, a2, 1
	lui	a1, 800768
	add	a1, a2, a1
	srli	a1, a1, 26
	bnez	a1, .LBB6_8
	lui	a1, 2048
	slli	a3, a0, 9
	lui	a4, 257562
	add	a5, a2, a1
	srli	a3, a3, 9
	addi	t0, a4, 436
	srli	a5, a5, 23
	or	a1, a3, a1
	sltu	a4, a2, t0
	addi	a3, a5, -122
	not	a4, a4
	sll	a6, a1, a3
	srli	a1, a6, 22
	add	a1, a4, a1
	slli	a4, a1, 2
	slli	a1, a1, 4
	sub	a1, a1, a4
	lui	a4, %hi(rows)
	addi	a4, a4, %lo(rows)
	add	a5, a4, a1
	lw	a4, 4(a5)
	lw	a1, 0(a5)
	lw	a7, 8(a5)
	slli	a5, a4, 4
	srli	a5, a5, 4
	bltu	a2, t0, .LBB6_3
	neg	a5, a5
.LBB6_3:
	srai	t0, a7, 14
	slli	a7, a7, 18
	slli	a6, a6, 10
	lui	t1, 1048064
	srai	a7, a7, 18
	srli	a6, a6, 10
	add	a6, a6, t1
	mul	t1, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t1, t1, 21
	or	a7, t1, a7
	add	a7, t0, a7
	mul	t0, a7, a6
	mulh	a7, a7, a6
	slli	a7, a7, 11
	srli	t0, t0, 21
	or	a7, t0, a7
	add	a5, a5, a7
	mul	a7, a5, a6
	mulh	a5, a5, a6
	slli	a5, a5, 11
	srli	a6, a7, 21
	or	a5, a6, a5
	add	a1, a1, a5
	addi	a6, a1, -6
	addi	a7, a1, 6
	srli	a1, a6, 31
	srli	a5, a6, 30
	srli	t0, a7, 31
	srli	t1, a7, 30
	seqz	a5, a5
	seqz	t1, t1
	sub	a5, a1, a5
	sub	a1, t0, t1
	bne	a5, a1, .LBB6_8
	lui	a1, 257562
	addi	t0, a1, 435
	li	a1, 0
	bltu	t0, a2, .LBB6_7
	addi	t0, a5, 6
	srl	a2, a6, t0
	srl	a6, a7, t0
	bne	a2, a6, .LBB6_7
	srli	a4, a4, 28
	lui	a1, 4096
	slli	a6, a2, 5
	lui	a7, 917504
	slli	a3, a3, 2
	add	a6, a6, a7
	lui	a7, 524288
	and	a0, a0, a7
	lui	a7, 27032
	addi	a7, a7, 1893
	srl	a3, a7, a3
	lui	a7, 233472
	addi	a1, a1, -1
	and	a2, a2, a1
	sub	a4, a4, a3
	andi	a3, a3, 15
	add	a1, a2, a1
	add	a4, a4, a5
	addi	a1, a1, 2
	slli	a4, a4, 29
	srli	a1, a1, 1
	or	a2, a6, a4
	or	a0, a1, a0
	srli	a2, a2, 29
	add	a2, a2, a3
	slli	a1, a2, 23
	add	a0, a0, a7
	add	a1, a0, a1
.LBB6_7:
	mv	a0, a1
	ret
.LBB6_8:
	li	a0, 0
	ret
.Lfunc_end6:
	.size	affine_tanh, .Lfunc_end6-affine_tanh

	.type	rows,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
rows:
	.word	1342006639
	.word	1878945818
	.word	3959601837
	.word	1878580023
	.word	1878847588
	.word	3825695407
	.word	1207462134
	.word	2013100169
	.word	3993484633
	.word	1475487049
	.word	2013018417
	.word	3926785370
	.word	1743332191
	.word	2012920402
	.word	3860266332
	.word	2010965080
	.word	2012806173
	.word	3793960287
	.word	1139176670
	.word	2214297444
	.word	4011441841
	.word	1272732358
	.word	2214224201
	.word	3978542770
	.word	1406133541
	.word	2214142946
	.word	3945807540
	.word	1539364235
	.word	2214053718
	.word	3913236150
	.word	1672408533
	.word	2213956559
	.word	3880844984
	.word	1805250624
	.word	2213851517
	.word	3848650426
	.word	1937874788
	.word	2213738642
	.word	3816685244
	.word	2070265415
	.word	2213617989
	.word	3784933054
	.word	1101203502
	.word	2448922087
	.word	4024205152
	.word	1167142086
	.word	2448854070
	.word	4008591202
	.word	1232940833
	.word	2448782255
	.word	3993091939
	.word	1298592181
	.word	2448706677
	.word	3977756517
	.word	1364088638
	.word	2448627370
	.word	3962568550
	.word	1429422786
	.word	2448544374
	.word	3947528040
	.word	1494587283
	.word	2448457725
	.word	3932651370
	.word	1559574864
	.word	2448367466
	.word	3917938539
	.word	1624378351
	.word	2448273637
	.word	3903405933
	.word	1688990647
	.word	2448176283
	.word	3889053551
	.word	1753404746
	.word	2448075448
	.word	3874897777
	.word	1817613733
	.word	2447971178
	.word	3860922227
	.word	1881610785
	.word	2447863522
	.word	3847159669
	.word	1945389178
	.word	2447752527
	.word	3833577335
	.word	2008942285
	.word	2447638244
	.word	3820224377
	.word	2072263582
	.word	2447520725
	.word	3807068027
	.word	2135346647
	.word	2447400022
	.word	3794141054
	.word	1099092584
	.word	2700033102
	.word	4038197184
	.word	1130386468
	.word	2699969648
	.word	4031954881
	.word	1161551928
	.word	2699904683
	.word	4025827266
	.word	1192585972
	.word	2699838237
	.word	4019830723
	.word	1223485667
	.word	2699770338
	.word	4013932485
	.word	1254248134
	.word	2699701015
	.word	4008165318
	.word	1284870557
	.word	2699630298
	.word	4002512839
	.word	1315350177
	.word	2699558217
	.word	3996991432
	.word	1345684297
	.word	2699484803
	.word	3991584714
	.word	1375870280
	.word	2699410085
	.word	3986309067
	.word	1405905550
	.word	2699334096
	.word	3981164492
	.word	1435787595
	.word	2699256865
	.word	3976150990
	.word	1465513965
	.word	2699178426
	.word	3971268559
	.word	1495082274
	.word	2699098809
	.word	3966500816
	.word	1524490197
	.word	2699018046
	.word	3961880530
	.word	1553735477
	.word	2698936170
	.word	3957391315
	.word	1582815918
	.word	2698853213
	.word	3953016788
	.word	1611729391
	.word	2698769207
	.word	3948789718
	.word	1640473830
	.word	2698684185
	.word	3944693719
	.word	1669047236
	.word	2698598180
	.word	3940728792
	.word	1697447675
	.word	2698511223
	.word	3936911322
	.word	1725673276
	.word	2698423348
	.word	3933208539
	.word	1753722236
	.word	2698334587
	.word	3929653212
	.word	1781592816
	.word	2698244973
	.word	3926228958
	.word	1776475670
	.word	2698233276
	.word	888258419
	.word	1748933968
	.word	2698018107
	.word	874479477
	.word	1721819260
	.word	2697806273
	.word	860929911
	.word	1695124926
	.word	2697597723
	.word	847576953
	.word	1668844450
	.word	2697392407
	.word	834436987
	.word	1642971415
	.word	2697190274
	.word	821510013
	.word	1617499504
	.word	2696991275
	.word	808763263
	.word	1592422499
	.word	2696795361
	.word	796229505
	.word	1567734276
	.word	2696602484
	.word	783875971
	.word	1543428809
	.word	2696412598
	.word	771735429
	.word	1519500163
	.word	2696225655
	.word	759758727
	.word	1495942497
	.word	2696041611
	.word	747995017
	.word	1472750058
	.word	2695860420
	.word	736395147
	.word	1449917185
	.word	2695682038
	.word	724975501
	.word	1427438303
	.word	2695506422
	.word	713736079
	.word	1405307923
	.word	2695333528
	.word	702676880
	.word	1383520643
	.word	2695163315
	.word	691781522
	.word	1362071144
	.word	2694995741
	.word	681050004
	.word	1340954188
	.word	2694830765
	.word	670498709
	.word	1320164620
	.word	2694668346
	.word	660094871
	.word	1299697365
	.word	2694508446
	.word	649871257
	.word	1279547425
	.word	2694351024
	.word	639795098
	.word	1259709881
	.word	2694196043
	.word	629866396
	.word	1240179889
	.word	2694043465
	.word	620101533
	.word	1220952682
	.word	2693893253
	.word	610500511
	.word	1202023565
	.word	2693745369
	.word	601030560
	.word	1183387917
	.word	2693599778
	.word	591708066
	.word	1165041188
	.word	2693456444
	.word	582533027
	.word	1146978899
	.word	2693315333
	.word	573505445
	.word	1129196639
	.word	2693176409
	.word	564608934
	.word	1111690068
	.word	2693039639
	.word	555859880
	.word	1094454911
	.word	2692904989
	.word	547241897
	.word	1077486960
	.word	2692772427
	.word	538754986
	.word	2121564146
	.word	2432493824
	.word	1060798295
	.word	2088672343
	.word	2432236857
	.word	1044348762
	.word	2056290480
	.word	2431983873
	.word	1028161373
	.word	2024410651
	.word	2431734812
	.word	1012219743
	.word	1993025073
	.word	2431489612
	.word	996523874
	.word	1962126083
	.word	2431248214
	.word	981073764
	.word	1931706138
	.word	2431010558
	.word	965869414
	.word	1901757810
	.word	2430776587
	.word	950894441
	.word	1872273788
	.word	2430546243
	.word	936148843
	.word	1843246873
	.word	2430319470
	.word	921632622
	.word	1814669979
	.word	2430096213
	.word	907345776
	.word	1786536129
	.word	2429876418
	.word	893288306
	.word	1758838453
	.word	2429660029
	.word	879427444
	.word	1731570191
	.word	2429446996
	.word	865795958
	.word	1704724683
	.word	2429237266
	.word	852377465
	.word	1678295377
	.word	2429030787
	.word	839171963
	.word	1652275819
	.word	2428827509
	.word	826146685
	.word	1626659656
	.word	2428627383
	.word	813350783
	.word	1601440636
	.word	2428430359
	.word	800735105
	.word	1576612600
	.word	2428236390
	.word	788316035
	.word	1552169487
	.word	2428045428
	.word	776093573
	.word	1528105330
	.word	2427857427
	.word	764067719
	.word	1504414253
	.word	2427672340
	.word	752222088
	.word	1481090471
	.word	2427490123
	.word	740556682
	.word	1458128292
	.word	2427310731
	.word	729087884
	.word	1435522108
	.word	2427134120
	.word	717782926
	.word	1413266401
	.word	2426960248
	.word	706641808
	.word	1391355736
	.word	2426789071
	.word	695697297
	.word	1369784765
	.word	2426620547
	.word	684916627
	.word	1348548220
	.word	2426454637
	.word	674283413
	.word	1327640918
	.word	2426291299
	.word	663830422
	.word	1307057754
	.word	2426130493
	.word	653541272
	.word	1286793701
	.word	2425972180
	.word	643415962
	.word	1266843814
	.word	2425816321
	.word	633438107
	.word	1247203221
	.word	2425662879
	.word	623624093
	.word	1227867128
	.word	2425511816
	.word	613957534
	.word	1208830812
	.word	2425363095
	.word	604438432
	.word	1190089628
	.word	2425216679
	.word	595066785
	.word	1171638998
	.word	2425072534
	.word	585842595
	.word	1153474419
	.word	2424930623
	.word	576749476
	.word	1135591456
	.word	2424790912
	.word	567820198
	.word	1117985742
	.word	2424653368
	.word	559005607
	.word	1100652980
	.word	2424517955
	.word	550338473
	.word	1083588937
	.word	2424384643
	.word	541818794
	.word	2133578895
	.word	2164152233
	.word	1066811222
	.word	2100500820
	.word	2163893811
	.word	1050263385
	.word	2067935573
	.word	2163639395
	.word	1033977692
	.word	2035875204
	.word	2163388923
	.word	1017954142
	.word	2004311884
	.word	2163142335
	.word	1002176353
	.word	1973237909
	.word	2162899569
	.word	986627939
	.word	1942645691
	.word	2162660567
	.word	971341670
	.word	1912527761
	.word	2162425271
	.word	956284776
	.word	1882876766
	.word	2162193623
	.word	941457258
	.word	1853685468
	.word	2161965566
	.word	926859117
	.word	1824946738
	.word	2161741044
	.word	912490351
	.word	1796653562
	.word	2161520004
	.word	898350961
	.word	1768799030
	.word	2161302390
	.word	884408179
	.word	1741376343
	.word	2161088151
	.word	870711158
	.word	1714378805
	.word	2160877232
	.word	857210744
	.word	1687799825
	.word	2160669584
	.word	843923322
	.word	1661632914
	.word	2160465155
	.word	830832508
	.word	1635871684
	.word	2160263896
	.word	817954686
	.word	1610509844
	.word	2160065756
	.word	805273472
	.word	1585541203
	.word	2159870689
	.word	792788866
	.word	1560959665
	.word	2159678645
	.word	780500868
	.word	1536759229
	.word	2159489579
	.word	768393094
	.word	1512933985
	.word	2159303445
	.word	756481928
	.word	1489478118
	.word	2159120196
	.word	744750986
	.word	1466385900
	.word	2158939788
	.word	733216651
	.word	1443651694
	.word	2158762177
	.word	721846157
	.word	1421269949
	.word	2158587319
	.word	710655887
	.word	1399235201
	.word	2158415173
	.word	699629457
	.word	1377542070
	.word	2158245695
	.word	688783251
	.word	1356185259
	.word	2158078845
	.word	678100884
	.word	1335159556
	.word	2157914582
	.word	667598742
	.word	1314459825
	.word	2157752865
	.word	657244056
	.word	1294081015
	.word	2157593656
	.word	647053209
	.word	1274018148
	.word	2157436915
	.word	637026203
	.word	1254266328
	.word	2157282604
	.word	627146652
	.word	1234820731
	.word	2157130685
	.word	617430942
	.word	1215676610
	.word	2156981122
	.word	607862687
	.word	1196829291
	.word	2156833877
	.word	598425505
	.word	1178274172
	.word	2156688915
	.word	589152162
	.word	1160006725
	.word	2156546201
	.word	580026276
	.word	1142022487
	.word	2156405699
	.word	571031461
	.word	1124317070
	.word	2156267375
	.word	562167719
	.word	1106886149
	.word	2156131196
	.word	553451432
	.word	1089725470
	.word	2155997128
	.word	544882601
	.word	2145661685
	.word	1895811174
	.word	1072840533
	.word	2112396284
	.word	1895551288
	.word	1056210776
	.word	2079646615
	.word	1895295431
	.word	1039843163
	.word	2047404683
	.word	1895043541
	.word	1023721309
	.word	2015662615
	.word	1894795556
	.word	1007845216
	.word	1984412663
	.word	1894551416
	.word	992214882
	.word	1953647196
	.word	1894311061
	.word	976846693
	.word	1923358704
	.word	1894074432
	.word	961691495
	.word	1893539791
	.word	1893841472
	.word	946782058
	.word	1864183178
	.word	1893612123
	.word	932101996
	.word	1835281696
	.word	1893386330
	.word	917651310
	.word	1806828291
	.word	1893164038
	.word	903430000
	.word	1778816015
	.word	1892945192
	.word	889421683
	.word	1751238028
	.word	1892729739
	.word	875642741
	.word	1724087599
	.word	1892517626
	.word	862060407
	.word	1697358099
	.word	1892308802
	.word	848691065
	.word	1671043000
	.word	1892103215
	.word	835534715
	.word	1645135880
	.word	1891900816
	.word	822591357
	.word	1619630412
	.word	1891701555
	.word	809828223
	.word	1594520370
	.word	1891505382
	.word	797278081
	.word	1569799623
	.word	1891312252
	.word	784908163
	.word	1545462136
	.word	1891122115
	.word	772751237
	.word	1521501966
	.word	1890934926
	.word	760774535
	.word	1497913265
	.word	1890750639
	.word	748978057
	.word	1474690272
	.word	1890569210
	.word	737361803
	.word	1451827318
	.word	1890390593
	.word	725925773
	.word	1429318822
	.word	1890214745
	.word	714669966
	.word	1407159288
	.word	1890041624
	.word	703594384
	.word	1385343305
	.word	1889871187
	.word	692682642
	.word	1363865548
	.word	1889703392
	.word	681951124
	.word	1342720772
	.word	1889538198
	.word	671383445
	.word	1321903816
	.word	1889375566
	.word	660963223
	.word	1301409597
	.word	1889215454
	.word	650723225
	.word	1281233112
	.word	1889057826
	.word	640630682
	.word	1261369433
	.word	1888902641
	.word	630701980
	.word	1241813713
	.word	1888749862
	.word	620920733
	.word	1222561176
	.word	1888599451
	.word	611303327
	.word	1203607122
	.word	1888451373
	.word	601816992
	.word	1184946923
	.word	1888305590
	.word	592494498
	.word	1166576023
	.word	1888162067
	.word	583303075
	.word	1148489939
	.word	1888020770
	.word	574259109
	.word	1130684253
	.word	1887881663
	.word	565362598
	.word	1113154618
	.word	1887744712
	.word	556597160
	.word	1095896755
	.word	1887609885
	.word	547962793
	.word	1078906451
	.word	1887477149
	.word	539475882
	.word	2124359113
	.word	1627209292
	.word	1062190935
	.word	2091423978
	.word	1626951986
	.word	1045725018
	.word	2058999455
	.word	1626698669
	.word	1029521244
	.word	2027077627
	.word	1626449280
	.word	1013546847
	.word	1995650701
	.word	1626203757
	.word	997834593
	.word	1964711005
	.word	1625962041
	.word	982368100
	.word	1934250984
	.word	1625724072
	.word	967147366
	.word	1904263202
	.word	1625489792
	.word	952156009
	.word	1874740338
	.word	1625259145
	.word	937394027
	.word	1845675183
	.word	1625032073
	.word	922861421
	.word	1817060641
	.word	1624808522
	.word	908541808
	.word	1788889727
	.word	1624588437
	.word	894467954
	.word	1761155563
	.word	1624371764
	.word	880590708
	.word	1733851376
	.word	1624158450
	.word	866942838
	.word	1706970502
	.word	1623948443
	.word	853507960
	.word	1680506378
	.word	1623741692
	.word	840269690
	.word	1654452541
	.word	1623538146
	.word	827244413
	.word	1628802632
	.word	1623337757
	.word	814415743
	.word	1603550388
	.word	1623140473
	.word	801783681
	.word	1578689643
	.word	1622946249
	.word	789364611
	.word	1554214329
	.word	1622755035
	.word	777125764
	.word	1530118469
	.word	1622566787
	.word	765083526
	.word	1506396181
	.word	1622381456
	.word	753221512
	.word	1483041673
	.word	1622198999
	.word	741539722
	.word	1460049243
	.word	1622019371
	.word	730038156
	.word	1437413278
	.word	1621842527
	.word	718716814
	.word	1415128250
	.word	1621668425
	.word	707575696
	.word	1393188720
	.word	1621497023
	.word	696614801
	.word	1371589331
	.word	1621328278
	.word	685817747
	.word	1350324810
	.word	1621162149
	.word	675184533
	.word	1329389964
	.word	1620998595
	.word	664715158
	.word	1308779683
	.word	1620837577
	.word	654409624
	.word	1288488935
	.word	1620679056
	.word	644267930
	.word	1268512765
	.word	1620522992
	.word	634273691
	.word	1248846298
	.word	1620369348
	.word	624443293
	.word	1229484730
	.word	1620218085
	.word	614760350
	.word	1210423336
	.word	1620069168
	.word	605224864
	.word	1191657462
	.word	1619922560
	.word	595836833
	.word	1173182525
	.word	1619778224
	.word	586612643
	.word	1154994016
	.word	1619636127
	.word	577519524
	.word	1137087494
	.word	1619496232
	.word	568557478
	.word	1119458586
	.word	1619358506
	.word	559742887
	.word	1102102989
	.word	1619222916
	.word	551075752
	.word	1085016466
	.word	1619089427
	.word	542523306
	.word	2136389690
	.word	1358867824
	.word	1068203862
	.word	2103268038
	.word	1358609062
	.word	1051656025
	.word	2070659890
	.word	1358354310
	.word	1035353947
	.word	2038557284
	.word	1358103509
	.word	1019297630
	.word	2006952382
	.word	1357856595
	.word	1003487073
	.word	1975837470
	.word	1357613510
	.word	987938659
	.word	1945204949
	.word	1357374194
	.word	972619621
	.word	1915047342
	.word	1357138587
	.word	957546344
	.word	1885357284
	.word	1356906634
	.word	942702442
	.word	1856127529
	.word	1356678276
	.word	928087916
	.word	1827350939
	.word	1356453459
	.word	913686383
	.word	1799020489
	.word	1356232128
	.word	899530609
	.word	1771129261
	.word	1356014227
	.word	885587827
	.word	1743670447
	.word	1355799705
	.word	871858037
	.word	1716637342
	.word	1355588509
	.word	858341240
	.word	1690023347
	.word	1355380587
	.word	845021050
	.word	1663821964
	.word	1355175889
	.word	831930236
	.word	1638026795
	.word	1354974364
	.word	819036030
	.word	1612631544
	.word	1354775964
	.word	806338432
	.word	1587630009
	.word	1354580639
	.word	793837442
	.word	1563016087
	.word	1354388343
	.word	781516676
	.word	1538783769
	.word	1354199028
	.word	769408902
	.word	1514927138
	.word	1354012648
	.word	757481352
	.word	1491440369
	.word	1353829158
	.word	745734025
	.word	1468317730
	.word	1353648512
	.word	734183307
	.word	1445553573
	.word	1353470667
	.word	722796429
	.word	1423142342
	.word	1353295580
	.word	711589775
	.word	1401078565
	.word	1353123206
	.word	700563345
	.word	1379356855
	.word	1352953505
	.word	689700754
	.word	1357971910
	.word	1352786436
	.word	679002004
	.word	1336918507
	.word	1352621956
	.word	668483478
	.word	1316191506
	.word	1352460026
	.word	658112407
	.word	1295785848
	.word	1352300607
	.word	647905177
	.word	1275696551
	.word	1352143659
	.word	637861787
	.word	1255918709
	.word	1351989145
	.word	627982236
	.word	1236447494
	.word	1351837026
	.word	618233758
	.word	1217278153
	.word	1351687266
	.word	608649119
	.word	1198406004
	.word	1351539827
	.word	599211937
	.word	1179826441
	.word	1351394674
	.word	589922210
	.word	1161534927
	.word	1351251772
	.word	580779940
	.word	1143526998
	.word	1351111085
	.word	571785125
	.word	1125798255
	.word	1350972579
	.word	562921383
	.word	1108344371
	.word	1350836220
	.word	554188712
	.word	1091161084
	.word	1350701976
	.word	545603497
	.word	1074244199
	.word	1350569813
	.word	537132971
	.word	2115179173
	.word	1090266661
	.word	1057603416
	.word	2082386360
	.word	1090010467
	.word	1041203035
	.word	2050101951
	.word	1089758245
	.word	1025064797
	.word	2018318067
	.word	1089509934
	.word	1009172320
	.word	1987026945
	.word	1089265472
	.word	993525602
	.word	1956220948
	.word	1089024800
	.word	978124645
	.word	1925892553
	.word	1088787860
	.word	962969447
	.word	1896034357
	.word	1088554592
	.word	948027241
	.word	1866639069
	.word	1088324942
	.word	933330796
	.word	1837699512
	.word	1088098851
	.word	918863726
	.word	1809208622
	.word	1087876266
	.word	904626032
	.word	1781159442
	.word	1087657132
	.word	890601330
	.word	1753545125
	.word	1087441395
	.word	876789621
	.word	1726358927
	.word	1087229003
	.word	863190903
	.word	1699594213
	.word	1087019904
	.word	849805177
	.word	1673244447
	.word	1086814046
	.word	836632443
	.word	1647303196
	.word	1086611380
	.word	823672701
	.word	1621764127
	.word	1086411856
	.word	810893183
	.word	1596621005
	.word	1086215426
	.word	798326657
	.word	1571867691
	.word	1086022040
	.word	785956739
	.word	1547498141
	.word	1085831653
	.word	773767045
	.word	1523506406
	.word	1085644218
	.word	761773959
	.word	1499886629
	.word	1085459688
	.word	749961097
	.word	1476633042
	.word	1085278020
	.word	738328459
	.word	1453739968
	.word	1085099168
	.word	726892428
	.word	1431201819
	.word	1084923088
	.word	715620238
	.word	1409013092
	.word	1084749739
	.word	704528272
	.word	1387168368
	.word	1084579077
	.word	693600146
	.word	1365662316
	.word	1084411061
	.word	682852243
	.word	1344489685
	.word	1084245650
	.word	672268181
	.word	1323645304
	.word	1084082803
	.word	661831575
	.word	1303124086
	.word	1083922481
	.word	651575192
	.word	1282921019
	.word	1083764644
	.word	641482650
	.word	1263031172
	.word	1083609255
	.word	631537564
	.word	1243449689
	.word	1083456275
	.word	621739933
	.word	1224171789
	.word	1083305666
	.word	612106143
	.word	1205192764
	.word	1083157392
	.word	602619808
	.word	1186507982
	.word	1083011418
	.word	593264546
	.word	1168112881
	.word	1082867706
	.word	584073123
	.word	1150002969
	.word	1082726222
	.word	575012773
	.word	1132173826
	.word	1082586932
	.word	566099878
	.word	1114621098
	.word	1082449801
	.word	557334439
	.word	1097340499
	.word	1082314797
	.word	548683689
	.word	1080327812
	.word	1082181885
	.word	540180394
	.word	2127157763
	.word	821924788
	.word	1063599959
	.word	2094179238
	.word	821667143
	.word	1047101274
	.word	2061711999
	.word	821413493
	.word	1030864732
	.word	2029748117
	.word	821163775
	.word	1014890335
	.word	1998279789
	.word	820917929
	.word	999161697
	.word	1967299332
	.word	820675894
	.word	983662436
	.word	1936799183
	.word	820437612
	.word	968408934
	.word	1906771895
	.word	820203023
	.word	953401192
	.word	1877210137
	.word	819972072
	.word	938622827
	.word	1848106691
	.word	819744702
	.word	924073837
	.word	1819454453
	.word	819520856
	.word	909737839
	.word	1791246426
	.word	819300481
	.word	895647602
	.word	1763475724
	.word	819083522
	.word	881753972
	.word	1736135567
	.word	818869927
	.word	868089718
	.word	1709219280
	.word	818659644
	.word	854622072
	.word	1682720291
	.word	818452620
	.word	841383802
	.word	1656632131
	.word	818248807
	.word	828325756
	.word	1630948431
	.word	818048153
	.word	815497086
	.word	1605662919
	.word	817850610
	.word	802848640
	.word	1580769423
	.word	817656129
	.word	790396802
	.word	1556261864
	.word	817464664
	.word	778141572
	.word	1532134261
	.word	817276167
	.word	766082950
	.word	1508380720
	.word	817090592
	.word	754204552
	.word	1484995445
	.word	816907895
	.word	742506378
	.word	1461972725
	.word	816728030
	.word	731004812
	.word	1439306938
	.word	816550953
	.word	719667086
	.word	1416992553
	.word	816376622
	.word	708509583
	.word	1395024119
	.word	816204994
	.word	697532305
	.word	1373396275
	.word	816036026
	.word	686718867
	.word	1352103739
	.word	815869678
	.word	676069269
	.word	1331141314
	.word	815705910
	.word	665583510
	.word	1310503881
	.word	815544680
	.word	655261592
	.word	1290186401
	.word	815385949
	.word	645103513
	.word	1270183915
	.word	815229680
	.word	635109275
	.word	1250491539
	.word	815075833
	.word	625262493
	.word	1231104464
	.word	814924372
	.word	615563166
	.word	1212017959
	.word	814775258
	.word	606027680
	.word	1193227362
	.word	814628457
	.word	596623265
	.word	1174728086
	.word	814483931
	.word	587382691
	.word	1156515615
	.word	814341646
	.word	578273188
	.word	1138585503
	.word	814201567
	.word	569311142
	.word	1120933371
	.word	814063660
	.word	560480167
	.word	1103554910
	.word	813927891
	.word	551796648
	.word	1086445876
	.word	813794226
	.word	543244202
	.word	2139204189
	.word	553583445
	.word	1069612886
	.word	2106038902
	.word	553324341
	.word	1053032281
	.word	2073387795
	.word	553069254
	.word	1036713819
	.word	2041242897
	.word	552818122
	.word	1020641118
	.word	2009596359
	.word	552570884
	.word	1004814176
	.word	1978440455
	.word	552327478
	.word	989232995
	.word	1947767579
	.word	552087846
	.word	973897573
	.word	1917570242
	.word	551851930
	.word	958807912
	.word	1887841071
	.word	551619670
	.word	943931242
	.word	1858572808
	.word	551391012
	.word	929300332
	.word	1829758307
	.word	551165899
	.word	914898799
	.word	1801390534
	.word	550944276
	.word	900710257
	.word	1773462562
	.word	550726088
	.word	886751091
	.word	1745967574
	.word	550511284
	.word	873004917
	.word	1718898855
	.word	550299809
	.word	859471735
	.word	1692249799
	.word	550091614
	.word	846135162
	.word	1666013897
	.word	549886646
	.word	833027964
	.word	1640184746
	.word	549684855
	.word	820100990
	.word	1614756038
	.word	549486194
	.word	807387008
	.word	1589721566
	.word	549290612
	.word	794869634
	.word	1565075218
	.word	549098062
	.word	782548868
	.word	1540810976
	.word	548908498
	.word	770424710
	.word	1516922916
	.word	548721872
	.word	758480775
	.word	1493405206
	.word	548538140
	.word	746717065
	.word	1470252104
	.word	548357257
	.word	735149963
	.word	1447457958
	.word	548179177
	.word	723746701
	.word	1425017202
	.word	548003859
	.word	712523663
	.word	1402924358
	.word	547831259
	.word	701480849
	.word	1381174032
	.word	547661334
	.word	690601874
	.word	1359760914
	.word	547494044
	.word	679903124
	.word	1338679775
	.word	547329348
	.word	669351830
	.word	1317925468
	.word	547167205
	.word	658980759
	.word	1297492928
	.word	547007575
	.word	648757145
	.word	1277377165
	.word	546850421
	.word	638697370
	.word	1257573267
	.word	546695703
	.word	628801436
	.word	1238076401
	.word	546543384
	.word	619052958
	.word	1218881805
	.word	546393426
	.word	609451935
	.word	1199984794
	.word	546245793
	.word	600014753
	.word	1181380755
	.word	546100449
	.word	590708642
	.word	1163065144
	.word	545957358
	.word	581549988
	.word	1145033490
	.word	545816486
	.word	572538789
	.word	1127281391
	.word	545677798
	.word	563658662
	.word	1109804513
	.word	545541260
	.word	554925992
	.word	1092598589
	.word	545406838
	.word	546308009
	.word	1075659418
	.word	545274501
	.word	537853867
	.word	2117965729
	.word	284982063
	.word	1058996056
	.word	2085129713
	.word	284725532
	.word	1042579290
	.word	2052802774
	.word	284472978
	.word	1026424669
	.word	2020977016
	.word	284224339
	.word	1010499423
	.word	1989644672
	.word	283979555
	.word	994836322
	.word	1958798090
	.word	283738566
	.word	979418980
	.word	1928429741
	.word	283501313
	.word	964231015
	.word	1898532209
	.word	283267739
	.word	949288809
	.word	1869098195
	.word	283037786
	.word	934559595
	.word	1840120514
	.word	282811398
	.word	920076142
	.word	1811592089
	.word	282588519
	.word	905805680
	.word	1783505957
	.word	282369096
	.word	891764594
	.word	1755855260
	.word	282153075
	.word	877936500
	.word	1728633248
	.word	281940403
	.word	864337783
	.word	1701833273
	.word	281731028
	.word	850935673
	.word	1675448794
	.word	281524900
	.word	837746555
	.word	1649473368
	.word	281321967
	.word	824754045
	.word	1623900654
	.word	281122180
	.word	811974527
	.word	1598724408
	.word	280925490
	.word	799375233
	.word	1573938483
	.word	280731850
	.word	786988931
	.word	1549536829
	.word	280541212
	.word	774782853
	.word	1525513487
	.word	280353530
	.word	762773383
	.word	1501862592
	.word	280168758
	.word	750944137
	.word	1478578371
	.word	279986850
	.word	739311498
	.word	1455655138
	.word	279807762
	.word	727842700
	.word	1433087297
	.word	279631451
	.word	716554126
	.word	1410869338
	.word	279457873
	.word	705445776
	.word	1388995836
	.word	279286986
	.word	694517650
	.word	1367461452
	.word	279118749
	.word	683753363
	.word	1346260927
	.word	278953119
	.word	673152917
	.word	1325389086
	.word	278790058
	.word	662716311
	.word	1304840833
	.word	278629525
	.word	652443544
	.word	1284611151
	.word	278471481
	.word	642318234
	.word	1264695101
	.word	278315886
	.word	632356763
	.word	1245087821
	.word	278162705
	.word	622559133
	.word	1225784523
	.word	278011898
	.word	612908959
	.word	1206780496
	.word	277863429
	.word	603406240
	.word	1188071098
	.word	277717261
	.word	594050978
	.word	1169651763
	.word	277573360
	.word	584843171
	.word	1151517993
	.word	277431690
	.word	575782820
	.word	1133665361
	.word	277292217
	.word	566853542
	.word	1116089509
	.word	277154905
	.word	558055335
	.word	1098786145
	.word	277019723
	.word	549404585
	.word	1081751045
	.word	276886636
	.word	540884906
	.word	2129960099
	.word	16640313
	.word	1064992599
	.word	2096938128
	.word	16382329
	.word	1048477529
	.word	2064428116
	.word	16128345
	.word	1032224604
	.word	2032422124
	.word	15878298
	.word	1016233822
	.word	2000912340
	.word	15632128
	.word	1000472417
	.word	1969891070
	.word	15389774
	.word	984956771
	.word	1939350739
	.word	15151178
	.word	969686886
	.word	1909283893
	.word	14916280
	.word	954662760
	.word	1879683190
	.word	14685025
	.word	939851627
	.word	1850541403
	.word	14457355
	.word	925286253
	.word	1821851418
	.word	14233214
	.word	910933871
	.word	1793606230
	.word	14012549
	.word	896827249
	.word	1765798942
	.word	13795304
	.word	882917236
	.word	1738422767
	.word	13581428
	.word	869220214
	.word	1711471020
	.word	13370867
	.word	855752568
	.word	1684937122
	.word	13163571
	.word	842481530
	.word	1658814593
	.word	12959489
	.word	829423484
	.word	1633097056
	.word	12758571
	.word	816562046
	.word	1607778233
	.word	12560767
	.word	803897216
	.word	1582851942
	.word	12366031
	.word	791445378
	.word	1558312097
	.word	12174313
	.word	779173764
	.word	1534152708
	.word	11985568
	.word	767098758
	.word	1510367874
	.word	11799749
	.word	755203976
	.word	1486951791
	.word	11616811
	.word	743489418
	.size	rows, 6132

	.type	seeds,@object
	.p2align	1, 0x0
seeds:
	.half	32640
	.half	32388
	.half	32140
	.half	31896
	.half	31655
	.half	31418
	.half	31184
	.half	30954
	.half	30728
	.half	30504
	.half	30284
	.half	30067
	.half	29853
	.half	29642
	.half	29434
	.half	29229
	.half	29026
	.half	28827
	.half	28630
	.half	28436
	.half	28244
	.half	28056
	.half	27869
	.half	27685
	.half	27504
	.half	27324
	.half	27148
	.half	26973
	.half	26801
	.half	26631
	.half	26462
	.half	26297
	.half	26133
	.half	25971
	.half	25811
	.half	25653
	.half	25497
	.half	25343
	.half	25191
	.half	25041
	.half	24892
	.half	24745
	.half	24600
	.half	24457
	.half	24315
	.half	24175
	.half	24036
	.half	23899
	.half	23764
	.half	23630
	.half	23498
	.half	23367
	.half	23237
	.half	23109
	.half	22982
	.half	22857
	.half	22733
	.half	22611
	.half	22490
	.half	22370
	.half	22251
	.half	22134
	.half	22017
	.half	21902
	.half	21789
	.half	21676
	.half	21565
	.half	21454
	.half	21345
	.half	21237
	.half	21130
	.half	21024
	.half	20919
	.half	20815
	.half	20713
	.half	20611
	.half	20510
	.half	20410
	.half	20311
	.half	20214
	.half	20117
	.half	20021
	.half	19925
	.half	19831
	.half	19738
	.half	19645
	.half	19554
	.half	19463
	.half	19373
	.half	19284
	.half	19196
	.half	19108
	.half	19022
	.half	18936
	.half	18851
	.half	18766
	.half	18683
	.half	18600
	.half	18518
	.half	18437
	.half	18356
	.half	18276
	.half	18197
	.half	18118
	.half	18040
	.half	17963
	.half	17886
	.half	17810
	.half	17735
	.half	17660
	.half	17586
	.half	17513
	.half	17440
	.half	17368
	.half	17296
	.half	17225
	.half	17155
	.half	17085
	.half	17015
	.half	16947
	.half	16878
	.half	16811
	.half	16744
	.half	16677
	.half	16611
	.half	16546
	.half	16481
	.half	16416
	.size	seeds, 256

	.section	".note.GNU-stack","",@progbits
