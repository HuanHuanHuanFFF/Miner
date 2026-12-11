	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	rc_regs
	.p2align	2
	.type	rc_regs,@function
rc_regs:
	srli	a4, a0, 23
	slli	a5, a0, 9
	lui	a6, 16
	srli	a7, a3, 16
	slli	a1, a1, 8
	snez	a4, a4
	srli	a5, a5, 9
	addi	a6, a6, -1
	slli	a4, a4, 23
	and	a3, a3, a6
	or	a4, a4, a5
	slli	a5, a4, 1
	addi	a5, a5, 1
	and	a6, a5, a6
	mul	a2, a5, a2
	not	a5, a7
	srli	a4, a4, 15
	mul	a4, a4, a3
	mul	a3, a6, a3
	add	a2, a2, a4
	srli	a3, a3, 16
	sub	a1, a1, a2
	sub	a1, a1, a3
	add	a5, a1, a5
	add	a1, a1, a7
	srli	a5, a5, 31
	srli	a1, a1, 31
	xor	a5, a5, a1
	xori	a1, a1, 1
	seqz	a2, a5
	add	a0, a1, a0
	addi	a2, a2, -1
	or	a0, a2, a0
	ret
.Lfunc_end0:
	.size	rc_regs, .Lfunc_end0-rc_regs

	.globl	rc_entry
	.p2align	2
	.type	rc_entry,@function
rc_entry:
	lw	a1, 16(a0)
	lw	a2, 0(a0)
	andi	a3, a1, 1
	bnez	a3, .LBB1_2
	lw	a3, 4(a0)
	lw	a4, 8(a0)
	lw	a0, 12(a0)
	slli	a5, a2, 9
	srli	a6, a2, 23
	lui	a7, 16
	srli	a5, a5, 9
	snez	a6, a6
	addi	a7, a7, -1
	slli	a6, a6, 23
	or	a5, a6, a5
	slli	a6, a5, 1
	and	t0, a0, a7
	srli	a0, a0, 16
	srli	a5, a5, 15
	slli	a3, a3, 8
	addi	a6, a6, 1
	mul	a5, t0, a5
	and	a7, a6, a7
	mul	a4, a4, a6
	not	a6, a0
	mul	a7, t0, a7
	add	a4, a5, a4
	srli	a5, a7, 16
	sub	a3, a3, a4
	sub	a3, a3, a5
	add	a6, a3, a6
	add	a0, a3, a0
	srli	a3, a6, 31
	srli	a0, a0, 31
	xor	a3, a3, a0
	xori	a0, a0, 1
	seqz	a3, a3
	add	a0, a0, a2
	addi	a2, a3, -1
	or	a2, a2, a0
.LBB1_2:
	lui	a0, 524288
	and	a0, a1, a0
	or	a0, a2, a0
	ret
.Lfunc_end1:
	.size	rc_entry, .Lfunc_end1-rc_entry

	.section	".note.GNU-stack","",@progbits
