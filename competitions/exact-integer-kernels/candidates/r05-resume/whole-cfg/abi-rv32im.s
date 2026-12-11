	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	before
	.p2align	2
	.type	before,@function
before:
	addi	sp, sp, -16
	sw	ra, 12(sp)
	sw	s0, 8(sp)
	mv	s0, a2
	andi	a2, a1, 254
	bnez	a2, .LBB0_2
	slli	a2, a0, 9
	slli	a0, a0, 1
	srli	a0, a0, 24
	addi	a3, a0, -118
	lui	a0, %hi(row)
	addi	a0, a0, %lo(row)
	call	cold_mt
	add	s0, a0, s0
.LBB0_2:
	mv	a0, s0
	lw	ra, 12(sp)
	lw	s0, 8(sp)
	addi	sp, sp, 16
	ret
.Lfunc_end0:
	.size	before, .Lfunc_end0-before

	.globl	after
	.p2align	2
	.type	after,@function
after:
	andi	a3, a1, 254
	beqz	a3, .LBB1_2
	mv	a0, a2
	ret
.LBB1_2:
	tail	cold_finish
.Lfunc_end1:
	.size	after, .Lfunc_end1-after

	.section	".note.GNU-stack","",@progbits
