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
	.globl	qc_exp
	.p2align	2
	.type	qc_exp,%function
	.code	16
	.thumb_func
qc_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #12
	movs	r3, #1
	movs	r1, #255
	lsls	r2, r1, #13
	ands	r2, r0
	lsls	r4, r3, #19
	movs	r1, #0
	cmp	r2, r4
	bne	.LBB0_9
	lsls	r2, r3, #31
	mov	r4, r0
	bics	r4, r2
	movs	r2, #195
	lsls	r2, r2, #24
	adds	r2, r4, r2
	lsrs	r4, r2, #26
	bne	.LBB0_9
	lsrs	r2, r2, #21
	lsrs	r5, r0, #31
	lsls	r4, r5, #5
	orrs	r4, r2
	movs	r2, #20
	muls	r2, r4, r2
	ldr	r4, .LCPI0_0
	adds	r2, r4, r2
	ldr	r7, [r2, #16]
	cmp	r7, #0
	beq	.LBB0_9
	str	r5, [sp, #8]
	ldr	r1, .LCPI0_1
	ands	r1, r0
	ldm	r2!, {r4, r5, r6}
	ldr	r2, [r2]
	str	r2, [sp]
	muls	r5, r1, r5
	adds	r5, r5, r4
	movs	r4, #31
	str	r7, [sp, #4]
	ands	r4, r7
	mov	r2, r3
	lsls	r2, r4
	subs	r7, r2, #1
	ands	r7, r5
	lsrs	r5, r4
	muls	r6, r1, r6
	lsrs	r4, r6, #16
	mov	r6, r4
	muls	r6, r5, r6
	cmp	r0, #0
	bmi	.LBB0_6
	subs	r2, r2, r4
	adds	r4, r6, r7
	cmp	r4, r2
	bhs	.LBB0_8
	movs	r3, #0
	b	.LBB0_8
.LBB0_6:
	movs	r3, #0
	cmp	r7, r6
	bhs	.LBB0_8
	mvns	r3, r3
.LBB0_8:
	ldr	r4, [sp, #4]
	ldr	r2, [sp, #8]
	ldr	r6, [sp]
	adds	r2, r6, r2
	lsrs	r4, r4, #8
	muls	r1, r4, r1
	adds	r1, r5, r1
	adds	r1, r1, r3
	asrs	r0, r0, #31
	eors	r0, r1
	adds	r1, r2, r0
.LBB0_9:
	mov	r0, r1
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	bank
.LCPI0_1:
	.long	8191
.Lfunc_end0:
	.size	qc_exp, .Lfunc_end0-qc_exp
	.cantunwind
	.fnend

	.globl	qc_sigmoid
	.p2align	2
	.type	qc_sigmoid,%function
	.code	16
	.thumb_func
qc_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	movs	r2, #1
	movs	r1, #255
	lsls	r3, r1, #13
	ands	r3, r0
	lsls	r4, r2, #19
	movs	r1, #0
	cmp	r3, r4
	bne	.LBB1_7
	lsls	r2, r2, #31
	mov	r3, r0
	bics	r3, r2
	movs	r2, #195
	lsls	r2, r2, #24
	adds	r2, r3, r2
	lsrs	r3, r2, #26
	bne	.LBB1_7
	lsrs	r2, r2, #21
	lsrs	r4, r0, #31
	lsls	r3, r4, #5
	orrs	r3, r2
	movs	r2, #64
	orrs	r2, r3
	movs	r3, #20
	muls	r3, r2, r3
	ldr	r2, .LCPI1_0
	adds	r3, r2, r3
	ldr	r6, [r3, #16]
	cmp	r6, #0
	beq	.LBB1_7
	str	r4, [sp, #4]
	movs	r5, #31
	ands	r5, r6
	ldr	r4, .LCPI1_1
	ands	r4, r0
	ldm	r3!, {r1, r7}
	ldr	r2, [r3]
	muls	r7, r4, r7
	adds	r1, r7, r1
	mov	r7, r1
	lsrs	r7, r5
	lsrs	r6, r6, #8
	muls	r6, r4, r6
	adds	r6, r7, r6
	str	r6, [sp]
	movs	r6, #0
	mvns	r6, r6
	lsls	r6, r5
	bics	r1, r6
	muls	r2, r4, r2
	lsrs	r2, r2, #16
	muls	r2, r7, r2
	subs	r3, #8
	cmp	r1, r2
	blo	.LBB1_5
	ldr	r2, [sp, #4]
	ldr	r1, [sp]
	b	.LBB1_6
.LBB1_5:
	ldr	r1, [sp]
	subs	r1, r1, #1
	ldr	r2, [sp, #4]
.LBB1_6:
	asrs	r0, r0, #31
	eors	r0, r1
	ldr	r1, [r3, #12]
	adds	r1, r1, r2
	adds	r1, r1, r0
.LBB1_7:
	mov	r0, r1
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	bank
.LCPI1_1:
	.long	8191
.Lfunc_end1:
	.size	qc_sigmoid, .Lfunc_end1-qc_sigmoid
	.cantunwind
	.fnend

	.globl	qc_tanh
	.p2align	2
	.type	qc_tanh,%function
	.code	16
	.thumb_func
qc_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #4
	movs	r1, #255
	lsls	r2, r1, #13
	ands	r2, r0
	movs	r1, #1
	lsls	r3, r1, #19
	movs	r1, #0
	cmp	r2, r3
	bne	.LBB2_6
	ldr	r3, .LCPI2_0
	mov	r2, r0
	ands	r2, r3
	movs	r3, #195
	lsls	r3, r3, #24
	adds	r2, r2, r3
	lsrs	r3, r2, #26
	bne	.LBB2_6
	lsrs	r2, r2, #21
	movs	r3, #128
	orrs	r3, r2
	movs	r2, #20
	muls	r2, r3, r2
	ldr	r3, .LCPI2_1
	adds	r2, r3, r2
	ldr	r5, [r2, #16]
	cmp	r5, #0
	beq	.LBB2_6
	movs	r4, #31
	ands	r4, r5
	ldr	r3, .LCPI2_2
	ands	r3, r0
	ldm	r2!, {r1, r7}
	ldr	r6, [r2]
	ldr	r2, [r2, #4]
	str	r2, [sp]
	muls	r7, r3, r7
	adds	r2, r7, r1
	mov	r7, r2
	lsrs	r7, r4
	lsrs	r1, r5, #8
	muls	r1, r3, r1
	ldr	r5, [sp]
	adds	r1, r5, r1
	adds	r1, r1, r7
	movs	r5, #0
	mvns	r5, r5
	lsls	r5, r4
	bics	r2, r5
	muls	r6, r3, r6
	lsrs	r3, r6, #16
	muls	r3, r7, r3
	cmp	r2, r3
	bhs	.LBB2_5
	subs	r1, r1, #1
.LBB2_5:
	ldr	r2, .LCPI2_0
	adds	r2, r2, #1
	ands	r0, r2
	orrs	r0, r1
	mov	r1, r0
.LBB2_6:
	mov	r0, r1
	add	sp, #4
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	2147483647
.LCPI2_1:
	.long	bank
.LCPI2_2:
	.long	8191
.Lfunc_end2:
	.size	qc_tanh, .Lfunc_end2-qc_tanh
	.cantunwind
	.fnend

	.type	bank,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
bank:
	.long	878234
	.long	270994
	.long	1024
	.long	1065636420
	.long	23
	.long	8105254
	.long	273119
	.long	1024
	.long	1065704433
	.long	23
	.long	2236377
	.long	275262
	.long	1024
	.long	1065772981
	.long	23
	.long	1596801
	.long	277421
	.long	1024
	.long	1065842066
	.long	23
	.long	3375375
	.long	280143
	.long	1024
	.long	1065929184
	.long	22
	.long	1424619
	.long	284555
	.long	1024
	.long	1066070356
	.long	22
	.long	13128
	.long	289036
	.long	1024
	.long	1066213751
	.long	22
	.long	3376946
	.long	293585
	.long	1024
	.long	1066359403
	.long	22
	.long	1129084
	.long	299378
	.long	1024
	.long	1066544699
	.long	21
	.long	571372
	.long	308881
	.long	1024
	.long	1066848804
	.long	21
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.long	83708
	.long	507166
	.long	1024
	.long	1064805306
	.long	23
	.long	3985911
	.long	503219
	.long	1024
	.long	1064679009
	.long	23
	.long	718315
	.long	499303
	.long	1024
	.long	1064553694
	.long	23
	.long	4111881
	.long	495417
	.long	1024
	.long	1064429355
	.long	23
	.zero	20
	.long	3599360
	.long	482997
	.long	1024
	.long	1064031896
	.long	22
	.long	1303029
	.long	475508
	.long	1024
	.long	1063792274
	.long	22
	.long	3253020
	.long	468137
	.long	1024
	.long	1063556368
	.long	22
	.long	661254
	.long	459082
	.long	1024
	.long	1063266621
	.long	21
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.long	11862360
	.long	262072
	.long	34
	.long	1057103859
	.long	24
	.long	6489742
	.long	262033
	.long	42
	.long	1057136616
	.long	24
	.long	13748555
	.long	261988
	.long	50
	.long	1057169367
	.long	24
	.long	127464
	.long	261933
	.long	58
	.long	1057202113
	.long	24
	.long	1600769
	.long	261855
	.long	68
	.long	1057243034
	.long	23
	.long	5808927
	.long	261703
	.long	84
	.long	1057308479
	.long	23
	.long	2426280
	.long	261520
	.long	100
	.long	1057373883
	.long	23
	.long	392366
	.long	261305
	.long	116
	.long	1057439237
	.long	23
	.long	905464
	.long	521983
	.long	272
	.long	1057520847
	.long	23
	.long	1199846
	.long	520776
	.long	335
	.long	1057651197
	.long	23
	.long	1923358
	.long	519319
	.long	399
	.long	1057781214
	.long	23
	.long	3555482
	.long	517617
	.long	462
	.long	1057910836
	.long	23
	.zero	20
	.zero	20
	.long	939140
	.long	504786
	.long	790
	.long	1058582488
	.long	22
	.long	3876676
	.long	498271
	.long	912
	.long	1058833287
	.long	22
	.long	250419
	.long	488969
	.long	1063
	.long	1059141865
	.long	21
	.long	259931
	.long	471658
	.long	1298
	.long	1059622413
	.long	21
	.zero	20
	.long	1460941
	.long	429827
	.long	1739
	.long	1060525273
	.long	21
	.zero	20
	.zero	20
	.zero	20
	.long	1949457
	.long	506009
	.long	5893
	.long	1062998764
	.long	21
	.zero	20
	.zero	20
	.zero	20
	.long	1306336
	.long	424188
	.long	31067
	.long	1064917724
	.long	22
	.zero	20
	.long	2716861
	.long	348488
	.long	129704
	.long	1065265637
	.long	23
	.long	4302356
	.long	258104
	.long	261134
	.long	1065320891
	.long	24
	.zero	20
	.long	7669208
	.long	262072
	.long	17
	.long	1056686106
	.long	23
	.long	2294214
	.long	262034
	.long	21
	.long	1056620592
	.long	23
	.long	1165902
	.long	261988
	.long	25
	.long	1056555089
	.long	23
	.long	4313536
	.long	261934
	.long	29
	.long	1056489599
	.long	23
	.long	3699550
	.long	261855
	.long	34
	.long	1056407757
	.long	22
	.long	3710865
	.long	261703
	.long	42
	.long	1056276866
	.long	22
	.long	329472
	.long	261520
	.long	50
	.long	1056146058
	.long	22
	.long	2490021
	.long	261305
	.long	58
	.long	1056015351
	.long	22
	.zero	20
	.long	3297510
	.long	520776
	.long	168
	.long	1055591431
	.long	22
	.zero	20
	.long	1458738
	.long	517617
	.long	231
	.long	1055072152
	.long	22
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.long	936877
	.long	429827
	.long	869
	.long	1049843278
	.long	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.long	218228
	.long	516206
	.long	261134
	.long	1065288566
	.long	24
	.long	30622788
	.long	380739
	.long	523544
	.long	1065329403
	.long	25
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.size	bank, 3200

	.section	".note.GNU-stack","",%progbits
