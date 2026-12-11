	.syntax unified
	.eabi_attribute	67, "2.09"
	.cpu	cortex-m0plus
	.eabi_attribute	6, 12
	.eabi_attribute	7, 77
	.eabi_attribute	8, 0
	.eabi_attribute	9, 1
	.eabi_attribute	34, 0
	.eabi_attribute	17, 1
	.eabi_attribute	20, 1
	.eabi_attribute	21, 0
	.eabi_attribute	23, 3
	.eabi_attribute	24, 1
	.eabi_attribute	25, 1
	.eabi_attribute	38, 1
	.eabi_attribute	14, 0
	.file	"<string>"
	.text
	.globl	entry
	.p2align	2
	.type	entry,%function
	.code	16
	.thumb_func
entry:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #4
	lsrs	r1, r0, #23
	uxtb	r1, r1
	mov	r2, r1
	subs	r2, #124
	cmp	r2, #5
	bhi	.LBB0_36
	ldr	r2, .LCPI0_0
	mov	r3, r0
	ands	r3, r2
	adds	r2, r3, r2
	adds	r2, r2, #1
	subs	r1, #121
	lsls	r2, r1
	ldr	r1, .LCPI0_1
	cmp	r2, r1
	bhi	.LBB0_3
	movs	r1, #0
	b	.LBB0_4
.LBB0_3:
	movs	r1, #1
.LBB0_4:
	lsls	r4, r1, #3
	adds	r1, r4, #4
	lsls	r5, r1, #2
	ldr	r3, .LCPI0_2
	ldr	r5, [r3, r5]
	cmp	r5, r2
	blo	.LBB0_6
	mov	r1, r4
.LBB0_6:
	adds	r4, r1, #2
	lsls	r5, r4, #2
	ldr	r5, [r3, r5]
	cmp	r5, r2
	blo	.LBB0_8
	mov	r4, r1
.LBB0_8:
	adds	r1, r4, #1
	lsls	r5, r1, #2
	ldr	r3, [r3, r5]
	cmp	r3, r2
	blo	.LBB0_10
	mov	r1, r4
.LBB0_10:
	lsls	r2, r2, #2
	cmp	r0, #0
	bmi	.LBB0_14
	cmp	r1, #0
	beq	.LBB0_13
	subs	r2, r2, #1
.LBB0_13:
	lsls	r3, r1, #2
	ldr	r4, .LCPI0_3
	ldr	r3, [r4, r3]
	subs	r3, r2, r3
	adds	r1, #127
	b	.LBB0_15
.LBB0_14:
	movs	r3, #126
	subs	r4, r3, r1
	lsls	r1, r1, #2
	ldr	r3, .LCPI0_3
	adds	r1, r1, r3
	ldr	r1, [r1, #4]
	subs	r3, r1, r2
	mov	r1, r4
.LBB0_15:
	str	r1, [sp]
	movs	r2, #1
	lsls	r2, r2, #31
	movs	r4, #4
	ldr	r5, .LCPI0_4
	b	.LBB0_17
.LBB0_16:
	adds	r5, #16
	adds	r4, r4, #4
.LBB0_17:
	subs	r6, r4, #3
	mov	r7, r2
	lsrs	r7, r6
	adds	r6, r2, r7
	ldr	r1, [r5]
	subs	r7, r3, r1
	cmp	r3, r1
	blo	.LBB0_19
	mov	r3, r7
.LBB0_19:
	blo	.LBB0_21
	mov	r2, r6
.LBB0_21:
	subs	r1, r4, #2
	mov	r6, r2
	lsrs	r6, r1
	adds	r6, r2, r6
	ldr	r1, [r5, #4]
	subs	r7, r3, r1
	cmp	r3, r1
	blo	.LBB0_23
	mov	r3, r7
.LBB0_23:
	blo	.LBB0_25
	mov	r2, r6
.LBB0_25:
	ldr	r6, [r5, #8]
	cmp	r3, r6
	blo	.LBB0_27
	subs	r1, r4, #1
	mov	r7, r2
	lsrs	r7, r1
	adds	r2, r2, r7
.LBB0_27:
	cmp	r4, #32
	beq	.LBB0_34
	subs	r6, r3, r6
	blo	.LBB0_30
	mov	r3, r6
.LBB0_30:
	ldr	r1, [r5, #12]
	subs	r7, r3, r1
	mov	r6, r2
	lsrs	r6, r4
	adds	r6, r2, r6
	cmp	r3, r1
	blo	.LBB0_32
	mov	r3, r7
.LBB0_32:
	blo	.LBB0_16
	mov	r2, r6
	b	.LBB0_16
.LBB0_34:
	movs	r1, #254
	ands	r1, r2
	movs	r3, #128
	eors	r3, r1
	cmp	r3, #130
	bhs	.LBB0_36
	lsrs	r1, r2, #8
	ldr	r0, [sp]
	lsls	r0, r0, #23
	adds	r0, r0, r1
	lsls	r1, r2, #24
	lsrs	r1, r1, #31
	adds	r0, r0, r1
	ldr	r1, .LCPI0_5
	adds	r0, r0, r1
.LBB0_36:
	add	sp, #4
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	8388607
.LCPI0_1:
	.long	2977044471
.LCPI0_2:
	.long	cuts
.LCPI0_3:
	.long	mod31
.LCPI0_4:
	.long	log_digit
.LCPI0_5:
	.long	4286578688
.Lfunc_end0:
	.size	entry, .Lfunc_end0-entry
	.cantunwind
	.fnend

	.type	cuts,%object
	.section	.rodata.cuts,"a",%progbits
	.p2align	2, 0x0
cuts:
	.long	0
	.long	372130558
	.long	744261117
	.long	1116391676
	.long	1488522235
	.long	1860652794
	.long	2232783353
	.long	2604913912
	.long	2977044471
	.long	3349175030
	.long	3721305589
	.long	4093436148
	.long	4294967295
	.long	4294967295
	.long	4294967295
	.long	4294967295
	.size	cuts, 64

	.type	mod31,%object
	.section	.rodata.mod31,"a",%progbits
	.p2align	2, 0x0
mod31:
	.long	0
	.long	1488522235
	.long	2977044471
	.long	170599411
	.long	1659121647
	.long	3147643883
	.long	341198823
	.long	1829721059
	.long	3318243295
	.long	511798235
	.long	2000320471
	.long	3488842707
	.long	682397646
	.size	mod31, 52

	.type	log_digit,%object
	.section	.rodata.log_digit,"a",%progbits
	.p2align	2, 0x0
log_digit:
	.long	870729690
	.long	479197128
	.long	252937144
	.long	130190385
	.long	66081634
	.long	33294988
	.long	16712020
	.long	8372267
	.long	4190214
	.long	2096129
	.long	1048321
	.long	524225
	.long	262129
	.long	131069
	.long	65536
	.long	32768
	.long	16384
	.long	8192
	.long	4096
	.long	2048
	.long	1024
	.long	512
	.long	256
	.long	128
	.long	64
	.long	32
	.long	16
	.long	8
	.long	4
	.long	2
	.long	1
	.size	log_digit, 124

	.section	".note.GNU-stack","",%progbits
