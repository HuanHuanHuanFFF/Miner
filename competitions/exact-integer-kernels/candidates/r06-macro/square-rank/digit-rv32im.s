	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	entry
	.p2align	2
	.type	entry,@function
entry:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -124
	li	a3, 5
	bltu	a3, a2, .LBB0_8
	slli	a2, a0, 9
	lui	a3, 2048
	addi	a1, a1, -121
	lui	a4, 726817
	srli	a2, a2, 9
	or	a2, a2, a3
	lui	a3, %hi(cuts)
	addi	a3, a3, %lo(cuts)
	addi	a4, a4, 2039
	sll	a2, a2, a1
	sltu	a1, a4, a2
	slli	a4, a1, 5
	add	a4, a3, a4
	lw	a4, 16(a4)
	slli	a1, a1, 3
	sltu	a4, a4, a2
	slli	a4, a4, 2
	or	a1, a1, a4
	slli	a4, a1, 2
	add	a4, a3, a4
	lw	a4, 8(a4)
	sltu	a4, a4, a2
	slli	a4, a4, 1
	or	a1, a1, a4
	slli	a4, a1, 2
	add	a3, a3, a4
	lw	a3, 4(a3)
	sltu	a3, a3, a2
	or	a1, a1, a3
	slli	a2, a2, 2
	slli	a3, a1, 2
	lui	a4, %hi(mod31)
	addi	a4, a4, %lo(mod31)
	bltz	a0, .LBB0_3
	add	a3, a4, a3
	lw	a3, 0(a3)
	snez	a4, a1
	sub	a2, a2, a4
	sub	a2, a2, a3
	addi	a1, a1, 127
	j	.LBB0_4
.LBB0_3:
	add	a3, a3, a4
	lw	a3, 4(a3)
	li	a4, 126
	sub	a2, a3, a2
	sub	a1, a4, a1
.LBB0_4:
	lui	a3, 524288
	li	a4, 1
	lui	a5, %hi(log_digit)
	addi	a5, a5, %lo(log_digit)
	li	a6, 32
.LBB0_5:
	lw	a7, 0(a5)
	srl	t0, a3, a4
	addi	a4, a4, 1
	sltu	t1, a2, a7
	addi	t1, t1, -1
	and	a7, t1, a7
	and	t0, t1, t0
	sub	a2, a2, a7
	add	a3, t0, a3
	addi	a5, a5, 4
	bne	a4, a6, .LBB0_5
	andi	a2, a3, 254
	xori	a2, a2, 128
	li	a4, 130
	bgeu	a2, a4, .LBB0_8
	srli	a0, a3, 8
	slli	a3, a3, 24
	slli	a1, a1, 23
	srli	a3, a3, 31
	add	a0, a1, a0
	add	a0, a0, a3
	lui	a1, 1046528
	add	a0, a0, a1
.LBB0_8:
	ret
.Lfunc_end0:
	.size	entry, .Lfunc_end0-entry

	.type	cuts,@object
	.section	.rodata.cuts,"a",@progbits
	.p2align	2, 0x0
cuts:
	.word	0
	.word	372130558
	.word	744261117
	.word	1116391676
	.word	1488522235
	.word	1860652794
	.word	2232783353
	.word	2604913912
	.word	2977044471
	.word	3349175030
	.word	3721305589
	.word	4093436148
	.word	4294967295
	.word	4294967295
	.word	4294967295
	.word	4294967295
	.size	cuts, 64

	.type	mod31,@object
	.section	.rodata.mod31,"a",@progbits
	.p2align	2, 0x0
mod31:
	.word	0
	.word	1488522235
	.word	2977044471
	.word	170599411
	.word	1659121647
	.word	3147643883
	.word	341198823
	.word	1829721059
	.word	3318243295
	.word	511798235
	.word	2000320471
	.word	3488842707
	.word	682397646
	.size	mod31, 52

	.type	log_digit,@object
	.section	.rodata.log_digit,"a",@progbits
	.p2align	2, 0x0
log_digit:
	.word	870729690
	.word	479197128
	.word	252937144
	.word	130190385
	.word	66081634
	.word	33294988
	.word	16712020
	.word	8372267
	.word	4190214
	.word	2096129
	.word	1048321
	.word	524225
	.word	262129
	.word	131069
	.word	65536
	.word	32768
	.word	16384
	.word	8192
	.word	4096
	.word	2048
	.word	1024
	.word	512
	.word	256
	.word	128
	.word	64
	.word	32
	.word	16
	.word	8
	.word	4
	.word	2
	.word	1
	.size	log_digit, 124

	.section	".note.GNU-stack","",@progbits
