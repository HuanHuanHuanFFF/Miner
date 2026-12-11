	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	probe
	.p2align	2
	.type	probe,@function
probe:
	slli	a1, a0, 1
	lui	a2, 788480
	srli	a1, a1, 1
	add	a1, a1, a2
	srli	a1, a1, 23
	li	a2, 5
	bgeu	a1, a2, .LBB0_2
	slli	a2, a0, 9
	lui	a3, 2048
	srai	a0, a0, 31
	lui	a4, 12
	srli	a2, a2, 9
	or	a2, a2, a3
	lui	a3, 8192
	addi	a4, a4, -1878
	sll	a1, a2, a1
	srli	a2, a1, 12
	mul	a2, a2, a4
	lui	a4, 1047156
	addi	a4, a4, 1780
	add	a2, a2, a3
	srli	a2, a2, 26
	xor	a3, a2, a0
	mul	a2, a2, a4
	sub	a3, a3, a0
	add	a1, a2, a1
	xor	a0, a1, a0
	slli	a3, a3, 23
	add	a0, a3, a0
	lui	a1, 260096
	add	a0, a0, a1
	ret
.LBB0_2:
	li	a0, 0
	ret
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe

	.section	".note.GNU-stack","",@progbits
