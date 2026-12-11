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
	.globl	rp_sigmoid
	.p2align	2
	.type	rp_sigmoid,%function
	.code	16
	.thumb_func
rp_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #16
	lsrs	r1, r0, #23
	uxtb	r3, r1
	subs	r3, #125
	movs	r1, #0
	cmp	r3, #2
	bhi	.LBB0_4
	movs	r6, #1
	mov	r2, r3
	ands	r2, r6
	bne	.LBB0_4
	ldr	r2, .LCPI0_0
	ands	r2, r0
	ldr	r4, .LCPI0_1
	adds	r4, r2, r4
	lsrs	r2, r4, #15
	bne	.LBB0_4
	ldr	r1, .LCPI0_2
	mov	r2, r0
	ands	r2, r1
	lsrs	r1, r4, #13
	lsls	r3, r3, #1
	orrs	r3, r1
	lsrs	r1, r0, #31
	str	r1, [sp, #12]
	lsls	r1, r1, #3
	orrs	r1, r3
	movs	r3, #20
	muls	r3, r1, r3
	str	r3, [sp, #8]
	ldr	r1, .LCPI0_3
	adds	r1, r1, r3
	ldr	r3, [r1, #4]
	ldr	r4, [r1, #8]
	str	r4, [sp]
	ldr	r4, [r1, #12]
	str	r4, [sp, #4]
	ldr	r5, [r1, #16]
	uxth	r7, r3
	muls	r7, r2, r7
	uxtb	r1, r7
	lsrs	r4, r3, #16
	mov	r3, r4
	subs	r3, #8
	lsls	r1, r3
	subs	r3, r4, #1
	lsls	r6, r3
	ldr	r3, [sp]
	adds	r3, r6, r3
	adds	r1, r3, r1
	asrs	r3, r5, #13
	muls	r3, r2, r3
	ldr	r6, [sp, #4]
	adds	r3, r3, r6
	ldr	r6, .LCPI0_2
	ands	r5, r6
	muls	r5, r2, r5
	lsrs	r5, r5, #13
	adds	r3, r3, r5
	asrs	r5, r3, #13
	muls	r5, r2, r5
	adds	r1, r1, r5
	ands	r3, r6
	muls	r3, r2, r3
	lsrs	r2, r3, #13
	adds	r1, r1, r2
	asrs	r1, r4
	lsrs	r2, r7, #8
	adds	r1, r1, r2
	asrs	r0, r0, #31
	eors	r0, r1
	ldr	r1, .LCPI0_3
	ldr	r2, [sp, #8]
	ldr	r1, [r1, r2]
	ldr	r2, [sp, #12]
	adds	r1, r1, r2
	adds	r1, r1, r0
.LBB0_4:
	mov	r0, r1
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	8388607
.LCPI0_1:
	.long	4293591040
.LCPI0_2:
	.long	8191
.LCPI0_3:
	.long	rows
.Lfunc_end0:
	.size	rp_sigmoid, .Lfunc_end0-rp_sigmoid
	.cantunwind
	.fnend

	.globl	rp_tanh
	.p2align	2
	.type	rp_tanh,%function
	.code	16
	.thumb_func
rp_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #20
	lsrs	r1, r0, #23
	uxtb	r4, r1
	subs	r4, #125
	movs	r1, #0
	cmp	r4, #2
	bhi	.LBB1_4
	movs	r5, #1
	mov	r2, r4
	ands	r2, r5
	bne	.LBB1_4
	ldr	r2, .LCPI1_0
	ands	r2, r0
	ldr	r3, .LCPI1_1
	adds	r2, r2, r3
	lsrs	r3, r2, #15
	bne	.LBB1_4
	ldr	r3, .LCPI1_2
	mov	r1, r0
	ands	r1, r3
	lsrs	r2, r2, #13
	lsls	r3, r4, #1
	orrs	r3, r2
	movs	r2, #16
	orrs	r2, r3
	movs	r3, #20
	muls	r3, r2, r3
	str	r3, [sp, #16]
	ldr	r2, .LCPI1_3
	adds	r2, r2, r3
	ldr	r7, [r2, #4]
	ldr	r3, [r2, #8]
	str	r3, [sp]
	ldr	r3, [r2, #12]
	str	r3, [sp, #4]
	ldr	r2, [r2, #16]
	uxth	r6, r7
	muls	r6, r1, r6
	mov	r3, r5
	str	r5, [sp, #12]
	uxtb	r5, r6
	lsrs	r4, r7, #16
	str	r4, [sp, #8]
	mov	r7, r4
	subs	r7, #8
	lsls	r5, r7
	subs	r7, r4, #1
	mov	r4, r3
	lsls	r4, r7
	ldr	r3, [sp]
	adds	r4, r4, r3
	adds	r4, r4, r5
	asrs	r5, r2, #13
	muls	r5, r1, r5
	ldr	r3, [sp, #4]
	adds	r5, r5, r3
	ldr	r7, .LCPI1_2
	ands	r2, r7
	muls	r2, r1, r2
	lsrs	r2, r2, #13
	adds	r2, r5, r2
	asrs	r5, r2, #13
	muls	r5, r1, r5
	adds	r4, r4, r5
	ands	r2, r7
	muls	r2, r1, r2
	lsrs	r1, r2, #13
	adds	r1, r4, r1
	ldr	r2, [sp, #8]
	asrs	r1, r2
	lsrs	r2, r6, #8
	ldr	r3, .LCPI1_3
	ldr	r4, [sp, #16]
	ldr	r3, [r3, r4]
	adds	r2, r2, r3
	adds	r2, r2, r1
	ldr	r1, [sp, #12]
	lsls	r1, r1, #31
	ands	r1, r0
	orrs	r1, r2
.LBB1_4:
	mov	r0, r1
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	8388607
.LCPI1_1:
	.long	4293591040
.LCPI1_2:
	.long	8191
.LCPI1_3:
	.long	rows
.Lfunc_end1:
	.size	rp_tanh, .Lfunc_end1-rp_tanh
	.cantunwind
	.fnend

	.globl	rp_exp
	.p2align	2
	.type	rp_exp,%function
	.code	16
	.thumb_func
rp_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #16
	lsrs	r1, r0, #23
	uxtb	r3, r1
	subs	r3, #125
	movs	r1, #0
	cmp	r3, #2
	bhi	.LBB2_4
	movs	r6, #1
	mov	r2, r3
	ands	r2, r6
	bne	.LBB2_4
	ldr	r2, .LCPI2_0
	ands	r2, r0
	ldr	r4, .LCPI2_1
	adds	r4, r2, r4
	lsrs	r2, r4, #15
	bne	.LBB2_4
	ldr	r1, .LCPI2_2
	mov	r2, r0
	ands	r2, r1
	lsrs	r1, r4, #13
	lsrs	r4, r0, #31
	str	r4, [sp, #12]
	lsls	r4, r4, #3
	adds	r1, r4, r1
	lsls	r3, r3, #1
	adds	r1, r1, r3
	adds	r1, #24
	movs	r3, #20
	muls	r3, r1, r3
	str	r3, [sp, #8]
	ldr	r1, .LCPI2_3
	adds	r1, r1, r3
	ldr	r3, [r1, #4]
	ldr	r4, [r1, #8]
	str	r4, [sp]
	ldr	r4, [r1, #12]
	str	r4, [sp, #4]
	ldr	r5, [r1, #16]
	uxth	r7, r3
	muls	r7, r2, r7
	uxtb	r1, r7
	lsrs	r4, r3, #16
	mov	r3, r4
	subs	r3, #8
	lsls	r1, r3
	subs	r3, r4, #1
	lsls	r6, r3
	ldr	r3, [sp]
	adds	r3, r6, r3
	adds	r1, r3, r1
	asrs	r3, r5, #13
	muls	r3, r2, r3
	ldr	r6, [sp, #4]
	adds	r3, r3, r6
	ldr	r6, .LCPI2_2
	ands	r5, r6
	muls	r5, r2, r5
	lsrs	r5, r5, #13
	adds	r3, r3, r5
	asrs	r5, r3, #13
	muls	r5, r2, r5
	adds	r1, r1, r5
	ands	r3, r6
	muls	r3, r2, r3
	lsrs	r2, r3, #13
	adds	r1, r1, r2
	asrs	r1, r4
	lsrs	r2, r7, #8
	adds	r1, r1, r2
	asrs	r0, r0, #31
	eors	r0, r1
	ldr	r1, .LCPI2_3
	ldr	r2, [sp, #8]
	ldr	r1, [r1, r2]
	ldr	r2, [sp, #12]
	adds	r1, r1, r2
	adds	r1, r1, r0
.LBB2_4:
	mov	r0, r1
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	8388607
.LCPI2_1:
	.long	4293591040
.LCPI2_2:
	.long	8191
.LCPI2_3:
	.long	rows
.Lfunc_end2:
	.size	rp_exp, .Lfunc_end2-rp_exp
	.cantunwind
	.fnend

	.type	rows,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
rows:
	.long	1058176674
	.long	917535
	.long	4294965405
	.long	174092
	.long	4294966946
	.long	1058177676
	.long	917535
	.long	8021
	.long	173413
	.long	4294967044
	.long	1058178679
	.long	983071
	.long	1930
	.long	345626
	.long	4294966808
	.long	1058179682
	.long	983071
	.long	4294953909
	.long	344512
	.long	4294966782
	.long	1061361415
	.long	983133
	.long	4294961227
	.long	4294794890
	.long	4294942263
	.long	1061364385
	.long	917597
	.long	4294963844
	.long	4294856136
	.long	4294954835
	.long	1061367353
	.long	917597
	.long	3989
	.long	4294831181
	.long	4294954850
	.long	1061370320
	.long	983133
	.long	5721
	.long	4294645425
	.long	4294942216
	.long	1054540476
	.long	1048639
	.long	4294952280
	.long	4294262323
	.long	4294965022
	.long	1054538471
	.long	1114175
	.long	4294964541
	.long	4293548126
	.long	4294962670
	.long	1054536466
	.long	983103
	.long	3799
	.long	4294610265
	.long	4294966013
	.long	1054534461
	.long	983103
	.long	5973
	.long	4294607894
	.long	4294966121
	.long	1047765989
	.long	983411
	.long	8609
	.long	358425
	.long	4294867646
	.long	1047754109
	.long	983411
	.long	5257
	.long	159065
	.long	4294867673
	.long	1047742235
	.long	852339
	.long	4294967085
	.long	4294957227
	.long	4294942378
	.long	1047730367
	.long	1048947
	.long	4294947899
	.long	4294488028
	.long	4294767929
	.long	1049685622
	.long	1048811
	.long	29009
	.long	1021702
	.long	4294933140
	.long	1049693158
	.long	917739
	.long	4294959291
	.long	238305
	.long	4294958816
	.long	1049700692
	.long	983275
	.long	4294952096
	.long	442720
	.long	4294950047
	.long	1049708225
	.long	917739
	.long	4294959445
	.long	204175
	.long	4294958758
	.long	1062372902
	.long	1048742
	.long	4294937124
	.long	4294436914
	.long	4294688374
	.long	1062378201
	.long	983205
	.long	6266
	.long	504480
	.long	4294827962
	.long	1062383492
	.long	917669
	.long	5484
	.long	112919
	.long	4294897729
	.long	1062388775
	.long	983205
	.long	4294966651
	.long	4294914907
	.long	4294828250
	.long	1068186766
	.long	917590
	.long	605
	.long	4294767135
	.long	5494
	.long	1068189506
	.long	1048662
	.long	10146
	.long	4294210698
	.long	21841
	.long	1068192247
	.long	983126
	.long	4294965452
	.long	4294610834
	.long	10994
	.long	1068194988
	.long	983126
	.long	13067
	.long	4294632949
	.long	10886
	.long	1078787231
	.long	983450
	.long	4294963301
	.long	4294939593
	.long	209997
	.long	1078800356
	.long	917914
	.long	7232
	.long	196166
	.long	105086
	.long	1078813495
	.long	1114523
	.long	4294944859
	.long	4294023875
	.long	841651
	.long	1078826646
	.long	1048987
	.long	3444
	.long	370074
	.long	421115
	.long	1061117036
	.long	983136
	.long	4294966056
	.long	4294632219
	.long	4294955101
	.long	1061113975
	.long	917600
	.long	5965
	.long	4294787596
	.long	4294961112
	.long	1061110914
	.long	983136
	.long	662
	.long	4294583260
	.long	4294955091
	.long	1061107854
	.long	917600
	.long	4294966097
	.long	4294763141
	.long	4294961106
	.long	1050663597
	.long	983360
	.long	13376
	.long	4294661504
	.long	4294803670
	.long	1050653371
	.long	983359
	.long	2687
	.long	415720
	.long	4294803676
	.long	1050643155
	.long	917823
	.long	4294963640
	.long	44292
	.long	4294885684
	.long	1050632950
	.long	983359
	.long	16315
	.long	4294729454
	.long	4294804093
	.size	rows, 800

	.section	".note.GNU-stack","",%progbits
