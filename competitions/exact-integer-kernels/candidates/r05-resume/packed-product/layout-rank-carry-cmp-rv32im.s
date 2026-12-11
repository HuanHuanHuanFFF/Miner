	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	eik_tanh
	.p2align	2
	.type	eik_tanh,@function
eik_tanh:
	slli	a1, a0, 1
	lui	a2, 785280
	srli	a1, a1, 1
	add	a1, a1, a2
	srli	a2, a1, 19
	li	a3, 7
	bgeu	a2, a3, .LBB0_2
	srli	a2, a1, 10
	lui	a3, %hi(disp)
	addi	a3, a3, %lo(disp)
	lui	a4, 1
	andi	a2, a2, -4
	add	a2, a3, a2
	lw	a2, 0(a2)
	lui	a3, %hi(rows)
	addi	a3, a3, %lo(rows)
	addi	a4, a4, -1
	and	a5, a0, a4
	srli	a6, a2, 12
	and	a2, a2, a4
	sltu	a2, a5, a2
	xori	a2, a2, 1
	add	a2, a6, a2
	slli	a4, a2, 3
	add	a3, a3, a4
	lw	a4, 0(a3)
	lui	a5, %hi(dig)
	addi	a5, a5, %lo(dig)
	lw	a3, 4(a3)
	slli	a6, a4, 9
	srli	a6, a6, 9
	sub	a1, a1, a6
	slli	a6, a3, 16
	srli	a3, a3, 16
	srli	a6, a6, 16
	mul	a1, a6, a1
	srai	a6, a1, 20
	add	a3, a6, a3
	lui	a6, 260080
	addi	a6, a6, 886
	add	a2, a3, a2
	add	a3, a3, a6
	srli	a6, a2, 1
	andi	a6, a6, -4
	add	a5, a5, a6
	lui	a6, 524288
	srli	a4, a4, 27
	not	a1, a1
	slli	a1, a1, 12
	lw	a5, 0(a5)
	srli	a1, a1, 12
	slli	a2, a2, 2
	srl	a1, a1, a4
	srl	a2, a5, a2
	andi	a2, a2, 15
	sltu	a1, a1, a2
	add	a1, a3, a1
	and	a0, a0, a6
	or	a0, a1, a0
	ret
.LBB0_2:
	li	a0, 0
	ret
