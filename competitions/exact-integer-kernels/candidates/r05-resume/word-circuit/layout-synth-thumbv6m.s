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
	.globl	wc_tanh_max_hit_first
	.p2align	2
	.type	wc_tanh_max_hit_first,%function
	.code	16
	.thumb_func
wc_tanh_max_hit_first:
	.fnstart
	lsls	r1, r0, #1
	ldr	r2, .LCPI0_0
	cmp	r1, r2
	bhi	.LBB0_4
	ldr	r2, .LCPI0_2
	cmp	r1, r2
	bhs	.LBB0_7
	ldr	r2, .LCPI0_4
	cmp	r1, r2
	bls	.LBB0_11
	subs	r0, r0, #1
	bx	lr
.LBB0_4:
	lsrs	r2, r1, #24
	cmp	r2, #116
	bhi	.LBB0_9
	ldr	r2, .LCPI0_1
	cmp	r1, r2
	bhi	.LBB0_10
	subs	r0, r0, #4
	bx	lr
.LBB0_7:
	ldr	r2, .LCPI0_3
	cmp	r1, r2
	bhi	.LBB0_12
	subs	r0, r0, #2
	bx	lr
.LBB0_9:
	movs	r0, #0
	mvns	r0, r0
	bx	lr
.LBB0_10:
	subs	r0, r0, #5
.LBB0_11:
	bx	lr
.LBB0_12:
	subs	r0, r0, #3
	bx	lr
	.p2align	2
.LCPI0_0:
	.long	1958538867
.LCPI0_1:
	.long	1961086795
.LCPI0_2:
	.long	1951364214
.LCPI0_3:
	.long	1955445197
.LCPI0_4:
	.long	1936799557
.Lfunc_end0:
	.size	wc_tanh_max_hit_first, .Lfunc_end0-wc_tanh_max_hit_first
	.cantunwind
	.fnend

	.globl	wc_tanh_wide_proxy_first
	.p2align	2
	.type	wc_tanh_wide_proxy_first,%function
	.code	16
	.thumb_func
wc_tanh_wide_proxy_first:
	.fnstart
	lsls	r1, r0, #1
	ldr	r2, .LCPI1_0
	cmp	r1, r2
	bhi	.LBB1_2
	bx	lr
.LBB1_2:
	lsrs	r2, r1, #24
	cmp	r2, #116
	bhi	.LBB1_5
	ldr	r2, .LCPI1_1
	cmp	r1, r2
	bhi	.LBB1_6
	subs	r0, r0, #1
	bx	lr
.LBB1_5:
	movs	r0, #0
	mvns	r0, r0
	bx	lr
.LBB1_6:
	ldr	r2, .LCPI1_2
	cmp	r1, r2
	bhi	.LBB1_9
	ldr	r2, .LCPI1_4
	cmp	r1, r2
	bhi	.LBB1_11
	subs	r0, r0, #2
	bx	lr
.LBB1_9:
	ldr	r2, .LCPI1_3
	cmp	r1, r2
	bhi	.LBB1_12
	subs	r0, r0, #4
	bx	lr
.LBB1_11:
	subs	r0, r0, #3
	bx	lr
.LBB1_12:
	subs	r0, r0, #5
	bx	lr
	.p2align	2
.LCPI1_0:
	.long	1936799557
.LCPI1_1:
	.long	1951364213
.LCPI1_2:
	.long	1958538867
.LCPI1_3:
	.long	1961086795
.LCPI1_4:
	.long	1955445197
.Lfunc_end1:
	.size	wc_tanh_wide_proxy_first, .Lfunc_end1-wc_tanh_wide_proxy_first
	.cantunwind
	.fnend

	.globl	wc_tanh_ten_instruction_prefix_first
	.p2align	2
	.type	wc_tanh_ten_instruction_prefix_first,%function
	.code	16
	.thumb_func
wc_tanh_ten_instruction_prefix_first:
	.fnstart
	lsls	r1, r0, #1
	ldr	r2, .LCPI2_0
	cmp	r1, r2
	bhs	.LBB2_3
	ldr	r2, .LCPI2_4
	cmp	r1, r2
	bhi	.LBB2_5
	bx	lr
.LBB2_3:
	ldr	r2, .LCPI2_1
	cmp	r1, r2
	bhi	.LBB2_6
	subs	r0, r0, #2
	bx	lr
.LBB2_5:
	subs	r0, r0, #1
	bx	lr
.LBB2_6:
	ldr	r2, .LCPI2_2
	cmp	r1, r2
	bhi	.LBB2_9
	ldr	r2, .LCPI2_3
	cmp	r1, r2
	bhi	.LBB2_11
	subs	r0, r0, #3
	bx	lr
.LBB2_9:
	lsrs	r1, r1, #24
	cmp	r1, #117
	blo	.LBB2_12
	movs	r0, #0
	mvns	r0, r0
	bx	lr
.LBB2_11:
	subs	r0, r0, #4
	bx	lr
.LBB2_12:
	subs	r0, r0, #5
	bx	lr
	.p2align	2
.LCPI2_0:
	.long	1951364214
.LCPI2_1:
	.long	1955445197
.LCPI2_2:
	.long	1961086795
.LCPI2_3:
	.long	1958538867
.LCPI2_4:
	.long	1936799557
.Lfunc_end2:
	.size	wc_tanh_ten_instruction_prefix_first, .Lfunc_end2-wc_tanh_ten_instruction_prefix_first
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
