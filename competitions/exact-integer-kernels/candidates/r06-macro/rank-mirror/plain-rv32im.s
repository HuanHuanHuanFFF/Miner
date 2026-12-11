	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	probe
	.p2align	2
	.type	probe,@function
probe:
	lui	a1, 264192
	add	a1, a0, a1
	srli	a2, a1, 23
	bnez	a2, .LBB0_4
	srli	a1, a1, 14
	andi	a1, a1, -4
	lui	a2, %hi(bank)
	addi	a2, a2, %lo(bank)
	add	a1, a2, a1
	lw	a1, 0(a1)
	beqz	a1, .LBB0_4
	slli	a0, a0, 16
	lui	a2, 1048568
	srli	a3, a1, 23
	lui	a4, 8
	srli	a0, a0, 16
	add	a2, a0, a2
	sub	a4, a4, a0
	slli	a0, a1, 9
	ori	a3, a3, 256
	srli	a0, a0, 8
	mul	a4, a4, a3
	slli	a3, a3, 5
	add	a0, a3, a0
	add	a0, a0, a4
	srai	a0, a0, 10
	mul	a0, a0, a2
	srai	a0, a0, 14
	add	a1, a4, a1
	sub	a0, a1, a0
	andi	a1, a0, 224
	beqz	a1, .LBB0_4
	srli	a0, a0, 8
	lui	a1, 253952
	or	a0, a0, a1
	ret
.LBB0_4:
	li	a0, 0
	ret
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe

	.type	bank,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
bank:
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	3003595045
	.word	0
	.word	0
	.word	0
	.word	2911184145
	.word	0
	.word	0
	.word	2843746640
	.word	0
	.word	0
	.word	0
	.word	0
	.word	2734804423
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	2609568617
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	2357548794
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	2232082343
	.word	2214712142
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	2013575258
	.word	0
	.word	0
	.word	0
	.word	0
	.word	1854167601
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	1275310070
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	873121223
	.word	0
	.word	0
	.word	0
	.word	780186986
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	646119193
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	260752551
	.word	0
	.word	0
	.word	0
	.word	0
	.size	bank, 512

	.section	".note.GNU-stack","",@progbits
