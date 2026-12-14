	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	st_base
	.p2align	2
	.type	st_base,@function
st_base:
	lui	a1, 16
	srli	a2, a0, 19
	lui	a3, %hi(rr)
	addi	a3, a3, %lo(rr)
	slli	a4, a0, 18
	slli	a5, a0, 9
	lui	a6, 2048
	srli	a7, a0, 22
	lui	t0, 1048546
	li	t1, 10
	andi	t2, a0, 255
	andi	a2, a2, 48
	srli	t3, a4, 18
	srli	a5, a5, 9
	add	a2, a3, a2
	srli	a3, t3, 4
	or	a5, a5, a6
	srli	a4, a5, 8
	mul	a6, a4, t2
	mul	a4, a4, a4
	srli	a6, a6, 7
	lhu	t2, 2(a2)
	add	a4, a6, a4
	lw	t4, 4(a2)
	lw	t5, 8(a2)
	mul	a3, t2, a3
	li	t6, 13
	addi	a6, a1, -1
	andi	a2, a7, 30
	srli	a3, a3, 12
	add	t4, a3, t4
	xori	a3, a2, 30
	srli	a1, t4, 6
	mul	a1, a1, t3
	slli	a7, a5, 8
	srli	a1, a1, 10
	add	a1, a1, t5
	slli	t2, a5, 2
	mul	t1, a5, t1
	addi	a7, a7, 200
	addi	t2, t2, 1
	srli	a1, a1, 6
	sub	a1, a7, a1
	srli	a1, a1, 7
	slli	a7, a1, 1
	sub	a7, t2, a7
	slli	t2, a7, 1
	mul	t0, a7, t0
	add	a7, t2, a7
	srli	t2, a4, 16
	sll	t0, t0, a3
	sub	t1, t1, a7
	mul	t2, t1, t2
	add	t2, t2, t0
	and	t0, a4, a6
	bltu	a3, t6, .LBB0_2
	srli	a2, t1, 12
	mul	a2, a2, t0
	srli	a2, a2, 4
	add	a2, t2, a2
	addi	a2, a2, 255
	j	.LBB0_6
.LBB0_2:
	mul	a5, a5, a5
	slli	t3, a4, 16
	sub	a5, a5, t3
	srli	t3, t1, 14
	mul	a5, t3, a5
	srli	a5, a5, 18
	add	a5, a5, t2
	beqz	a5, .LBB0_8
	srli	t2, t1, 16
	and	t1, t1, a6
	srli	a6, a4, 17
	lui	a4, 5
	srli	a7, a7, 4
	mul	t2, t2, t0
	mul	t0, t1, t0
	mul	t1, a6, a6
	addi	a4, a4, -509
	srli	t0, t0, 16
	srli	t1, t1, 14
	add	t0, t0, t2
	mul	t1, t1, a4
	add	a4, t0, a5
	srli	a5, t1, 16
	mul	a5, a7, a5
	li	a7, 22
	srl	a3, a5, a3
	bne	a2, a7, .LBB0_5
	addi	a4, a4, 106
	srli	a2, a3, 8
	mul	a2, a2, a6
	lui	a5, 1
	srli	a2, a2, 13
	addi	a5, a5, -1743
	mul	a2, a2, a5
	srli	a2, a2, 16
	sub	a3, a3, a2
.LBB0_5:
	add	a2, a3, a4
.LBB0_6:
	srli	a2, a2, 31
.LBB0_7:
	lui	a3, 1046528
	and	a0, a0, a3
	lui	a3, 1044480
	add	a0, a0, a1
	addi	a3, a3, -1
	add	a0, a0, a3
	add	a0, a0, a2
	ret
.LBB0_8:
	li	a2, 0
	j	.LBB0_7
.Lfunc_end0:
	.size	st_base, .Lfunc_end0-st_base

	.globl	st_pure
	.p2align	2
	.type	st_pure,@function
st_pure:
	srli	a1, a0, 19
	lui	a2, %hi(rr)
	addi	a2, a2, %lo(rr)
	slli	a3, a0, 18
	slli	a4, a0, 9
	lui	a5, 2048
	andi	a1, a1, 48
	srli	a3, a3, 18
	srli	a4, a4, 9
	add	a1, a2, a1
	srli	a6, a3, 4
	lhu	a7, 2(a1)
	or	a2, a4, a5
	lw	a4, 4(a1)
	lw	a1, 8(a1)
	mul	a5, a7, a6
	srli	a5, a5, 12
	add	a4, a5, a4
	lui	a5, 1046528
	srli	a4, a4, 6
	mul	a3, a4, a3
	slli	a4, a2, 8
	addi	a4, a4, 199
	srli	a3, a3, 10
	add	a1, a3, a1
	srli	a1, a1, 6
	sub	a3, a4, a1
	andi	a4, a3, 126
	li	a6, 5
	and	a1, a0, a5
	bgeu	a6, a4, .LBB1_2
	srli	a0, a3, 7
	lui	a2, 1044480
	add	a1, a1, a2
	add	a0, a1, a0
	ret
.LBB1_2:
	lui	a5, 16
	addi	a3, a3, 1
	slli	a4, a2, 2
	srli	a6, a0, 22
	lui	a7, 1048546
	srli	t0, a2, 8
	li	t1, 10
	andi	t2, a0, 255
	li	t3, 13
	addi	a5, a5, -1
	srli	a0, a3, 7
	addi	a4, a4, 1
	andi	a3, a6, 30
	mul	t1, a2, t1
	mul	a6, t0, t2
	mul	t0, t0, t0
	slli	t2, a0, 1
	sub	t2, a4, t2
	xori	a4, a3, 30
	srli	a6, a6, 7
	add	t0, a6, t0
	slli	a6, t2, 1
	mul	a7, t2, a7
	add	a6, a6, t2
	srli	t2, t0, 16
	sll	a7, a7, a4
	sub	t1, t1, a6
	mul	t2, t1, t2
	add	t2, t2, a7
	and	a7, t0, a5
	bltu	a4, t3, .LBB1_4
	srli	a2, t1, 12
	mul	a2, a2, a7
	srli	a2, a2, 4
	add	a2, t2, a2
	addi	a2, a2, 255
	j	.LBB1_8
.LBB1_4:
	mul	a2, a2, a2
	slli	t3, t0, 16
	sub	a2, a2, t3
	srli	t3, t1, 14
	mul	a2, t3, a2
	srli	a2, a2, 18
	add	a2, a2, t2
	beqz	a2, .LBB1_9
	srli	t2, t1, 16
	and	t1, t1, a5
	srli	a5, t0, 17
	lui	t0, 5
	srli	a6, a6, 4
	mul	t2, t2, a7
	mul	a7, t1, a7
	mul	t1, a5, a5
	addi	t0, t0, -509
	srli	a7, a7, 16
	srli	t1, t1, 14
	add	a7, a7, t2
	mul	t0, t1, t0
	add	a2, a7, a2
	srli	a7, t0, 16
	mul	a6, a6, a7
	li	a7, 22
	srl	a4, a6, a4
	bne	a3, a7, .LBB1_7
	addi	a2, a2, 106
	srli	a3, a4, 8
	mul	a3, a3, a5
	lui	a5, 1
	srli	a3, a3, 13
	addi	a5, a5, -1743
	mul	a3, a3, a5
	srli	a3, a3, 16
	sub	a4, a4, a3
.LBB1_7:
	add	a2, a4, a2
.LBB1_8:
	srli	a2, a2, 31
.LBB1_9:
	add	a0, a1, a0
	lui	a1, 1044480
	addi	a1, a1, -1
	add	a0, a0, a1
	add	a0, a0, a2
	ret
.Lfunc_end1:
	.size	st_pure, .Lfunc_end1-st_pure

	.type	rr,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
rr:
	.word	34032641
	.word	65510
	.word	2804515
	.word	171
	.word	134649861
	.word	262080
	.word	11192071
	.word	683
	.word	536594965
	.word	1047864
	.word	44730183
	.word	2733
	.word	2136263508
	.word	4183408
	.word	178686381
	.word	10949
	.size	rr, 64

	.section	".note.GNU-stack","",@progbits
