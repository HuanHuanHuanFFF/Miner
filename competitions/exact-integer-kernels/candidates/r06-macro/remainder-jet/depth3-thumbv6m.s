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
	.globl	jet_exp
	.p2align	2
	.type	jet_exp,%function
	.code	16
	.thumb_func
jet_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #12
	movs	r1, #1
	lsls	r1, r1, #31
	mov	r2, r0
	bics	r2, r1
	ldr	r1, .LCPI0_0
	adds	r2, r2, r1
	lsrs	r1, r2, #22
	bne	.LBB0_4
	uxth	r1, r0
	ldr	r3, .LCPI0_1
	adds	r1, r1, r3
	lsrs	r2, r2, #16
	lsrs	r3, r0, #31
	lsls	r6, r3, #6
	orrs	r6, r2
	lsls	r2, r6, #4
	ldr	r3, .LCPI0_2
	adds	r4, r3, r2
	movs	r5, #12
	ldrsh	r5, [r4, r5]
	muls	r5, r1, r5
	ldr	r2, [r3, r2]
	adds	r2, r5, r2
	movs	r3, #14
	ldrsh	r3, [r4, r3]
	muls	r3, r1, r3
	ldr	r7, [r4, #4]
	ldr	r4, [r4, #8]
	adds	r5, r3, r4
	asrs	r3, r5, #15
	muls	r3, r1, r3
	adds	r3, r3, r7
	str	r3, [sp, #8]
	asrs	r7, r3, #15
	muls	r7, r1, r7
	asrs	r4, r7, #15
	adds	r2, r2, r4
	adds	r4, r2, #4
	lsls	r4, r4, #24
	lsrs	r4, r4, #27
	cmp	r0, #0
	bmi	.LBB0_5
	movs	r3, #127
	lsls	r3, r3, #23
	cmp	r4, #0
	beq	.LBB0_6
.LBB0_3:
	lsrs	r0, r2, #8
	adds	r0, r0, r3
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
.LBB0_4:
	movs	r0, #0
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
.LBB0_5:
	movs	r3, #31
	lsls	r3, r3, #25
	cmp	r4, #0
	bne	.LBB0_3
.LBB0_6:
	str	r3, [sp, #4]
	lsls	r3, r6, #3
	ldr	r4, .LCPI0_3
	ldrsh	r6, [r4, r3]
	ldr	r4, .LCPI0_4
	ands	r7, r4
	lsls	r4, r2, #24
	asrs	r4, r4, #9
	adds	r4, r4, r7
	adds	r4, r4, r6
	str	r4, [sp]
	ldr	r4, .LCPI0_3
	adds	r6, r4, r3
	movs	r3, #2
	ldrsh	r3, [r6, r3]
	movs	r4, #4
	ldrsh	r4, [r6, r4]
	muls	r4, r1, r4
	asrs	r4, r4, #15
	adds	r3, r4, r3
	muls	r3, r1, r3
	asrs	r3, r3, #15
	ldr	r7, .LCPI0_4
	ands	r5, r7
	adds	r3, r5, r3
	ldr	r4, .LCPI0_5
	adds	r3, r3, r4
	muls	r3, r1, r3
	asrs	r3, r3, #15
	ldr	r5, [sp, #8]
	ands	r5, r7
	adds	r3, r5, r3
	adds	r3, r3, r4
	muls	r3, r1, r3
	asrs	r1, r3, #15
	ldr	r3, [sp]
	adds	r3, r3, r1
	mov	r4, r3
	subs	r4, #64
	adds	r2, #128
	lsrs	r1, r2, #8
	ldr	r2, [sp, #4]
	adds	r1, r1, r2
	movs	r2, #128
	mvns	r2, r2
	cmp	r4, r2
	bhi	.LBB0_8
	asrs	r0, r3, #31
	adds	r0, r0, r1
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
.LBB0_8:
	ldrh	r2, [r6, #6]
	lsls	r0, r0, #1
	adds	r0, r0, #1
	muls	r0, r2, r0
	lsls	r0, r0, #16
	lsrs	r0, r0, #31
	adds	r0, r1, r0
	subs	r0, r0, #1
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	3233808384
.LCPI0_1:
	.long	4294934528
.LCPI0_2:
	.long	heads
.LCPI0_3:
	.long	tails
.LCPI0_4:
	.long	32767
.LCPI0_5:
	.long	4294950912
.Lfunc_end0:
	.size	jet_exp, .Lfunc_end0-jet_exp
	.cantunwind
	.fnend

	.globl	jet_sigmoid
	.p2align	2
	.type	jet_sigmoid,%function
	.code	16
	.thumb_func
jet_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #16
	movs	r1, #1
	lsls	r1, r1, #31
	mov	r2, r0
	bics	r2, r1
	ldr	r1, .LCPI1_0
	adds	r1, r2, r1
	lsrs	r2, r1, #22
	bne	.LBB1_4
	uxth	r2, r0
	ldr	r3, .LCPI1_1
	adds	r2, r2, r3
	lsrs	r1, r1, #16
	lsrs	r3, r0, #31
	lsls	r7, r3, #6
	orrs	r7, r1
	movs	r1, #128
	str	r1, [sp, #12]
	orrs	r7, r1
	lsls	r1, r7, #4
	ldr	r3, .LCPI1_2
	adds	r4, r3, r1
	movs	r5, #12
	ldrsh	r5, [r4, r5]
	muls	r5, r2, r5
	ldr	r1, [r3, r1]
	adds	r3, r5, r1
	movs	r1, #14
	ldrsh	r1, [r4, r1]
	muls	r1, r2, r1
	ldr	r5, [r4, #4]
	ldr	r4, [r4, #8]
	adds	r6, r1, r4
	asrs	r1, r6, #15
	muls	r1, r2, r1
	adds	r1, r1, r5
	str	r1, [sp, #8]
	asrs	r1, r1, #15
	muls	r1, r2, r1
	asrs	r5, r1, #15
	adds	r3, r3, r5
	adds	r5, r3, #4
	lsls	r5, r5, #24
	lsrs	r5, r5, #27
	cmp	r0, #0
	bmi	.LBB1_5
	movs	r4, #125
	lsls	r4, r4, #23
	cmp	r5, #0
	beq	.LBB1_6
.LBB1_3:
	lsrs	r0, r3, #8
	adds	r0, r0, r4
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
.LBB1_4:
	movs	r0, #0
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
.LBB1_5:
	movs	r4, #31
	lsls	r4, r4, #25
	cmp	r5, #0
	bne	.LBB1_3
.LBB1_6:
	str	r4, [sp, #4]
	lsls	r4, r7, #3
	ldr	r5, .LCPI1_3
	ldrsh	r7, [r5, r4]
	ldr	r5, .LCPI1_4
	ands	r1, r5
	lsls	r5, r3, #24
	asrs	r5, r5, #9
	adds	r1, r5, r1
	adds	r1, r1, r7
	str	r1, [sp]
	ldr	r1, .LCPI1_3
	adds	r7, r1, r4
	movs	r4, #2
	ldrsh	r4, [r7, r4]
	movs	r5, #4
	ldrsh	r5, [r7, r5]
	muls	r5, r2, r5
	asrs	r5, r5, #15
	adds	r4, r5, r4
	muls	r4, r2, r4
	asrs	r4, r4, #15
	ldr	r1, .LCPI1_4
	ands	r6, r1
	adds	r4, r6, r4
	ldr	r5, .LCPI1_5
	adds	r4, r4, r5
	muls	r4, r2, r4
	asrs	r4, r4, #15
	ldr	r6, [sp, #8]
	ands	r6, r1
	adds	r4, r6, r4
	adds	r4, r4, r5
	muls	r4, r2, r4
	asrs	r2, r4, #15
	ldr	r1, [sp]
	adds	r2, r1, r2
	mov	r4, r2
	subs	r4, #64
	adds	r3, #128
	lsrs	r1, r3, #8
	ldr	r3, [sp, #4]
	adds	r1, r1, r3
	ldr	r3, [sp, #12]
	mvns	r3, r3
	cmp	r4, r3
	bhi	.LBB1_8
	asrs	r0, r2, #31
	adds	r0, r0, r1
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
.LBB1_8:
	ldrh	r2, [r7, #6]
	lsls	r0, r0, #1
	adds	r0, r0, #1
	muls	r0, r2, r0
	lsls	r0, r0, #16
	lsrs	r0, r0, #31
	adds	r0, r1, r0
	subs	r0, r0, #1
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	3233808384
.LCPI1_1:
	.long	4294934528
.LCPI1_2:
	.long	heads
.LCPI1_3:
	.long	tails
.LCPI1_4:
	.long	32767
.LCPI1_5:
	.long	4294950912
.Lfunc_end1:
	.size	jet_sigmoid, .Lfunc_end1-jet_sigmoid
	.cantunwind
	.fnend

	.globl	jet_tanh
	.p2align	2
	.type	jet_tanh,%function
	.code	16
	.thumb_func
jet_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #12
	ldr	r2, .LCPI2_0
	mov	r1, r0
	ands	r1, r2
	ldr	r2, .LCPI2_1
	adds	r2, r1, r2
	lsrs	r1, r2, #22
	bne	.LBB2_3
	uxth	r1, r0
	ldr	r4, .LCPI2_2
	adds	r1, r1, r4
	movs	r4, #1
	lsls	r4, r4, #8
	lsrs	r6, r2, #16
	orrs	r6, r4
	lsls	r2, r6, #4
	ldr	r4, .LCPI2_3
	adds	r5, r4, r2
	movs	r7, #12
	ldrsh	r7, [r5, r7]
	muls	r7, r1, r7
	ldr	r2, [r4, r2]
	adds	r2, r7, r2
	movs	r4, #14
	ldrsh	r4, [r5, r4]
	muls	r4, r1, r4
	ldr	r7, [r5, #4]
	ldr	r5, [r5, #8]
	adds	r3, r4, r5
	str	r3, [sp, #4]
	asrs	r4, r3, #15
	muls	r4, r1, r4
	adds	r3, r4, r7
	str	r3, [sp, #8]
	asrs	r7, r3, #15
	muls	r7, r1, r7
	asrs	r3, r7, #15
	adds	r2, r2, r3
	adds	r3, r2, #4
	lsls	r3, r3, #24
	lsrs	r4, r3, #27
	ldr	r3, .LCPI2_0
	adds	r5, r3, #1
	ands	r5, r0
	movs	r3, #125
	lsls	r3, r3, #23
	orrs	r3, r5
	cmp	r4, #0
	beq	.LBB2_4
	lsrs	r0, r2, #8
	adds	r0, r0, r3
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
.LBB2_3:
	movs	r0, #0
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
.LBB2_4:
	lsls	r4, r6, #3
	ldr	r5, .LCPI2_4
	ldrsh	r6, [r5, r4]
	ldr	r5, .LCPI2_5
	ands	r7, r5
	lsls	r5, r2, #24
	asrs	r5, r5, #9
	adds	r5, r5, r7
	adds	r5, r5, r6
	str	r5, [sp]
	ldr	r5, .LCPI2_4
	adds	r6, r5, r4
	movs	r4, #2
	ldrsh	r4, [r6, r4]
	movs	r5, #4
	ldrsh	r5, [r6, r5]
	muls	r5, r1, r5
	asrs	r5, r5, #15
	adds	r4, r5, r4
	muls	r4, r1, r4
	asrs	r4, r4, #15
	ldr	r5, [sp, #4]
	ldr	r7, .LCPI2_5
	ands	r5, r7
	adds	r4, r5, r4
	ldr	r5, .LCPI2_6
	adds	r4, r4, r5
	muls	r4, r1, r4
	asrs	r4, r4, #15
	ldr	r7, [sp, #8]
	ldr	r5, .LCPI2_5
	ands	r7, r5
	adds	r4, r7, r4
	ldr	r5, .LCPI2_6
	adds	r4, r4, r5
	muls	r4, r1, r4
	asrs	r1, r4, #15
	ldr	r4, [sp]
	adds	r4, r4, r1
	mov	r5, r4
	subs	r5, #64
	adds	r2, #128
	lsrs	r1, r2, #8
	adds	r1, r1, r3
	movs	r2, #128
	mvns	r2, r2
	cmp	r5, r2
	bhi	.LBB2_6
	asrs	r0, r4, #31
	adds	r0, r0, r1
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
.LBB2_6:
	ldrh	r2, [r6, #6]
	lsls	r0, r0, #1
	adds	r0, r0, #1
	muls	r0, r2, r0
	lsls	r0, r0, #16
	lsrs	r0, r0, #31
	adds	r0, r1, r0
	subs	r0, r0, #1
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	2147483647
.LCPI2_1:
	.long	3233808384
.LCPI2_2:
	.long	4294934528
.LCPI2_3:
	.long	heads
.LCPI2_4:
	.long	tails
.LCPI2_5:
	.long	32767
.LCPI2_6:
	.long	4294950912
.Lfunc_end2:
	.size	jet_tanh, .Lfunc_end2-jet_tanh
	.cantunwind
	.fnend

	.type	heads,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
heads:
	.long	2277555597
	.long	4029645600
	.long	142363601
	.long	196744
	.long	2286469697
	.long	305180709
	.long	142920732
	.long	196744
	.long	2295418685
	.long	4099141468
	.long	143480044
	.long	196745
	.long	2304402700
	.long	379151082
	.long	144041545
	.long	196745
	.long	2313421876
	.long	4177603860
	.long	144605243
	.long	196746
	.long	2322476353
	.long	462123074
	.long	145171148
	.long	196746
	.long	2331566268
	.long	4265103102
	.long	145739268
	.long	196747
	.long	2340691760
	.long	3775392757
	.long	146309611
	.long	196748
	.long	2349852968
	.long	66742774
	.long	146882186
	.long	196748
	.long	2359050032
	.long	3876580340
	.long	147457003
	.long	196749
	.long	2368283092
	.long	172528902
	.long	148034069
	.long	196749
	.long	2377552290
	.long	3986983010
	.long	148613394
	.long	196750
	.long	2386857766
	.long	287566182
	.long	149194986
	.long	196750
	.long	2396199662
	.long	4106673040
	.long	149778855
	.long	196751
	.long	2405578122
	.long	411927172
	.long	150365009
	.long	196751
	.long	2414993288
	.long	4235723272
	.long	150953457
	.long	196752
	.long	2424445304
	.long	3766910470
	.long	151544208
	.long	196753
	.long	2433934314
	.long	79239823
	.long	152137271
	.long	196753
	.long	2443460463
	.long	3910138835
	.long	152732655
	.long	196754
	.long	2453023897
	.long	227231273
	.long	153330370
	.long	196754
	.long	2462624760
	.long	4062912014
	.long	153930424
	.long	196755
	.long	2472263201
	.long	384804897
	.long	154532826
	.long	196755
	.long	2481939365
	.long	4225304870
	.long	155137586
	.long	196756
	.long	2491653400
	.long	3773261319
	.long	155744714
	.long	196757
	.long	2501405455
	.long	102425554
	.long	156354217
	.long	196757
	.long	2511195679
	.long	3950225339
	.long	156966106
	.long	196758
	.long	2521024220
	.long	284284699
	.long	157580390
	.long	196758
	.long	2530891230
	.long	4136998767
	.long	158197078
	.long	196759
	.long	2540796857
	.long	475991644
	.long	158816180
	.long	196759
	.long	2550741255
	.long	38691243
	.long	159437704
	.long	196760
	.long	2560724573
	.long	3898849099
	.long	160061662
	.long	196761
	.long	2570746965
	.long	245314897
	.long	160688061
	.long	196761
	.long	2580808584
	.long	4110483962
	.long	161316912
	.long	196762
	.long	2590909583
	.long	461980583
	.long	161948225
	.long	196762
	.long	2601050116
	.long	37232864
	.long	162582008
	.long	196763
	.long	2611230337
	.long	3909992532
	.long	163218272
	.long	196764
	.long	2621450403
	.long	269109465
	.long	163857026
	.long	196764
	.long	2631710470
	.long	4146979179
	.long	164498280
	.long	196765
	.long	2642010693
	.long	511226158
	.long	165142044
	.long	196765
	.long	2652351230
	.long	99278701
	.long	165788328
	.long	196766
	.long	2662732238
	.long	3984888730
	.long	166437141
	.long	196767
	.long	2673153877
	.long	356906318
	.long	167088493
	.long	196767
	.long	2683616305
	.long	4247727179
	.long	167742395
	.long	196768
	.long	2694119682
	.long	3846201467
	.long	168398856
	.long	196769
	.long	2704664168
	.long	226081262
	.long	169057886
	.long	196769
	.long	2715249923
	.long	4124795102
	.long	169719496
	.long	196770
	.long	2725877111
	.long	509967789
	.long	170383695
	.long	196770
	.long	2736545892
	.long	119027940
	.long	171050494
	.long	196771
	.long	2747256429
	.long	4025727798
	.long	171719903
	.long	196772
	.long	2758008886
	.long	418917759
	.long	172391931
	.long	196772
	.long	2768803427
	.long	36026564
	.long	173066590
	.long	196773
	.long	2779640217
	.long	3950806578
	.long	173743890
	.long	196774
	.long	2790519420
	.long	352108319
	.long	174423840
	.long	196774
	.long	2801441204
	.long	4272327948
	.long	175106451
	.long	196775
	.long	2812405735
	.long	3900316067
	.long	175791734
	.long	196776
	.long	2823413179
	.long	309825208
	.long	176479700
	.long	262312
	.long	2834463705
	.long	4238284359
	.long	177170358
	.long	262313
	.long	2845557482
	.long	3874544248
	.long	177863719
	.long	262314
	.long	2856694678
	.long	292357534
	.long	178559793
	.long	262314
	.long	2867875465
	.long	4229153332
	.long	179258593
	.long	262315
	.long	2879100012
	.long	3873782497
	.long	179960127
	.long	262316
	.long	2890368490
	.long	299997815
	.long	180664407
	.long	262316
	.long	2901681072
	.long	4245228529
	.long	181371443
	.long	262317
	.long	2913037930
	.long	3898325624
	.long	182081247
	.long	262318
	.long	4049680658
	.long	3887209342
	.long	253121417
	.long	4294704911
	.long	4033892450
	.long	3823912840
	.long	252134654
	.long	4294704912
	.long	4018165794
	.long	535451513
	.long	251151738
	.long	4294704912
	.long	4002500451
	.long	464291662
	.long	250172654
	.long	4294704913
	.long	3986896181
	.long	389223116
	.long	249197387
	.long	4294704914
	.long	3971352746
	.long	310261110
	.long	248225923
	.long	4294704915
	.long	3955869910
	.long	227420826
	.long	247258245
	.long	4294704916
	.long	3940447435
	.long	140717383
	.long	246294341
	.long	4294704917
	.long	3925085087
	.long	50165842
	.long	245334194
	.long	4294704918
	.long	3909782631
	.long	4250748502
	.long	244377790
	.long	4294704919
	.long	3894539833
	.long	4152545713
	.long	243425116
	.long	4294704920
	.long	3879356462
	.long	4050539659
	.long	242476155
	.long	4294704921
	.long	3864232285
	.long	3944745165
	.long	241530894
	.long	4294704922
	.long	3849167071
	.long	3835177003
	.long	240589318
	.long	4294704923
	.long	3834160592
	.long	500624411
	.long	239651413
	.long	4294704923
	.long	3819212617
	.long	383552990
	.long	238717165
	.long	4294704924
	.long	3804322918
	.long	262751864
	.long	237786558
	.long	4294704925
	.long	3789491269
	.long	138235574
	.long	236859580
	.long	4294704926
	.long	3774717443
	.long	10018605
	.long	235936216
	.long	4294704927
	.long	3760001215
	.long	4173082680
	.long	235016452
	.long	4294704928
	.long	3745342360
	.long	4037507578
	.long	234100274
	.long	4294704929
	.long	3730740655
	.long	3898274910
	.long	233187667
	.long	4294704930
	.long	3716195876
	.long	534173465
	.long	232278618
	.long	4294704930
	.long	3701707801
	.long	387668389
	.long	231373114
	.long	4294704931
	.long	3687276211
	.long	237548361
	.long	230471139
	.long	4294704932
	.long	3672900884
	.long	83827472
	.long	229572681
	.long	4294704933
	.long	3658581601
	.long	4221487057
	.long	228677726
	.long	4294704934
	.long	3644318143
	.long	4060606508
	.long	227786260
	.long	4294704935
	.long	3630110294
	.long	3896167050
	.long	226898269
	.long	4294704936
	.long	3615957836
	.long	506957087
	.long	226013741
	.long	4294770472
	.long	3601860552
	.long	335441382
	.long	225132661
	.long	4294770473
	.long	3587818229
	.long	160408231
	.long	224255015
	.long	4294770474
	.long	3573830652
	.long	4276838643
	.long	223380792
	.long	4294770475
	.long	3559897607
	.long	4094811686
	.long	222509976
	.long	4294770476
	.long	3546018882
	.long	3909308261
	.long	221642556
	.long	4294770477
	.long	3532194265
	.long	499116452
	.long	220778518
	.long	4294770477
	.long	3518423546
	.long	306700701
	.long	219917848
	.long	4294770478
	.long	3504706513
	.long	110848986
	.long	219060533
	.long	4294770479
	.long	3491042957
	.long	4206541998
	.long	218206561
	.long	4294770480
	.long	3477432671
	.long	4003858488
	.long	217355918
	.long	4294770481
	.long	3463875446
	.long	3797779044
	.long	216508591
	.long	4294770482
	.long	3450371076
	.long	367091432
	.long	215664568
	.long	4294770482
	.long	3436919355
	.long	154259785
	.long	214823836
	.long	4294770483
	.long	3423520077
	.long	4233039064
	.long	213986381
	.long	4294770484
	.long	3410173037
	.long	4013507761
	.long	213152191
	.long	4294770485
	.long	3396878033
	.long	3790646206
	.long	212321253
	.long	4294770486
	.long	3383634861
	.long	343241913
	.long	211493555
	.long	4294770486
	.long	3370443319
	.long	113758756
	.long	210669083
	.long	4294770487
	.long	3357303207
	.long	4175951442
	.long	209847826
	.long	4294770488
	.long	3344214322
	.long	3939898212
	.long	209029771
	.long	4294770489
	.long	3331176467
	.long	479353672
	.long	208214905
	.long	4294770489
	.long	3318189441
	.long	236781497
	.long	207403216
	.long	4294770490
	.long	3305253047
	.long	4285936195
	.long	206594691
	.long	4294770491
	.long	3292367087
	.long	4036895808
	.long	205789319
	.long	4294770492
	.long	3279531365
	.long	3784640213
	.long	204987086
	.long	4294770493
	.long	3266745684
	.long	307956476
	.long	204187981
	.long	4294770493
	.long	3254009850
	.long	49308025
	.long	203391992
	.long	4294770494
	.long	3241323668
	.long	4082449123
	.long	202599105
	.long	4294770495
	.long	3228686946
	.long	3817457565
	.long	201809310
	.long	4294770496
	.long	3216099489
	.long	328087517
	.long	201022594
	.long	4294770496
	.long	3203561105
	.long	56802215
	.long	200238945
	.long	4294770497
	.long	3191071605
	.long	4077355727
	.long	199458351
	.long	4294770498
	.long	3178630796
	.long	3799825659
	.long	198680801
	.long	4294770499
	.long	3166238490
	.long	297965983
	.long	197906282
	.long	4294770499
	.long	2918877625
	.long	4018005104
	.long	4273988041
	.long	56
	.long	2922528170
	.long	3933882952
	.long	4273918330
	.long	56
	.long	2926173571
	.long	3849482990
	.long	4273849136
	.long	56
	.long	2929813814
	.long	3764807289
	.long	4273780460
	.long	56
	.long	2933448879
	.long	458632449
	.long	4273712302
	.long	55
	.long	2937078751
	.long	373411486
	.long	4273644663
	.long	55
	.long	2940703414
	.long	287921007
	.long	4273577543
	.long	55
	.long	2944322851
	.long	202163087
	.long	4273510943
	.long	55
	.long	2947937045
	.long	116139805
	.long	4273444863
	.long	55
	.long	2951545980
	.long	29853243
	.long	4273379303
	.long	55
	.long	2955149642
	.long	4238272779
	.long	4273314264
	.long	55
	.long	2958748012
	.long	4151465903
	.long	4273249745
	.long	55
	.long	2962341077
	.long	4064401996
	.long	4273185748
	.long	55
	.long	2965928820
	.long	3977083144
	.long	4273122273
	.long	55
	.long	2969511226
	.long	3889511433
	.long	4273059319
	.long	55
	.long	2973088279
	.long	3801688952
	.long	4272996887
	.long	55
	.long	2976659964
	.long	492392317
	.long	4272934978
	.long	54
	.long	2980226266
	.long	404074560
	.long	4272873591
	.long	54
	.long	2983787171
	.long	315512300
	.long	4272812726
	.long	54
	.long	2987342662
	.long	226707628
	.long	4272752385
	.long	54
	.long	2990892726
	.long	137662634
	.long	4272692566
	.long	54
	.long	2994437348
	.long	48379409
	.long	4272633269
	.long	54
	.long	2997976513
	.long	4253827342
	.long	4272574496
	.long	54
	.long	3001510207
	.long	4164073931
	.long	4272516246
	.long	54
	.long	3005038416
	.long	4074088566
	.long	4272458519
	.long	54
	.long	3008561126
	.long	3983873338
	.long	4272401314
	.long	54
	.long	3012078322
	.long	3893430338
	.long	4272344633
	.long	54
	.long	3015589991
	.long	3802761660
	.long	4272288475
	.long	54
	.long	3019096120
	.long	490643921
	.long	4272232839
	.long	53
	.long	3022596694
	.long	399530157
	.long	4272177726
	.long	53
	.long	3026091700
	.long	308196987
	.long	4272123136
	.long	53
	.long	3029581125
	.long	216646502
	.long	4272069068
	.long	53
	.long	3033064956
	.long	124880790
	.long	4272015523
	.long	53
	.long	3036543179
	.long	32901940
	.long	4271962500
	.long	53
	.long	3040015782
	.long	4235679338
	.long	4271909998
	.long	53
	.long	3043482751
	.long	4143280477
	.long	4271858018
	.long	53
	.long	3046944075
	.long	4050674741
	.long	4271806560
	.long	53
	.long	3050399740
	.long	3957864214
	.long	4271755623
	.long	53
	.long	3053849735
	.long	3864850981
	.long	4271705207
	.long	53
	.long	3057294046
	.long	3771637124
	.long	4271655311
	.long	53
	.long	3060732662
	.long	456999254
	.long	4271605936
	.long	52
	.long	3064165570
	.long	363390395
	.long	4271557081
	.long	52
	.long	3067592759
	.long	269587153
	.long	4271508745
	.long	52
	.long	3071014217
	.long	175591606
	.long	4271460928
	.long	52
	.long	3074429932
	.long	81405829
	.long	4271413630
	.long	52
	.long	3077839892
	.long	4281999193
	.long	4271366850
	.long	52
	.long	3081244087
	.long	4187439177
	.long	4271320588
	.long	52
	.long	3084642504
	.long	4092695148
	.long	4271274844
	.long	52
	.long	3088035134
	.long	3997769174
	.long	4271229616
	.long	52
	.long	3091421964
	.long	3902663323
	.long	4271184904
	.long	52
	.long	3094802983
	.long	3807379657
	.long	4271140709
	.long	52
	.long	3098178182
	.long	490694767
	.long	4271097028
	.long	51
	.long	3101547549
	.long	395061656
	.long	4271053862
	.long	51
	.long	3104911074
	.long	299256911
	.long	4271011211
	.long	51
	.long	3108268746
	.long	203282587
	.long	4270969072
	.long	51
	.long	3111620555
	.long	107140735
	.long	4270927447
	.long	51
	.long	3114966491
	.long	10833406
	.long	4270886334
	.long	51
	.long	3118306544
	.long	4209329943
	.long	4270845732
	.long	51
	.long	3121640704
	.long	4112697799
	.long	4270805641
	.long	51
	.long	3124968961
	.long	4015906312
	.long	4270766060
	.long	51
	.long	3128291306
	.long	3918957521
	.long	4270726989
	.long	51
	.long	3131607729
	.long	3821853461
	.long	4270688426
	.long	51
	.long	3134918220
	.long	503370693
	.long	4270650371
	.long	50
	.long	3138222770
	.long	405962193
	.long	4270612823
	.long	50
	.long	2752179726
	.long	3775199009
	.long	42007663
	.long	130961
	.long	2744878637
	.long	3943443313
	.long	42147085
	.long	130961
	.long	2737587833
	.long	4112243236
	.long	42285472
	.long	130961
	.long	2730307349
	.long	4281594638
	.long	42422824
	.long	130961
	.long	2723037218
	.long	156526079
	.long	42559140
	.long	130961
	.long	2715777473
	.long	326968003
	.long	42694418
	.long	130961
	.long	2708528148
	.long	497948963
	.long	42828657
	.long	130961
	.long	2701289275
	.long	3890690275
	.long	42961858
	.long	130962
	.long	2694060886
	.long	4062736837
	.long	43094018
	.long	130962
	.long	2686843015
	.long	4235309961
	.long	43225138
	.long	130962
	.long	2679635693
	.long	113438187
	.long	43355217
	.long	130962
	.long	2672438951
	.long	287051939
	.long	43484253
	.long	130962
	.long	2665252822
	.long	461179752
	.long	43612248
	.long	130962
	.long	2658077336
	.long	3857042928
	.long	43739199
	.long	130963
	.long	2650912524
	.long	4032186349
	.long	43865106
	.long	130963
	.long	2643758418
	.long	4207831312
	.long	43989969
	.long	130963
	.long	2636615048
	.long	89006343
	.long	44113788
	.long	130963
	.long	2629482443
	.long	265641856
	.long	44236562
	.long	130963
	.long	2622360635
	.long	442766375
	.long	44358291
	.long	130963
	.long	2615249652
	.long	3841601192
	.long	44478975
	.long	130964
	.long	2608149524
	.long	4019691181
	.long	44598613
	.long	130964
	.long	2601060280
	.long	4198257630
	.long	44717205
	.long	130964
	.long	2593981950
	.long	82329061
	.long	44834752
	.long	130964
	.long	2586914562
	.long	261835881
	.long	44951252
	.long	130964
	.long	2579858144
	.long	441806612
	.long	45066707
	.long	130964
	.long	2572812725
	.long	3843462540
	.long	45181115
	.long	130965
	.long	2565778332
	.long	4024348539
	.long	45294478
	.long	130965
	.long	2558754993
	.long	4205685897
	.long	45406795
	.long	130965
	.long	2551742736
	.long	92503135
	.long	45518066
	.long	130965
	.long	2544741588
	.long	274730662
	.long	45628292
	.long	130965
	.long	2537751576
	.long	457397001
	.long	45737472
	.long	130965
	.long	2530772726
	.long	3861723445
	.long	45845608
	.long	130966
	.long	2523805064
	.long	4045254868
	.long	45952698
	.long	130966
	.long	2516848618
	.long	4229212567
	.long	46058745
	.long	130966
	.long	2509903412
	.long	118625068
	.long	46163748
	.long	130966
	.long	2502969473
	.long	303422790
	.long	46267707
	.long	130966
	.long	2496046826
	.long	488634263
	.long	46370624
	.long	130966
	.long	2489135495
	.long	3895480788
	.long	46472498
	.long	130967
	.long	2482235506
	.long	4081507254
	.long	46573330
	.long	130967
	.long	2475346884
	.long	4267934967
	.long	46673121
	.long	130967
	.long	2468469653
	.long	159792467
	.long	46771872
	.long	65431
	.long	2461603836
	.long	347010186
	.long	46869583
	.long	65431
	.long	2454749458
	.long	534616670
	.long	46966254
	.long	65431
	.long	2447906543
	.long	3943833236
	.long	47061888
	.long	65432
	.long	2441075113
	.long	4132204790
	.long	47156484
	.long	65432
	.long	2434255192
	.long	25985359
	.long	47250044
	.long	65432
	.long	2427446803
	.long	215105390
	.long	47342568
	.long	65432
	.long	2420649967
	.long	404593448
	.long	47434057
	.long	65432
	.long	2413864709
	.long	3815670867
	.long	47524512
	.long	65433
	.long	2407091049
	.long	4005882571
	.long	47613935
	.long	65433
	.long	2400329009
	.long	4196449903
	.long	47702327
	.long	65433
	.long	2393578612
	.long	92401443
	.long	47789688
	.long	65433
	.long	2386839878
	.long	283667663
	.long	47876019
	.long	65433
	.long	2380112828
	.long	475277153
	.long	47961323
	.long	65433
	.long	2373397484
	.long	3888451275
	.long	48045599
	.long	65434
	.long	2366693866
	.long	4080734978
	.long	48128850
	.long	65434
	.long	2360001993
	.long	4273349636
	.long	48211076
	.long	65434
	.long	2353321887
	.long	171323857
	.long	48292280
	.long	65434
	.long	2346653567
	.long	364588145
	.long	48372462
	.long	65434
	.long	2339997053
	.long	3779396592
	.long	48451624
	.long	65435
	.long	2333352364
	.long	3973294175
	.long	48529766
	.long	65435
	.long	2326719519
	.long	4167502295
	.long	48606892
	.long	65435
	.long	2320098537
	.long	67049589
	.long	48683002
	.long	65435
	.long	2313489436
	.long	261866591
	.long	48758098
	.long	65435
	.long	2732942424
	.long	372786599
	.long	4091684841
	.long	65688
	.long	2742901843
	.long	3855100872
	.long	4091957621
	.long	65688
	.long	2752811694
	.long	4117300078
	.long	4092240023
	.long	65687
	.long	2762672048
	.long	85680634
	.long	4092531924
	.long	131222
	.long	2772482975
	.long	350214880
	.long	4092833200
	.long	131221
	.long	2782244550
	.long	3837198250
	.long	4093143729
	.long	131221
	.long	2791956847
	.long	4104216563
	.long	4093463387
	.long	131220
	.long	2801619945
	.long	77564270
	.long	4093792053
	.long	131219
	.long	2811233924
	.long	347211745
	.long	4094129603
	.long	131218
	.long	2820798867
	.long	3839452458
	.long	4094475915
	.long	131218
	.long	2830314858
	.long	4111870268
	.long	4094830867
	.long	131217
	.long	2839781984
	.long	90757664
	.long	4095194336
	.long	131216
	.long	2849200333
	.long	366083066
	.long	4095566201
	.long	131215
	.long	2858569996
	.long	3864137988
	.long	4095946340
	.long	131215
	.long	2867891067
	.long	4142504338
	.long	4096334631
	.long	131214
	.long	2877163639
	.long	127472660
	.long	4096730954
	.long	131213
	.long	2886387810
	.long	409009429
	.long	4097135187
	.long	131212
	.long	2895563678
	.long	3913404223
	.long	4097547210
	.long	131212
	.long	2904691344
	.long	4198237017
	.long	4097966903
	.long	131211
	.long	2913770911
	.long	189796425
	.long	4098394146
	.long	131210
	.long	2922802482
	.long	478047000
	.long	4098828819
	.long	131209
	.long	2931786164
	.long	3989276402
	.long	4099270803
	.long	131209
	.long	2940722064
	.long	4281062695
	.long	4099719980
	.long	131208
	.long	2949610293
	.long	279692589
	.long	4100176232
	.long	131207
	.long	2958450962
	.long	3796354210
	.long	4100639440
	.long	131207
	.long	2967244183
	.long	4093656911
	.long	4101109488
	.long	131206
	.long	2975990072
	.long	97885992
	.long	4101586259
	.long	131205
	.long	2984688745
	.long	399002702
	.long	4102069636
	.long	131204
	.long	2993340320
	.long	3923291411
	.long	4102559503
	.long	196740
	.long	3001944917
	.long	4228326906
	.long	4103055746
	.long	196739
	.long	3010502656
	.long	240392635
	.long	4103558249
	.long	196738
	.long	3019013661
	.long	3770673475
	.long	4104066898
	.long	196738
	.long	3027478055
	.long	4081775544
	.long	4104581581
	.long	196737
	.long	3035895965
	.long	99980924
	.long	4105102183
	.long	196736
	.long	3044267516
	.long	415247660
	.long	4105628592
	.long	196735
	.long	3052592839
	.long	3953856935
	.long	4106160697
	.long	196735
	.long	3060872062
	.long	4273380365
	.long	4106698387
	.long	196734
	.long	3069105318
	.long	300098242
	.long	4107241551
	.long	196733
	.long	3077292738
	.long	3845192307
	.long	4107790079
	.long	196733
	.long	3085434457
	.long	4171265557
	.long	4108343861
	.long	196732
	.long	3093530609
	.long	204596972
	.long	4108902791
	.long	196731
	.long	3101581331
	.long	535141514
	.long	4109466759
	.long	196730
	.long	3109586762
	.long	4089177298
	.long	4110035658
	.long	196730
	.long	3117547039
	.long	129305598
	.long	4110609383
	.long	196729
	.long	3125462303
	.long	466705568
	.long	4111187827
	.long	196728
	.long	3133332695
	.long	4027654050
	.long	4111770886
	.long	196728
	.long	3141158358
	.long	74751054
	.long	4112358455
	.long	196727
	.long	3148939434
	.long	419174479
	.long	4112950431
	.long	196726
	.long	3156676069
	.long	3987199921
	.long	4113546711
	.long	196726
	.long	3164368408
	.long	41426153
	.long	4114147193
	.long	196725
	.long	3172016597
	.long	393029845
	.long	4114751776
	.long	196724
	.long	3179620784
	.long	3968285376
	.long	4115360360
	.long	196724
	.long	3187181118
	.long	29790308
	.long	4115972844
	.long	196723
	.long	3194697749
	.long	388720111
	.long	4116589131
	.long	196722
	.long	3202170826
	.long	3971347974
	.long	4117209122
	.long	196722
	.long	3209600501
	.long	40270277
	.long	4117832719
	.long	196721
	.long	3216986927
	.long	406661319
	.long	4118459827
	.long	196720
	.long	3224330255
	.long	3996793126
	.long	4119090350
	.long	196720
	.long	3231630642
	.long	73260927
	.long	4119724192
	.long	196719
	.long	3238888240
	.long	447237879
	.long	4120361261
	.long	196718
	.long	3246103206
	.long	4044994875
	.long	4121001463
	.long	196718
	.long	3253275696
	.long	129126022
	.long	4121644706
	.long	196717
	.long	3260405867
	.long	510803364
	.long	4122290897
	.long	196716
	.long	3267493877
	.long	4116296691
	.long	4122939948
	.long	196716
	.size	heads, 5120

	.type	tails,%object
	.p2align	2, 0x0
tails:
	.long	3926048920
	.long	65581
	.long	3949840640
	.long	45
	.long	3973658614
	.long	589870
	.long	3997619198
	.long	46
	.long	4021626885
	.long	262190
	.long	4045800358
	.long	131118
	.long	4070112107
	.long	46
	.long	4094421272
	.long	393263
	.long	4118866926
	.long	47
	.long	4143376621
	.long	131119
	.long	4167961377
	.long	47
	.long	4192715744
	.long	524335
	.long	4217490199
	.long	47
	.long	4242415503
	.long	48
	.long	4267378481
	.long	48
	.long	4292480850
	.long	48
	.long	22744310
	.long	327728
	.long	48045340
	.long	655408
	.long	73475330
	.long	49
	.long	99013234
	.long	49
	.long	124525573
	.long	65585
	.long	150323570
	.long	49
	.long	176081875
	.long	65585
	.long	201985521
	.long	50
	.long	227943563
	.long	50
	.long	254146210
	.long	50
	.long	280311238
	.long	50
	.long	306634331
	.long	524338
	.long	333002727
	.long	65586
	.long	359585120
	.long	51
	.long	386143602
	.long	51
	.long	412885711
	.long	262195
	.long	439743608
	.long	2621491
	.long	466669071
	.long	65587
	.long	493731868
	.long	52
	.long	520824928
	.long	52
	.long	548090402
	.long	52
	.long	575526519
	.long	52
	.long	602987673
	.long	52
	.long	630512173
	.long	393269
	.long	658191254
	.long	53
	.long	685972547
	.long	196661
	.long	713889534
	.long	53
	.long	741930556
	.long	131126
	.long	770038892
	.long	54
	.long	798243911
	.long	54
	.long	826595619
	.long	54
	.long	855033662
	.long	54
	.long	883616792
	.long	262199
	.long	912326330
	.long	55
	.long	941033489
	.long	55
	.long	969990970
	.long	65591
	.long	998981078
	.long	55
	.long	1028069471
	.long	65592
	.long	1057343096
	.long	393272
	.long	3234197311
	.long	56
	.long	3263630759
	.long	56
	.long	3293245638
	.long	65593
	.long	3322887210
	.long	57
	.long	3352750130
	.long	57
	.long	3382690398
	.long	57
	.long	3412716967
	.long	57
	.long	3442926289
	.long	262202
	.long	3473207497
	.long	327738
	.long	4233233197
	.long	65616
	.long	4275433445
	.long	80
	.long	22285971
	.long	458832
	.long	64152333
	.long	80
	.long	105769193
	.long	131151
	.long	147133189
	.long	79
	.long	188467988
	.long	79
	.long	229634337
	.long	78
	.long	270588701
	.long	65614
	.long	311415911
	.long	78
	.long	352001371
	.long	196685
	.long	392555223
	.long	77
	.long	432858573
	.long	77
	.long	472984265
	.long	76
	.long	513067397
	.long	76
	.long	552911982
	.long	131148
	.long	592580664
	.long	76
	.long	632099687
	.long	75
	.long	671491554
	.long	75
	.long	710742143
	.long	75
	.long	749866130
	.long	74
	.long	788841342
	.long	65610
	.long	827641414
	.long	74
	.long	866202906
	.long	458826
	.long	904720108
	.long	73
	.long	943055104
	.long	73
	.long	981261949
	.long	589897
	.long	1019226112
	.long	72
	.long	1057155888
	.long	2424904
	.long	3242377807
	.long	72
	.long	3279958990
	.long	72
	.long	3317379556
	.long	71
	.long	3354663454
	.long	71
	.long	3391829238
	.long	71
	.long	3428857193
	.long	70
	.long	3465754763
	.long	262214
	.long	3502490912
	.long	70
	.long	3539061551
	.long	70
	.long	3575456666
	.long	327749
	.long	3611758520
	.long	327749
	.long	3647944935
	.long	69
	.long	3683921965
	.long	69
	.long	3719818694
	.long	68
	.long	3755593926
	.long	65604
	.long	3791134381
	.long	68
	.long	3826582274
	.long	131139
	.long	3861909232
	.long	67
	.long	3897047260
	.long	67
	.long	3932150786
	.long	67
	.long	3967039506
	.long	66
	.long	4001820873
	.long	66
	.long	4036431248
	.long	66
	.long	4070963477
	.long	65602
	.long	4105240811
	.long	65601
	.long	4139570469
	.long	1769537
	.long	4173596663
	.long	65
	.long	4207545680
	.long	65
	.long	4241373819
	.long	8650816
	.long	4275094973
	.long	64
	.long	13747700
	.long	65600
	.long	47133241
	.long	64
	.long	80470395
	.long	1441855
	.long	113576484
	.long	131135
	.long	146653624
	.long	63
	.long	3530744223
	.long	11
	.long	3536438752
	.long	65547
	.long	3542038343
	.long	11
	.long	3547710342
	.long	65547
	.long	3553364094
	.long	11
	.long	3559011394
	.long	11
	.long	3564700954
	.long	11
	.long	3570387335
	.long	65547
	.long	3576094793
	.long	11
	.long	3581753436
	.long	11
	.long	3587494145
	.long	11
	.long	3593091519
	.long	917515
	.long	3598783074
	.long	11
	.long	3604482819
	.long	11
	.long	3610240005
	.long	11
	.long	3615944220
	.long	11
	.long	3621587529
	.long	11
	.long	3627297251
	.long	11
	.long	3633041039
	.long	262155
	.long	3638757963
	.long	11
	.long	3644522344
	.long	458763
	.long	3650216078
	.long	393227
	.long	3655921850
	.long	11
	.long	3661562693
	.long	65547
	.long	3667327964
	.long	11
	.long	3673083524
	.long	327691
	.long	3678797724
	.long	11
	.long	3684443097
	.long	65547
	.long	3690192967
	.long	11
	.long	3695897163
	.long	11
	.long	3701540765
	.long	65547
	.long	3707244107
	.long	11
	.long	3713000632
	.long	11
	.long	3718644119
	.long	196619
	.long	3724405742
	.long	11
	.long	3730062098
	.long	65547
	.long	3735754405
	.long	11
	.long	3741464214
	.long	11
	.long	3747210011
	.long	196619
	.long	3752850612
	.long	11
	.long	3758543908
	.long	589835
	.long	3764255344
	.long	11
	.long	3769888988
	.long	11
	.long	3775582440
	.long	11
	.long	3781215311
	.long	655371
	.long	3786867967
	.long	11
	.long	3792559386
	.long	11
	.long	3798148848
	.long	458763
	.long	3803827450
	.long	11
	.long	3809462747
	.long	458763
	.long	3815057494
	.long	11
	.long	3820684109
	.long	11
	.long	3826320829
	.long	1114123
	.long	3831950007
	.long	11
	.long	3837590878
	.long	458763
	.long	3843102941
	.long	11
	.long	3848677483
	.long	131083
	.long	3854313276
	.long	65547
	.long	3859882114
	.long	1048587
	.long	3865456485
	.long	786443
	.long	3871014653
	.long	27983883
	.long	3876571727
	.long	262155
	.long	3882146883
	.long	11
	.long	3887599521
	.long	65547
	.long	3675995331
	.long	65514
	.long	3664770112
	.long	65514
	.long	3653374322
	.long	131050
	.long	3642161396
	.long	65514
	.long	3630821123
	.long	131050
	.long	3619428220
	.long	65514
	.long	3608147405
	.long	65514
	.long	3596741874
	.long	196586
	.long	3585359727
	.long	393194
	.long	3574009672
	.long	65514
	.long	3562659325
	.long	65514
	.long	3551202434
	.long	131050
	.long	3539852092
	.long	65514
	.long	3528518139
	.long	65514
	.long	3517069302
	.long	65514
	.long	3505660873
	.long	131050
	.long	3494243181
	.long	65514
	.long	3482790971
	.long	65514
	.long	3471434465
	.long	131050
	.long	3460033385
	.long	65514
	.long	3448570160
	.long	65514
	.long	3437117157
	.long	65514
	.long	3425705611
	.long	65514
	.long	3414358390
	.long	131050
	.long	3402827849
	.long	65514
	.long	3391480568
	.long	65514
	.long	3380019400
	.long	196586
	.long	3368564815
	.long	65514
	.long	3357163377
	.long	65514
	.long	3345754986
	.long	6946794
	.long	3334402246
	.long	65514
	.long	3322995562
	.long	393194
	.long	3311482513
	.long	65514
	.long	3300130003
	.long	65514
	.long	3288672293
	.long	131050
	.long	3277326813
	.long	3538922
	.long	3265974966
	.long	65514
	.long	3254522581
	.long	786410
	.long	3243194825
	.long	589802
	.long	3231782551
	.long	196586
	.long	1073010616
	.long	65514
	.long	1061620512
	.long	65514
	.long	1050222153
	.long	65514
	.long	1038933551
	.long	65514
	.long	1027667810
	.long	65514
	.long	1016329729
	.long	524266
	.long	1004979660
	.long	65514
	.long	993669665
	.long	524266
	.long	982443532
	.long	196586
	.long	971172939
	.long	65515
	.long	959852373
	.long	65515
	.long	948631910
	.long	851947
	.long	937424006
	.long	65515
	.long	926165649
	.long	65515
	.long	914949445
	.long	655339
	.long	903794245
	.long	524267
	.long	892546857
	.long	196587
	.long	881406343
	.long	65515
	.long	870268667
	.long	196587
	.long	859119926
	.long	720875
	.long	847970821
	.long	65515
	.long	836954978
	.long	65515
	.long	825804666
	.long	65515
	.long	814801087
	.long	65515
	.long	779032363
	.long	458955
	.long	884851259
	.long	200
	.long	989204995
	.long	65734
	.long	3239837505
	.long	195
	.long	3341495175
	.long	193
	.long	3441941861
	.long	190
	.long	3540974734
	.long	188
	.long	3638627846
	.long	185
	.long	3735040075
	.long	183
	.long	3830060922
	.long	524468
	.long	3923773828
	.long	177
	.long	4016167510
	.long	175
	.long	4107200522
	.long	172
	.long	4196865812
	.long	655530
	.long	4285320827
	.long	167
	.long	77394952
	.long	165
	.long	163178623
	.long	162
	.long	247530456
	.long	160
	.long	330633596
	.long	157
	.long	412535936
	.long	393371
	.long	493018089
	.long	152
	.long	572247794
	.long	150
	.long	650123599
	.long	131219
	.long	726732666
	.long	145
	.long	802153218
	.long	65678
	.long	876158685
	.long	140
	.long	948970429
	.long	138
	.long	1020470374
	.long	135
	.long	3238208020
	.long	133
	.long	3307268307
	.long	130
	.long	3374975981
	.long	196736
	.long	3441549901
	.long	196734
	.long	3506766581
	.long	655483
	.long	3570844012
	.long	3604601
	.long	3633654327
	.long	119
	.long	3695312728
	.long	116
	.long	3755619535
	.long	114
	.long	3814845728
	.long	112
	.long	3872847326
	.long	109
	.long	3929654335
	.long	65643
	.long	3985306036
	.long	105
	.long	4039719038
	.long	65639
	.long	4093046869
	.long	101
	.long	4145089297
	.long	98
	.long	4196077904
	.long	96
	.long	4245888815
	.long	65630
	.long	4294631677
	.long	65628
	.long	47190015
	.long	90
	.long	93712173
	.long	88
	.long	139053061
	.long	85
	.long	183297875
	.long	1900627
	.long	226368013
	.long	1245265
	.long	268446253
	.long	655439
	.long	309517206
	.long	262221
	.long	349432059
	.long	65611
	.long	388235473
	.long	73
	.long	426099267
	.long	1704007
	.long	462830130
	.long	131141
	.long	498655284
	.long	65603
	.long	533336993
	.long	65
	.long	567023777
	.long	63
	.long	599725381
	.long	65597
	.long	631443107
	.long	1703996
	.long	662234622
	.long	58
	.size	tails, 2560

	.section	".note.GNU-stack","",%progbits
