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
	.globl	probe
	.p2align	2
	.type	probe,%function
	.code	16
	.thumb_func
probe:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #152
	str	r0, [sp, #148]
	cmp	r1, #0
	beq	.LBB0_2
	movs	r3, #103
	lsls	r4, r3, #23
	cmp	r1, #2
	beq	.LBB0_3
	b	.LBB0_4
.LBB0_2:
	movs	r3, #51
	lsls	r4, r3, #24
	cmp	r1, #2
	bne	.LBB0_4
.LBB0_3:
	movs	r3, #115
	lsls	r4, r3, #23
.LBB0_4:
	ldr	r6, .LCPI0_5
	ldr	r3, [sp, #148]
	ands	r3, r6
	cmp	r3, r4
	bhs	.LBB0_7
	cmp	r1, #0
	beq	.LBB0_16
	movs	r2, #63
	lsls	r2, r2, #24
	cmp	r1, #2
	bne	.LBB0_17
	b	.LBB0_18
.LBB0_7:
	cmp	r1, #2
	beq	.LBB0_20
	movs	r4, #67
	lsls	r4, r4, #24
	cmp	r3, r4
	blo	.LBB0_21
.LBB0_9:
	movs	r4, #255
	lsls	r4, r4, #23
	movs	r5, #127
	lsls	r0, r5, #23
	cmp	r1, #0
	mov	r7, r4
	beq	.LBB0_11
	mov	r7, r0
.LBB0_11:
	str	r0, [sp, #144]
	adds	r5, r6, #1
	movs	r2, #0
	ldr	r0, [sp, #148]
	ands	r5, r0
	beq	.LBB0_13
	mov	r7, r2
.LBB0_13:
	cmp	r1, #2
	bne	.LBB0_14
	b	.LBB0_25
.LBB0_14:
	mov	r5, r7
	cmp	r3, r4
	bhi	.LBB0_15
	b	.LBB0_26
.LBB0_15:
	movs	r1, #1
	lsls	r1, r1, #22
	ldr	r0, [sp, #148]
	orrs	r0, r1
	str	r0, [sp, #148]
	b	.LBB0_28
.LBB0_16:
	movs	r2, #127
	lsls	r2, r2, #23
	cmp	r1, #2
	beq	.LBB0_18
.LBB0_17:
	str	r2, [sp, #148]
.LBB0_18:
	movs	r2, #0
	b	.LBB0_28
	.p2align	2
.LCPI0_5:
	.long	2147483647
	.p2align	1
.LBB0_20:
	movs	r4, #133
	lsls	r4, r4, #23
	cmp	r3, r4
	bhs	.LBB0_9
.LBB0_21:
	movs	r4, #101
	mvns	r4, r4
	cmp	r1, #2
	str	r2, [sp, #140]
	bne	.LBB0_23
	adds	r4, r4, #1
.LBB0_23:
	lsrs	r1, r3, #23
	adds	r0, r4, r1
	str	r0, [sp, #136]
	movs	r1, #31
	subs	r1, r1, r0
	ldr	r3, .LCPI0_1
	ldr	r0, [sp, #148]
	ands	r0, r3
	adds	r0, r0, r3
	adds	r7, r0, #1
	lsrs	r6, r7, #1
	lsrs	r6, r1
	lsrs	r0, r6, #16
	str	r0, [sp]
	lsls	r0, r0, #2
	ldr	r2, .LCPI0_2
	str	r0, [sp, #48]
	ldr	r1, [r2, r0]
	lsrs	r3, r1, #16
	lsls	r0, r6, #16
	lsrs	r0, r0, #26
	adds	r0, #128
	lsls	r0, r0, #2
	str	r0, [sp, #44]
	ldr	r2, [r2, r0]
	uxth	r5, r2
	mov	r0, r3
	muls	r0, r5, r0
	str	r1, [sp, #52]
	uxth	r4, r1
	mov	r1, r4
	str	r5, [sp, #60]
	muls	r1, r5, r1
	lsrs	r1, r1, #16
	adds	r0, r1, r0
	lsrs	r1, r0, #16
	str	r2, [sp, #36]
	lsrs	r5, r2, #16
	str	r3, [sp, #96]
	muls	r3, r5, r3
	adds	r1, r1, r3
	uxth	r0, r0
	str	r4, [sp, #104]
	mov	r3, r4
	str	r5, [sp, #144]
	muls	r3, r5, r3
	adds	r0, r0, r3
	lsrs	r0, r0, #16
	adds	r3, r1, r0
	lsrs	r2, r3, #16
	lsrs	r0, r6, #4
	movs	r1, #192
	orrs	r1, r0
	uxtb	r0, r1
	lsls	r0, r0, #2
	str	r0, [sp, #4]
	ldr	r1, .LCPI0_2
	ldr	r1, [r1, r0]
	uxth	r5, r1
	mov	r0, r5
	muls	r0, r2, r0
	str	r3, [sp, #12]
	uxth	r3, r3
	str	r5, [sp, #76]
	muls	r5, r3, r5
	lsrs	r5, r5, #16
	adds	r0, r5, r0
	lsrs	r5, r0, #16
	str	r1, [sp, #8]
	lsrs	r1, r1, #16
	mov	r4, r1
	str	r2, [sp, #20]
	muls	r4, r2, r4
	adds	r4, r5, r4
	uxth	r0, r0
	str	r1, [sp, #68]
	mov	r5, r1
	str	r3, [sp, #16]
	muls	r5, r3, r5
	adds	r0, r0, r5
	lsrs	r0, r0, #16
	adds	r3, r4, r0
	lsrs	r1, r3, #16
	ldr	r0, [sp, #136]
	lsls	r7, r0
	lsrs	r0, r7, #18
	lsls	r2, r6, #14
	adds	r0, r2, r0
	str	r0, [sp, #148]
	lsls	r2, r0, #14
	lsrs	r4, r2, #26
	movs	r2, #1
	lsls	r2, r2, #8
	adds	r4, r4, r2
	lsls	r0, r4, #2
	str	r0, [sp, #56]
	ldr	r4, .LCPI0_2
	ldr	r6, [r4, r0]
	uxth	r5, r6
	mov	r4, r5
	muls	r4, r1, r4
	str	r3, [sp, #92]
	uxth	r0, r3
	str	r5, [sp, #40]
	muls	r5, r0, r5
	lsrs	r5, r5, #16
	adds	r4, r5, r4
	lsrs	r5, r4, #16
	str	r6, [sp, #64]
	lsrs	r3, r6, #16
	mov	r6, r3
	str	r1, [sp, #112]
	muls	r6, r1, r6
	adds	r5, r5, r6
	uxth	r4, r4
	str	r3, [sp, #88]
	mov	r6, r3
	str	r0, [sp, #80]
	muls	r6, r0, r6
	adds	r4, r4, r6
	lsrs	r4, r4, #16
	adds	r1, r5, r4
	lsrs	r3, r1, #16
	str	r7, [sp, #136]
	lsls	r4, r7, #2
	lsrs	r4, r4, #26
	adds	r4, r4, r2
	adds	r4, #64
	lsls	r4, r4, #2
	str	r4, [sp, #84]
	ldr	r0, .LCPI0_2
	ldr	r6, [r0, r4]
	uxth	r5, r6
	mov	r4, r5
	muls	r4, r3, r4
	str	r1, [sp, #116]
	uxth	r1, r1
	str	r5, [sp, #72]
	muls	r5, r1, r5
	lsrs	r5, r5, #16
	adds	r4, r5, r4
	lsrs	r5, r4, #16
	str	r6, [sp, #100]
	lsrs	r7, r6, #16
	mov	r6, r7
	str	r3, [sp, #128]
	muls	r6, r3, r6
	adds	r5, r5, r6
	uxth	r4, r4
	str	r7, [sp, #124]
	mov	r6, r7
	str	r1, [sp, #120]
	muls	r6, r1, r6
	adds	r4, r4, r6
	lsrs	r4, r4, #16
	adds	r5, r5, r4
	lsrs	r1, r5, #16
	movs	r4, #63
	ldr	r0, [sp, #148]
	ands	r4, r0
	adds	r0, r4, r2
	adds	r0, #128
	lsls	r0, r0, #2
	str	r0, [sp, #28]
	ldr	r2, .LCPI0_2
	ldr	r3, [r2, r0]
	uxth	r2, r3
	mov	r0, r2
	muls	r0, r1, r0
	str	r5, [sp, #132]
	uxth	r6, r5
	str	r2, [sp, #108]
	muls	r2, r6, r2
	lsrs	r2, r2, #16
	adds	r0, r2, r0
	lsrs	r2, r0, #16
	lsrs	r5, r3, #16
	mov	r4, r5
	str	r1, [sp, #24]
	muls	r4, r1, r4
	adds	r2, r2, r4
	uxth	r0, r0
	mov	r4, r5
	str	r6, [sp, #32]
	muls	r4, r6, r4
	adds	r0, r0, r4
	lsrs	r0, r0, #16
	adds	r0, r2, r0
	str	r0, [sp, #148]
	ldr	r2, [sp, #140]
	cmp	r2, #0
	bne	.LBB0_24
	b	.LBB0_27
.LBB0_24:
	ldr	r0, .LCPI0_3
	ldr	r1, [sp, #4]
	ldr	r4, [r0, r1]
	lsrs	r2, r4, #16
	str	r5, [sp, #140]
	ldr	r5, [sp, #20]
	mov	r1, r5
	muls	r1, r2, r1
	ldr	r7, [sp, #12]
	ldr	r6, [sp, #8]
	muls	r6, r7, r6
	str	r3, [sp, #12]
	lsrs	r3, r6, #4
	adds	r3, r1, r3
	uxth	r4, r4
	muls	r5, r4, r5
	ldr	r1, [sp, #16]
	muls	r4, r1, r4
	lsrs	r4, r4, #16
	adds	r4, r4, r5
	lsrs	r5, r4, #16
	adds	r3, r3, r5
	uxth	r4, r4
	muls	r1, r2, r1
	adds	r1, r4, r1
	lsrs	r1, r1, #16
	adds	r1, r3, r1
	str	r1, [sp, #20]
	ldr	r1, [sp, #48]
	ldr	r4, [r0, r1]
	lsrs	r3, r4, #16
	ldr	r2, [sp, #144]
	muls	r2, r3, r2
	ldr	r1, [sp, #52]
	ldr	r5, [sp, #36]
	muls	r1, r5, r1
	lsrs	r5, r1, #4
	adds	r5, r2, r5
	ldr	r1, [sp, #44]
	ldr	r6, [r0, r1]
	lsrs	r2, r6, #16
	ldr	r1, [sp, #96]
	mov	r7, r1
	muls	r7, r2, r7
	adds	r5, r5, r7
	ldr	r0, [sp, #60]
	muls	r3, r0, r3
	uxth	r7, r4
	muls	r0, r7, r0
	lsrs	r4, r0, #16
	adds	r3, r4, r3
	lsrs	r4, r3, #16
	adds	r4, r5, r4
	uxth	r5, r6
	muls	r1, r5, r1
	ldr	r0, [sp, #104]
	muls	r5, r0, r5
	lsrs	r5, r5, #16
	adds	r5, r5, r1
	lsrs	r6, r5, #16
	adds	r4, r4, r6
	uxth	r3, r3
	ldr	r1, [sp, #144]
	muls	r1, r7, r1
	adds	r3, r3, r1
	lsrs	r3, r3, #16
	adds	r3, r4, r3
	uxth	r4, r5
	muls	r0, r2, r0
	adds	r2, r4, r0
	lsrs	r2, r2, #16
	adds	r2, r3, r2
	lsrs	r3, r2, #16
	ldr	r5, [sp, #68]
	mov	r4, r5
	muls	r4, r3, r4
	ldr	r0, [sp, #20]
	adds	r1, r0, r4
	ldr	r0, [sp, #76]
	muls	r3, r0, r3
	uxth	r2, r2
	muls	r0, r2, r0
	lsrs	r4, r0, #16
	adds	r3, r4, r3
	lsrs	r4, r3, #16
	adds	r1, r1, r4
	uxth	r3, r3
	muls	r5, r2, r5
	adds	r2, r3, r5
	lsrs	r2, r2, #16
	adds	r1, r1, r2
	lsrs	r2, r1, #16
	ldr	r0, [sp, #40]
	mov	r3, r0
	muls	r3, r2, r3
	uxth	r1, r1
	str	r1, [sp, #144]
	muls	r0, r1, r0
	lsrs	r4, r0, #16
	adds	r0, r4, r3
	str	r0, [sp, #104]
	lsrs	r0, r0, #16
	str	r0, [sp, #96]
	ldr	r3, [sp, #88]
	muls	r2, r3, r2
	ldr	r0, [sp, #56]
	ldr	r1, .LCPI0_3
	ldr	r6, [r1, r0]
	lsrs	r5, r6, #16
	ldr	r1, [sp, #112]
	mov	r7, r1
	muls	r7, r5, r7
	ldr	r4, [sp, #92]
	ldr	r0, [sp, #64]
	muls	r0, r4, r0
	lsrs	r4, r0, #4
	adds	r4, r7, r4
	uxth	r6, r6
	muls	r1, r6, r1
	ldr	r0, [sp, #80]
	muls	r6, r0, r6
	lsrs	r6, r6, #16
	adds	r6, r6, r1
	lsrs	r7, r6, #16
	adds	r4, r4, r7
	uxth	r6, r6
	muls	r0, r5, r0
	adds	r5, r6, r0
	lsrs	r5, r5, #16
	adds	r4, r4, r5
	adds	r2, r4, r2
	ldr	r0, [sp, #96]
	adds	r2, r2, r0
	ldr	r0, [sp, #104]
	uxth	r0, r0
	ldr	r1, [sp, #144]
	muls	r3, r1, r3
	adds	r1, r0, r3
	lsrs	r1, r1, #16
	adds	r1, r2, r1
	lsrs	r2, r1, #16
	ldr	r0, [sp, #72]
	mov	r3, r0
	muls	r3, r2, r3
	uxth	r1, r1
	str	r1, [sp, #144]
	muls	r0, r1, r0
	lsrs	r4, r0, #16
	adds	r0, r4, r3
	str	r0, [sp, #112]
	lsrs	r0, r0, #16
	str	r0, [sp, #104]
	ldr	r3, [sp, #124]
	muls	r2, r3, r2
	ldr	r0, [sp, #84]
	ldr	r1, .LCPI0_3
	ldr	r6, [r1, r0]
	lsrs	r5, r6, #16
	ldr	r1, [sp, #128]
	mov	r7, r1
	muls	r7, r5, r7
	ldr	r0, [sp, #116]
	ldr	r4, [sp, #100]
	muls	r4, r0, r4
	lsrs	r4, r4, #4
	adds	r4, r7, r4
	uxth	r6, r6
	muls	r1, r6, r1
	ldr	r0, [sp, #120]
	muls	r6, r0, r6
	lsrs	r6, r6, #16
	adds	r6, r6, r1
	lsrs	r7, r6, #16
	adds	r4, r4, r7
	uxth	r6, r6
	muls	r0, r5, r0
	adds	r5, r6, r0
	lsrs	r5, r5, #16
	adds	r4, r4, r5
	adds	r2, r4, r2
	ldr	r0, [sp, #104]
	adds	r2, r2, r0
	ldr	r0, [sp, #112]
	uxth	r0, r0
	ldr	r1, [sp, #144]
	muls	r3, r1, r3
	adds	r1, r0, r3
	lsrs	r1, r1, #16
	adds	r1, r2, r1
	lsrs	r2, r1, #16
	ldr	r0, [sp, #108]
	mov	r3, r0
	muls	r3, r2, r3
	uxth	r1, r1
	str	r1, [sp, #144]
	muls	r0, r1, r0
	lsrs	r4, r0, #16
	adds	r3, r4, r3
	lsrs	r0, r3, #16
	str	r0, [sp, #128]
	ldr	r0, [sp, #140]
	muls	r2, r0, r2
	ldr	r1, [sp, #28]
	ldr	r0, .LCPI0_3
	ldr	r6, [r0, r1]
	lsrs	r5, r6, #16
	ldr	r0, [sp, #24]
	mov	r7, r0
	muls	r7, r5, r7
	ldr	r4, [sp, #132]
	ldr	r1, [sp, #12]
	muls	r1, r4, r1
	lsrs	r4, r1, #4
	adds	r4, r7, r4
	uxth	r6, r6
	muls	r0, r6, r0
	ldr	r1, [sp, #32]
	muls	r6, r1, r6
	lsrs	r6, r6, #16
	adds	r6, r6, r0
	lsrs	r7, r6, #16
	adds	r4, r4, r7
	uxth	r6, r6
	muls	r1, r5, r1
	adds	r5, r6, r1
	lsrs	r5, r5, #16
	adds	r4, r4, r5
	adds	r2, r4, r2
	ldr	r0, [sp, #128]
	adds	r2, r2, r0
	uxth	r3, r3
	ldr	r0, [sp, #140]
	ldr	r1, [sp, #144]
	muls	r0, r1, r0
	adds	r1, r3, r0
	lsrs	r1, r1, #16
	adds	r1, r2, r1
	ldr	r0, [sp, #148]
	lsrs	r2, r0, #16
	ldr	r6, [sp, #136]
	lsls	r3, r6, #28
	lsrs	r3, r3, #16
	mov	r4, r3
	muls	r4, r2, r4
	uxth	r5, r0
	muls	r3, r5, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r4
	lsrs	r4, r3, #16
	lsls	r6, r6, #14
	lsrs	r6, r6, #18
	muls	r2, r6, r2
	adds	r2, r4, r2
	uxth	r3, r3
	muls	r6, r5, r6
	adds	r3, r3, r6
	lsrs	r3, r3, #16
	adds	r3, r2, r3
	lsrs	r2, r0, #4
	lsls	r0, r0, #28
	movs	r4, #0
	subs	r0, r0, r3
	sbcs	r2, r4
	adds	r0, r0, r1
	str	r0, [sp, #148]
	adcs	r2, r4
	b	.LBB0_28
.LBB0_25:
	ldr	r0, [sp, #144]
	orrs	r5, r0
	cmp	r3, r4
	bls	.LBB0_26
	b	.LBB0_15
.LBB0_26:
	str	r5, [sp, #148]
	b	.LBB0_28
.LBB0_27:
	ldr	r1, .LCPI0_4
	ldr	r0, [sp]
	ldrb	r2, [r1, r0]
.LBB0_28:
	ldr	r0, [sp, #148]
	mov	r1, r2
	add	sp, #152
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_1:
	.long	8388607
.LCPI0_2:
	.long	top
.LCPI0_3:
	.long	bottom
.LCPI0_4:
	.long	exps
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe
	.cantunwind
	.fnend

	.type	top,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
top:
	.long	4294967295
	.long	3160060337
	.long	2325042461
	.long	3421341286
	.long	2517282241
	.long	3704225536
	.long	2725416840
	.long	4010499297
	.long	2950760480
	.long	2171048233
	.long	3194736043
	.long	2350555420
	.long	3458884058
	.long	2544904668
	.long	3744872429
	.long	2755323153
	.long	4054506967
	.long	2983139514
	.long	2194871395
	.long	3229792249
	.long	2376348335
	.long	3496838790
	.long	2572830200
	.long	3785965345
	.long	2785557631
	.long	4098997538
	.long	3015873848
	.long	2218955971
	.long	3265233131
	.long	2402424279
	.long	3535210005
	.long	2601062162
	.long	3827509179
	.long	2816123875
	.long	4143976310
	.long	3048967378
	.long	2243304830
	.long	3301062910
	.long	2428786357
	.long	3574002271
	.long	2629603916
	.long	3869508877
	.long	2847025527
	.long	4189448639
	.long	3082424048
	.long	2267920872
	.long	3337285853
	.long	2455437709
	.long	3613220209
	.long	2658458863
	.long	3911969443
	.long	2878266265
	.long	4235419941
	.long	3116247842
	.long	2292807029
	.long	3373906275
	.long	2482381510
	.long	3652868490
	.long	2687630438
	.long	3954895934
	.long	2909849812
	.long	4281895692
	.long	3150442788
	.long	2317966265
	.long	3410928537
	.long	2509620968
	.long	3692951837
	.long	2717122116
	.long	3998293463
	.long	2941779929
	.long	2164440713
	.long	3185012959
	.long	2343401575
	.long	3448357048
	.long	2537159327
	.long	3733475022
	.long	2746937410
	.long	4042167197
	.long	2974060419
	.long	2188191370
	.long	3219962473
	.long	2369115990
	.long	3486196267
	.long	2564999869
	.long	3774442873
	.long	2777079870
	.long	4086522363
	.long	3006695126
	.long	2212202645
	.long	3255295492
	.long	2395112573
	.long	3524450699
	.long	2593145907
	.long	3815860269
	.long	2807553087
	.long	4131364243
	.long	3039687938
	.long	2236477400
	.long	3291016224
	.long	2421394419
	.long	3563124903
	.long	2621600796
	.long	3857732143
	.long	2838360690
	.long	4176698178
	.long	3073042783
	.long	2261018523
	.long	3327128924
	.long	2447964658
	.long	3602223482
	.long	2650367923
	.long	3900063482
	.long	2869506348
	.long	4222529568
	.long	3106763635
	.long	2285828940
	.long	3363637892
	.long	2474826456
	.long	3641751095
	.long	2679450715
	.long	3942859327
	.long	2900993772
	.long	4268863871
	.long	3140854510
	.long	2310911604
	.long	3400547478
	.long	2501983012
	.long	3681712449
	.long	4294967295
	.long	4228379999
	.long	4162825044
	.long	4098286423
	.long	4034748382
	.long	3972195406
	.long	3910612224
	.long	3849983801
	.long	3790295335
	.long	3731532252
	.long	3673680207
	.long	3616725075
	.long	3560652950
	.long	3505450142
	.long	3451103175
	.long	3397598780
	.long	3344923893
	.long	3293065655
	.long	3242011404
	.long	3191748676
	.long	3142265199
	.long	3093548893
	.long	3045587862
	.long	2998370399
	.long	2951884975
	.long	2906120240
	.long	2861065022
	.long	2816708320
	.long	2773039305
	.long	2730047316
	.long	2687721855
	.long	2646052590
	.long	2605029347
	.long	2564642110
	.long	2524881020
	.long	2485736368
	.long	2447198598
	.long	2409258300
	.long	2371906212
	.long	2335133215
	.long	2298930330
	.long	2263288719
	.long	2228199679
	.long	2193654645
	.long	2159645182
	.long	2126162987
	.long	2093199885
	.long	2060747829
	.long	2028798895
	.long	1997345284
	.long	1966379315
	.long	1935893430
	.long	1905880184
	.long	1876332250
	.long	1847242415
	.long	1818603576
	.long	1790408741
	.long	1762651026
	.long	1735323655
	.long	1708419955
	.long	1681933359
	.long	1655857399
	.long	1630185710
	.long	1604912023
	.long	4294967295
	.long	4293918847
	.long	4292870655
	.long	4291822719
	.long	4290775039
	.long	4289727614
	.long	4288680445
	.long	4287633532
	.long	4286586874
	.long	4285540472
	.long	4284494325
	.long	4283448434
	.long	4282402798
	.long	4281357417
	.long	4280312291
	.long	4279267420
	.long	4278222805
	.long	4277178444
	.long	4276134339
	.long	4275090488
	.long	4274046892
	.long	4273003551
	.long	4271960465
	.long	4270917633
	.long	4269875056
	.long	4268832733
	.long	4267790665
	.long	4266748851
	.long	4265707291
	.long	4264665986
	.long	4263624935
	.long	4262584138
	.long	4261543595
	.long	4260503306
	.long	4259463271
	.long	4258423490
	.long	4257383963
	.long	4256344689
	.long	4255305669
	.long	4254266903
	.long	4253228390
	.long	4252190131
	.long	4251152126
	.long	4250114373
	.long	4249076875
	.long	4248039629
	.long	4247002636
	.long	4245965897
	.long	4244929411
	.long	4243893178
	.long	4242857197
	.long	4241821470
	.long	4240785995
	.long	4239750774
	.long	4238715805
	.long	4237681088
	.long	4236646624
	.long	4235612413
	.long	4234578454
	.long	4233544748
	.long	4232511294
	.long	4231478092
	.long	4230445142
	.long	4229412445
	.long	4294967295
	.long	4294950912
	.long	4294934528
	.long	4294918144
	.long	4294901760
	.long	4294885376
	.long	4294868993
	.long	4294852609
	.long	4294836225
	.long	4294819842
	.long	4294803459
	.long	4294787075
	.long	4294770692
	.long	4294754309
	.long	4294737926
	.long	4294721543
	.long	4294705159
	.long	4294688777
	.long	4294672394
	.long	4294656011
	.long	4294639628
	.long	4294623245
	.long	4294606863
	.long	4294590480
	.long	4294574097
	.long	4294557715
	.long	4294541333
	.long	4294524950
	.long	4294508568
	.long	4294492186
	.long	4294475804
	.long	4294459422
	.long	4294443039
	.long	4294426658
	.long	4294410276
	.long	4294393894
	.long	4294377512
	.long	4294361130
	.long	4294344749
	.long	4294328367
	.long	4294311985
	.long	4294295604
	.long	4294279223
	.long	4294262841
	.long	4294246460
	.long	4294230079
	.long	4294213698
	.long	4294197317
	.long	4294180935
	.long	4294164555
	.long	4294148174
	.long	4294131793
	.long	4294115412
	.long	4294099031
	.long	4294082651
	.long	4294066270
	.long	4294049889
	.long	4294033509
	.long	4294017129
	.long	4294000748
	.long	4293984368
	.long	4293967988
	.long	4293951608
	.long	4293935228
	.long	4294967295
	.long	4294967040
	.long	4294966784
	.long	4294966528
	.long	4294966272
	.long	4294966016
	.long	4294965760
	.long	4294965504
	.long	4294965248
	.long	4294964992
	.long	4294964736
	.long	4294964480
	.long	4294964224
	.long	4294963968
	.long	4294963712
	.long	4294963456
	.long	4294963200
	.long	4294962944
	.long	4294962688
	.long	4294962432
	.long	4294962176
	.long	4294961920
	.long	4294961664
	.long	4294961408
	.long	4294961152
	.long	4294960896
	.long	4294960640
	.long	4294960384
	.long	4294960128
	.long	4294959872
	.long	4294959616
	.long	4294959360
	.long	4294959104
	.long	4294958848
	.long	4294958592
	.long	4294958336
	.long	4294958080
	.long	4294957824
	.long	4294957568
	.long	4294957312
	.long	4294957056
	.long	4294956800
	.long	4294956544
	.long	4294956288
	.long	4294956032
	.long	4294955776
	.long	4294955520
	.long	4294955264
	.long	4294955008
	.long	4294954752
	.long	4294954496
	.long	4294954240
	.long	4294953984
	.long	4294953728
	.long	4294953472
	.long	4294953216
	.long	4294952960
	.long	4294952704
	.long	4294952448
	.long	4294952192
	.long	4294951936
	.long	4294951680
	.long	4294951424
	.long	4294951168
	.long	4294967295
	.long	4294967292
	.long	4294967288
	.long	4294967284
	.long	4294967280
	.long	4294967276
	.long	4294967272
	.long	4294967268
	.long	4294967264
	.long	4294967260
	.long	4294967256
	.long	4294967252
	.long	4294967248
	.long	4294967244
	.long	4294967240
	.long	4294967236
	.long	4294967232
	.long	4294967228
	.long	4294967224
	.long	4294967220
	.long	4294967216
	.long	4294967212
	.long	4294967208
	.long	4294967204
	.long	4294967200
	.long	4294967196
	.long	4294967192
	.long	4294967188
	.long	4294967184
	.long	4294967180
	.long	4294967176
	.long	4294967172
	.long	4294967168
	.long	4294967164
	.long	4294967160
	.long	4294967156
	.long	4294967152
	.long	4294967148
	.long	4294967144
	.long	4294967140
	.long	4294967136
	.long	4294967132
	.long	4294967128
	.long	4294967124
	.long	4294967120
	.long	4294967116
	.long	4294967112
	.long	4294967108
	.long	4294967104
	.long	4294967100
	.long	4294967096
	.long	4294967092
	.long	4294967088
	.long	4294967084
	.long	4294967080
	.long	4294967076
	.long	4294967072
	.long	4294967068
	.long	4294967064
	.long	4294967060
	.long	4294967056
	.long	4294967052
	.long	4294967048
	.long	4294967044
	.size	top, 1792

	.type	bottom,%object
	.p2align	2, 0x0
bottom:
	.long	268435455
	.long	108501987
	.long	264299983
	.long	123230052
	.long	10385979
	.long	111786766
	.long	166357740
	.long	39110485
	.long	135517789
	.long	53095624
	.long	37637454
	.long	129217025
	.long	31343992
	.long	202296346
	.long	134940936
	.long	66460677
	.long	121824621
	.long	221531742
	.long	80728164
	.long	103528659
	.long	163132275
	.long	249165328
	.long	146723113
	.long	167598219
	.long	76629253
	.long	266442472
	.long	4137155
	.long	188697873
	.long	111795454
	.long	96620584
	.long	104839786
	.long	111008964
	.long	11678735
	.long	196006851
	.long	185946090
	.long	217608213
	.long	250622400
	.long	87042687
	.long	119112070
	.long	162372596
	.long	227349012
	.long	195301358
	.long	24882676
	.long	169320203
	.long	195327477
	.long	268082813
	.long	139378486
	.long	172879160
	.long	220256863
	.long	63423109
	.long	251928427
	.long	223260852
	.long	179083034
	.long	143284905
	.long	194905073
	.long	63977951
	.long	53419556
	.long	264495255
	.long	73255986
	.long	222471780
	.long	212610330
	.long	24438328
	.long	193734166
	.long	30894353
	.long	15885781
	.long	47811638
	.long	81065319
	.long	96479968
	.long	11670066
	.long	173873284
	.long	36599163
	.long	265553295
	.long	185033363
	.long	112590615
	.long	232006178
	.long	212200750
	.long	6287017
	.long	88417516
	.long	93988848
	.long	43289696
	.long	194454083
	.long	229107800
	.long	38129525
	.long	37679335
	.long	229974772
	.long	90164217
	.long	40402690
	.long	155913831
	.long	235929356
	.long	133055734
	.long	68302138
	.long	259352185
	.long	236142924
	.long	232783827
	.long	89684266
	.long	83350584
	.long	56235774
	.long	23666647
	.long	147096634
	.long	39116395
	.long	22523479
	.long	91567148
	.long	196040848
	.long	120589963
	.long	156178842
	.long	203183000
	.long	260075088
	.long	81541906
	.long	203050981
	.long	183345396
	.long	152511191
	.long	129886695
	.long	251960886
	.long	91749132
	.long	231643728
	.long	114362491
	.long	233473690
	.long	178248702
	.long	132997311
	.long	212791657
	.long	238632177
	.long	86653366
	.long	57927655
	.long	203918307
	.long	117610010
	.long	147425784
	.long	45976741
	.long	94501358
	.long	268435455
	.long	259510857
	.long	73067464
	.long	258465752
	.long	58806759
	.long	136368524
	.long	213778777
	.long	220610249
	.long	113316035
	.long	247312640
	.long	153490195
	.long	13883987
	.long	4439520
	.long	188999687
	.long	158985173
	.long	29161790
	.long	104924532
	.long	26192413
	.long	72059636
	.long	62594558
	.long	152551177
	.long	27132756
	.long	257707633
	.long	180139314
	.long	80168789
	.long	169468916
	.long	110282826
	.long	162206565
	.long	192840811
	.long	41796591
	.long	164139895
	.long	137185480
	.long	130745599
	.long	240394623
	.long	99505909
	.long	112077904
	.long	11224447
	.long	111883045
	.long	157314541
	.long	54210934
	.long	80344021
	.long	27738045
	.long	234012699
	.long	206787778
	.long	209719350
	.long	172885810
	.long	222356158
	.long	144453069
	.long	200499092
	.long	70691706
	.long	221947769
	.long	62447979
	.long	130515777
	.long	264646050
	.long	197015485
	.long	154438215
	.long	124474064
	.long	202494840
	.long	140548620
	.long	245395522
	.long	135945603
	.long	191830345
	.long	55858042
	.long	95829659
	.long	268435455
	.long	265639423
	.long	246068565
	.long	192951805
	.long	89522167
	.long	187452219
	.long	201547711
	.long	115053939
	.long	179655748
	.long	110171156
	.long	158293183
	.long	38848023
	.long	3536871
	.long	35629547
	.long	118399958
	.long	235126091
	.long	100654563
	.long	235142437
	.long	85009033
	.long	170419573
	.long	206236992
	.long	175763754
	.long	62306403
	.long	117611011
	.long	56556813
	.long	130898030
	.long	55522042
	.long	82191213
	.long	194236519
	.long	106557552
	.long	70928882
	.long	70693692
	.long	89199228
	.long	109796805
	.long	115841798
	.long	90693649
	.long	17715860
	.long	148711450
	.long	198616587
	.long	150806955
	.long	257097749
	.long	232437313
	.long	60213500
	.long	260689133
	.long	11953808
	.long	102713908
	.long	247938049
	.long	162598894
	.long	98544069
	.long	39189796
	.long	236391799
	.long	136703481
	.long	260424116
	.long	54115200
	.long	38084096
	.long	195771299
	.long	242185891
	.long	160776449
	.long	203431050
	.long	85170896
	.long	57892139
	.long	105059514
	.long	210141791
	.long	88176321
	.long	268435455
	.long	8388597
	.long	33554346
	.long	75497184
	.long	134217045
	.long	209713866
	.long	33552128
	.long	142602677
	.long	268429994
	.long	142598560
	.long	33543765
	.long	209701002
	.long	134199296
	.long	75474037
	.long	33525163
	.long	8352608
	.long	268391765
	.long	8336203
	.long	33492225
	.long	75424310
	.long	134132396
	.long	209616417
	.long	33440855
	.long	142476557
	.long	268288003
	.long	142439673
	.long	33366959
	.long	209505253
	.long	133983579
	.long	75237329
	.long	33266440
	.long	8070846
	.long	268085941
	.long	8005292
	.long	33135202
	.long	75040153
	.long	133720081
	.long	209174920
	.long	32969151
	.long	141973623
	.long	267752815
	.long	141871207
	.long	32764191
	.long	208867160
	.long	133309136
	.long	74525513
	.long	32516226
	.long	7281212
	.long	267255861
	.long	7133743
	.long	32221162
	.long	74082596
	.long	132717983
	.long	208127258
	.long	31874902
	.long	140831762
	.long	266562318
	.long	140631051
	.long	31473352
	.long	207524613
	.long	131913859
	.long	73076482
	.long	31012416
	.long	5721600
	.long	268435455
	.long	2047
	.long	8191
	.long	18431
	.long	32767
	.long	51199
	.long	73727
	.long	100351
	.long	131071
	.long	165887
	.long	204799
	.long	247807
	.long	294911
	.long	346111
	.long	401407
	.long	460799
	.long	524287
	.long	591871
	.long	663551
	.long	739327
	.long	819199
	.long	903167
	.long	991231
	.long	1083391
	.long	1179647
	.long	1279999
	.long	1384447
	.long	1492991
	.long	1605631
	.long	1722367
	.long	1843198
	.long	1968126
	.long	2097150
	.long	2230270
	.long	2367486
	.long	2508798
	.long	2654206
	.long	2803709
	.long	2957309
	.long	3115005
	.long	3276797
	.long	3442685
	.long	3612668
	.long	3786748
	.long	3964924
	.long	4147196
	.long	4333564
	.long	4524027
	.long	4718587
	.long	4917243
	.long	5119994
	.long	5326842
	.long	5537786
	.long	5752825
	.long	5971961
	.long	6195193
	.long	6422520
	.long	6653944
	.long	6889464
	.long	7129079
	.long	7372791
	.long	7620598
	.long	7872502
	.long	8128501
	.long	268435455
	.long	0
	.long	1
	.long	4
	.long	7
	.long	12
	.long	17
	.long	24
	.long	31
	.long	40
	.long	49
	.long	60
	.long	71
	.long	84
	.long	97
	.long	112
	.long	127
	.long	144
	.long	161
	.long	180
	.long	199
	.long	220
	.long	241
	.long	264
	.long	287
	.long	312
	.long	337
	.long	364
	.long	391
	.long	420
	.long	449
	.long	480
	.long	511
	.long	544
	.long	577
	.long	612
	.long	647
	.long	684
	.long	721
	.long	760
	.long	799
	.long	840
	.long	881
	.long	924
	.long	967
	.long	1012
	.long	1057
	.long	1104
	.long	1151
	.long	1200
	.long	1249
	.long	1300
	.long	1351
	.long	1404
	.long	1457
	.long	1512
	.long	1567
	.long	1624
	.long	1681
	.long	1740
	.long	1799
	.long	1860
	.long	1921
	.long	1984
	.size	bottom, 1792

	.type	exps,%object
	.p2align	2, 0x0
exps:
	.ascii	"\000\001\002\004\005\007\b\n\013\f\016\017\021\022\024\025\027\030\031\033\034\036\037!\"$%&()+,./1235689;<>?@BCEFHIKLMOPRSUVXYZ\\]_`bcdfgijlmopqstvwyz|}~\200\201\203\204\206\207\211\212\213\215\216\220\221\223\224\226\227\230\232\233\235\236\240\241\243\244\245\247\250\252\253\255\256\260\261\262\264\265\267"
	.size	exps, 128

	.section	".note.GNU-stack","",%progbits
