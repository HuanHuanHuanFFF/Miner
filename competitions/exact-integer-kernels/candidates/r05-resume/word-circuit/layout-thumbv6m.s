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
	.globl	wc_tanh_pair
	.p2align	2
	.type	wc_tanh_pair,%function
	.code	16
	.thumb_func
wc_tanh_pair:
	.fnstart
	lsls	r1, r0, #1
	ldr	r2, .LCPI0_0
	cmp	r1, r2
	bls	.LBB0_2
	subs	r0, r0, #1
.LBB0_2:
	ldr	r2, .LCPI0_1
	cmp	r1, r2
	blo	.LBB0_4
	movs	r0, #0
	mvns	r0, r0
.LBB0_4:
	bx	lr
	.p2align	2
.LCPI0_0:
	.long	1936799557
.LCPI0_1:
	.long	1951364214
.Lfunc_end0:
	.size	wc_tanh_pair, .Lfunc_end0-wc_tanh_pair
	.cantunwind
	.fnend

	.globl	wc_tanh_tree
	.p2align	2
	.type	wc_tanh_tree,%function
	.code	16
	.thumb_func
wc_tanh_tree:
	.fnstart
	lsls	r1, r0, #1
	ldr	r2, .LCPI1_0
	cmp	r1, r2
	bhs	.LBB1_4
	ldr	r2, .LCPI1_4
	cmp	r1, r2
	bls	.LBB1_3
	subs	r0, r0, #1
.LBB1_3:
	bx	lr
.LBB1_4:
	ldr	r2, .LCPI1_1
	cmp	r1, r2
	bhi	.LBB1_8
	ldr	r2, .LCPI1_3
	cmp	r1, r2
	bls	.LBB1_7
	subs	r0, r0, #1
.LBB1_7:
	subs	r0, r0, #2
	bx	lr
.LBB1_8:
	lsrs	r2, r1, #24
	cmp	r2, #116
	bhi	.LBB1_12
	ldr	r2, .LCPI1_2
	cmp	r1, r2
	bls	.LBB1_11
	subs	r0, r0, #1
.LBB1_11:
	subs	r0, r0, #4
	bx	lr
.LBB1_12:
	movs	r0, #0
	mvns	r0, r0
	bx	lr
	.p2align	2
.LCPI1_0:
	.long	1951364214
.LCPI1_1:
	.long	1958538867
.LCPI1_2:
	.long	1961086795
.LCPI1_3:
	.long	1955445197
.LCPI1_4:
	.long	1936799557
.Lfunc_end1:
	.size	wc_tanh_tree, .Lfunc_end1-wc_tanh_tree
	.cantunwind
	.fnend

	.globl	wc_tanh_reassoc
	.p2align	2
	.type	wc_tanh_reassoc,%function
	.code	16
	.thumb_func
wc_tanh_reassoc:
	.fnstart
	lsls	r1, r0, #1
	ldr	r2, .LCPI2_0
	cmp	r1, r2
	bhs	.LBB2_4
	ldr	r2, .LCPI2_4
	cmp	r1, r2
	bhs	.LBB2_3
	adds	r0, r0, #1
.LBB2_3:
	subs	r0, r0, #1
	bx	lr
.LBB2_4:
	ldr	r2, .LCPI2_1
	cmp	r1, r2
	bhi	.LBB2_8
	ldr	r2, .LCPI2_3
	cmp	r1, r2
	bhs	.LBB2_7
	adds	r0, r0, #1
.LBB2_7:
	subs	r0, r0, #3
	bx	lr
.LBB2_8:
	lsrs	r2, r1, #24
	cmp	r2, #116
	bhi	.LBB2_12
	ldr	r2, .LCPI2_2
	cmp	r1, r2
	bhs	.LBB2_11
	adds	r0, r0, #1
.LBB2_11:
	subs	r0, r0, #5
	bx	lr
.LBB2_12:
	movs	r0, #0
	mvns	r0, r0
	bx	lr
	.p2align	2
.LCPI2_0:
	.long	1951364214
.LCPI2_1:
	.long	1958538867
.LCPI2_2:
	.long	1961086796
.LCPI2_3:
	.long	1955445198
.LCPI2_4:
	.long	1936799558
.Lfunc_end2:
	.size	wc_tanh_reassoc, .Lfunc_end2-wc_tanh_reassoc
	.cantunwind
	.fnend

	.globl	wc_sigmoid_mirror
	.p2align	2
	.type	wc_sigmoid_mirror,%function
	.code	16
	.thumb_func
wc_sigmoid_mirror:
	.fnstart
	lsrs	r1, r0, #23
	uxtb	r1, r1
	cmp	r1, #102
	bhi	.LBB3_2
	movs	r0, #63
	lsls	r0, r0, #24
	bx	lr
.LBB3_2:
	cmp	r1, #115
	bhi	.LBB3_4
	ldr	r2, .LCPI3_0
	asrs	r3, r0, #31
	ands	r0, r2
	adds	r0, r0, r2
	eors	r0, r3
	subs	r1, r3, r1
	adds	r1, #127
	asrs	r0, r1
	ldr	r1, .LCPI3_1
	adds	r0, r0, r1
	lsrs	r0, r0, #1
	bx	lr
.LBB3_4:
	movs	r0, #0
	mvns	r0, r0
	bx	lr
	.p2align	2
.LCPI3_0:
	.long	8388607
.LCPI3_1:
	.long	2113929217
.Lfunc_end3:
	.size	wc_sigmoid_mirror, .Lfunc_end3-wc_sigmoid_mirror
	.cantunwind
	.fnend

	.globl	wc_sigmoid_unsigned
	.p2align	2
	.type	wc_sigmoid_unsigned,%function
	.code	16
	.thumb_func
wc_sigmoid_unsigned:
	.fnstart
	lsrs	r1, r0, #23
	uxtb	r1, r1
	cmp	r1, #102
	bhi	.LBB4_2
	movs	r0, #63
	lsls	r0, r0, #24
	bx	lr
.LBB4_2:
	cmp	r1, #115
	bhi	.LBB4_4
	ldr	r2, .LCPI4_0
	asrs	r3, r0, #31
	ands	r0, r2
	adds	r0, r0, r2
	eors	r0, r3
	movs	r2, #1
	lsls	r2, r2, #24
	adds	r0, r0, r2
	subs	r1, r3, r1
	adds	r1, #127
	lsrs	r0, r1
	lsrs	r2, r1
	subs	r0, r0, r2
	ldr	r1, .LCPI4_1
	adds	r0, r0, r1
	lsrs	r0, r0, #1
	bx	lr
.LBB4_4:
	movs	r0, #0
	mvns	r0, r0
	bx	lr
	.p2align	2
.LCPI4_0:
	.long	8388607
.LCPI4_1:
	.long	2113929217
.Lfunc_end4:
	.size	wc_sigmoid_unsigned, .Lfunc_end4-wc_sigmoid_unsigned
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
