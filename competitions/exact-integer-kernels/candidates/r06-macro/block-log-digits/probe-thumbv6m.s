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
	.globl	blk_exp
	.p2align	2
	.type	blk_exp,%function
	.code	16
	.thumb_func
blk_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	mov	r1, r0
	movs	r0, #1
	lsls	r3, r0, #31
	mov	r2, r1
	bics	r2, r3
	ldr	r3, .LCPI0_0
	adds	r3, r2, r3
	ldr	r4, .LCPI0_1
	cmp	r3, r4
	bhi	.LBB0_2
	movs	r0, #0
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB0_2:
	lsrs	r3, r1, #31
	cmp	r1, #0
	bpl	.LBB0_4
	subs	r3, r3, #3
.LBB0_4:
	ldr	r5, .LCPI0_2
	asrs	r4, r1, #31
	ands	r1, r5
	adds	r1, r1, r5
	adds	r1, r1, #1
	lsrs	r2, r2, #23
	subs	r2, #122
	lsls	r1, r2
	lsls	r2, r1, #3
	eors	r2, r4
	adds	r2, r3, r2
	lsrs	r1, r1, #16
	ldr	r3, .LCPI0_3
	muls	r3, r1, r3
	lsrs	r1, r3, #27
	eors	r1, r4
	ldr	r3, .LCPI0_4
	muls	r3, r1, r3
	adds	r2, r2, r3
	ldr	r3, .LCPI0_5
	cmp	r2, r3
	bls	.LBB0_6
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB0_6:
	lsrs	r3, r2, #29
	lsls	r5, r3, #2
	ldr	r6, .LCPI0_6
	adds	r0, r3, #1
	lsls	r4, r0, #2
	ldr	r4, [r6, r4]
	cmp	r2, r4
	bhs	.LBB0_8
	ldr	r4, [r6, r5]
.LBB0_8:
	bhs	.LBB0_10
	mov	r0, r3
.LBB0_10:
	subs	r3, r2, r4
	lsrs	r7, r3, #25
	lsls	r4, r7, #2
	adds	r2, r7, #1
	lsls	r5, r2, #2
	ldr	r6, .LCPI0_7
	ldr	r5, [r6, r5]
	cmp	r3, r5
	bhs	.LBB0_12
	mov	r2, r7
.LBB0_12:
	str	r0, [sp, #4]
	bhs	.LBB0_14
	ldr	r5, [r6, r4]
.LBB0_14:
	subs	r3, r3, r5
	ldr	r0, .LCPI0_8
	mov	r6, r3
	ands	r6, r0
	lsrs	r7, r3, #17
	adds	r4, r7, #1
	lsls	r5, r4, #2
	ldr	r0, .LCPI0_9
	ldr	r5, [r0, r5]
	lsrs	r0, r5, #18
	lsls	r0, r0, #3
	adds	r0, r6, r0
	lsls	r6, r7, #2
	str	r6, [sp]
	ldr	r6, .LCPI0_8
	adds	r6, r6, #7
	cmp	r0, r6
	bhi	.LBB0_16
	mov	r4, r7
.LBB0_16:
	bhi	.LBB0_18
	ldr	r0, .LCPI0_9
	ldr	r5, [sp]
	ldr	r5, [r0, r5]
.LBB0_18:
	ldr	r0, .LCPI0_10
	ands	r0, r5
	subs	r0, r3, r0
	lsrs	r3, r3, #1
	muls	r3, r4, r3
	lsrs	r3, r3, #13
	adds	r4, r0, r3
	lsrs	r3, r4, #10
	lsls	r0, r2, #2
	ldr	r2, [sp, #4]
	lsls	r2, r2, #6
	orrs	r2, r0
	ldr	r0, .LCPI0_11
	ldr	r0, [r0, r2]
	lsls	r2, r0, #26
	lsrs	r5, r2, #22
	muls	r5, r3, r5
	movs	r2, #63
	lsls	r6, r2, #4
	adds	r6, #15
	ands	r6, r4
	lsrs	r4, r0, #6
	muls	r6, r4, r6
	adds	r5, r6, r5
	lsrs	r5, r5, #15
	muls	r4, r3, r4
	lsrs	r3, r4, #5
	adds	r3, r5, r3
	uxtb	r4, r3
	movs	r5, #128
	eors	r5, r4
	cmp	r5, #192
	bls	.LBB0_20
	movs	r0, #2
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB0_20:
	lsls	r1, r1, #23
	lsls	r4, r3, #24
	lsrs	r4, r4, #31
	adds	r1, r1, r4
	lsls	r0, r0, #10
	adds	r0, r3, r0
	lsrs	r0, r0, #8
	adds	r0, r1, r0
	lsls	r1, r2, #24
	adds	r0, r0, r1
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	3196059648
.LCPI0_1:
	.long	4219469823
.LCPI0_2:
	.long	8388607
.LCPI0_3:
	.long	47274
.LCPI0_4:
	.long	2806445060
.LCPI0_5:
	.long	1488522232
.LCPI0_6:
	.long	log1
.LCPI0_7:
	.long	log3
.LCPI0_8:
	.long	131064
.LCPI0_9:
	.long	bias
.LCPI0_10:
	.long	262143
.LCPI0_11:
	.long	prod12
.Lfunc_end0:
	.size	blk_exp, .Lfunc_end0-blk_exp
	.cantunwind
	.fnend

	.globl	blk_ideal
	.p2align	2
	.type	blk_ideal,%function
	.code	16
	.thumb_func
blk_ideal:
	.fnstart
	push	{r4, r5, r6, lr}
	mov	r2, r0
	movs	r0, #1
	lsls	r4, r0, #31
	mov	r3, r2
	bics	r3, r4
	ldr	r4, .LCPI1_0
	adds	r4, r3, r4
	ldr	r5, .LCPI1_1
	cmp	r4, r5
	bhi	.LBB1_2
	movs	r0, #0
	pop	{r4, r5, r6, pc}
.LBB1_2:
	lsrs	r4, r2, #31
	cmp	r2, #0
	bpl	.LBB1_4
	subs	r4, r4, #3
.LBB1_4:
	ldr	r6, .LCPI1_2
	asrs	r5, r2, #31
	ands	r2, r6
	adds	r2, r2, r6
	adds	r2, r2, #1
	lsrs	r3, r3, #23
	subs	r3, #122
	lsls	r2, r3
	lsls	r3, r2, #3
	eors	r3, r5
	adds	r3, r4, r3
	lsrs	r2, r2, #16
	ldr	r4, .LCPI1_3
	muls	r4, r2, r4
	lsrs	r2, r4, #27
	eors	r2, r5
	ldr	r4, .LCPI1_4
	muls	r4, r2, r4
	adds	r3, r3, r4
	ldr	r4, .LCPI1_5
	cmp	r3, r4
	bls	.LBB1_6
	pop	{r4, r5, r6, pc}
.LBB1_6:
	lsrs	r0, r1, #8
	lsls	r1, r1, #24
	lsrs	r1, r1, #31
	adds	r0, r1, r0
	lsls	r1, r2, #23
	adds	r0, r0, r1
	movs	r1, #63
	lsls	r1, r1, #24
	adds	r0, r0, r1
	pop	{r4, r5, r6, pc}
	.p2align	2
.LCPI1_0:
	.long	3196059648
.LCPI1_1:
	.long	4219469823
.LCPI1_2:
	.long	8388607
.LCPI1_3:
	.long	47274
.LCPI1_4:
	.long	2806445060
.LCPI1_5:
	.long	1488522232
.Lfunc_end1:
	.size	blk_ideal, .Lfunc_end1-blk_ideal
	.cantunwind
	.fnend

	.type	log1,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
log1:
	.long	0
	.long	479197128
	.long	870729690
	.long	1349926818
	.long	4294967295
	.size	log1, 20

	.type	log3,%object
	.p2align	2, 0x0
log3:
	.long	0
	.long	33294988
	.long	66081634
	.long	99376621
	.long	130190385
	.long	163485372
	.long	196272018
	.long	229567005
	.long	252937144
	.long	286232131
	.long	319018777
	.long	352313764
	.long	383127528
	.long	416422515
	.long	449209161
	.long	482504148
	.long	4294967295
	.size	log3, 68

	.type	bias,%object
	.p2align	2, 0x0
bias:
	.long	0
	.long	4
	.long	262160
	.long	524324
	.long	1835072
	.long	2097252
	.long	2359440
	.long	2621636
	.long	8126720
	.long	8388932
	.long	8651152
	.long	8913380
	.long	10224192
	.long	10486436
	.long	10748688
	.long	11010948
	.long	33293312
	.long	33555588
	.long	33817872
	.long	34080164
	.long	35391040
	.long	35653348
	.long	35915664
	.long	36177988
	.long	41683199
	.long	41945539
	.long	42207887
	.long	42470243
	.long	43781183
	.long	44043555
	.long	44305934
	.long	44568322
	.long	133959678
	.long	133959938
	.long	134484493
	.long	134484769
	.long	136057917
	.long	136058208
	.long	136582796
	.long	136583104
	.long	142350587
	.long	142350911
	.long	142875530
	.long	142875870
	.long	144449082
	.long	144449437
	.long	144974089
	.long	144974460
	.long	167519224
	.long	167519611
	.long	168044294
	.long	168044698
	.long	169617973
	.long	169618392
	.long	170143108
	.long	170143543
	.long	175911154
	.long	175911605
	.long	176436353
	.long	176436820
	.long	178010159
	.long	178010642
	.long	178535421
	.long	178535920
	.long	535314411
	.long	535577070
	.long	535839737
	.long	536102412
	.long	537413671
	.long	537676362
	.long	537939061
	.long	538201767
	.long	543707362
	.long	543970085
	.long	544232816
	.long	544495554
	.long	545806877
	.long	546069631
	.long	546332394
	.long	546595164
	.long	568878039
	.long	569140825
	.long	569403620
	.long	569666422
	.long	570977808
	.long	571240627
	.long	571503453
	.long	571766287
	.long	577272009
	.long	577534859
	.long	577797717
	.long	578060583
	.long	579372033
	.long	579634915
	.long	579897805
	.long	580160703
	.long	669552569
	.long	669553338
	.long	670078404
	.long	670079190
	.long	671652847
	.long	671653649
	.long	672178746
	.long	672179564
	.long	677947557
	.long	677948390
	.long	678473520
	.long	678474369
	.long	680048090
	.long	680048955
	.long	680574116
	.long	680574997
	.long	702858126
	.long	703121167
	.long	703384216
	.long	703647273
	.long	704958914
	.long	705221986
	.long	705485067
	.long	705748156
	.long	711254132
	.long	711517237
	.long	711780349
	.long	712043469
	.long	713355174
	.long	713618310
	.long	713881454
	.long	714144606
	.long	2136276822
	.long	2136539990
	.long	2136803166
	.long	2137066350
	.long	2138378118
	.long	2138641318
	.long	2138904525
	.long	2139167741
	.long	2144673845
	.long	2144937076
	.long	2145200315
	.long	2145463563
	.long	2146775394
	.long	2147038657
	.long	2147301928
	.long	2147565208
	.long	2169848591
	.long	2169849741
	.long	2170375188
	.long	2170376355
	.long	2171950394
	.long	2171951576
	.long	2172477055
	.long	2172478253
	.long	2178246628
	.long	2178247842
	.long	2178773352
	.long	2178774583
	.long	2180348685
	.long	2180349931
	.long	2180875473
	.long	2180876735
	.long	2270269109
	.long	2270532530
	.long	2270795960
	.long	2271059397
	.long	2272371419
	.long	2272634872
	.long	2272898334
	.long	2273161803
	.long	2278668160
	.long	2278931645
	.long	2279195138
	.long	2279458639
	.long	2280770724
	.long	2281034241
	.long	2281297765
	.long	2281561298
	.long	2303844935
	.long	2304108483
	.long	2304372039
	.long	2304635604
	.long	2305947752
	.long	2306211332
	.long	2306474920
	.long	2306738516
	.long	2312244999
	.long	2312508611
	.long	2312772231
	.long	2313035858
	.long	2314348070
	.long	2314611713
	.long	2314875364
	.long	2315139023
	.long	2671918531
	.long	2671920062
	.long	2672445889
	.long	2672447436
	.long	2674021854
	.long	2674023417
	.long	2674549275
	.long	2674550854
	.long	2680319608
	.long	2680321202
	.long	2680847092
	.long	2680848702
	.long	2682423184
	.long	2682424810
	.long	2682950732
	.long	2682952373
	.long	2705498407
	.long	2705500064
	.long	2706026018
	.long	2706027691
	.long	2707602236
	.long	2707603925
	.long	2708129910
	.long	2708131615
	.long	2713900495
	.long	2713902216
	.long	2714428232
	.long	2714429969
	.long	2716004577
	.long	2716006329
	.long	2716532377
	.long	2716534145
	.long	2805927025
	.long	2806190953
	.long	2806454888
	.long	2806718832
	.long	2808031359
	.long	2808295318
	.long	2808559286
	.long	2808823261
	.long	2814330124
	.long	2814594114
	.long	2814858113
	.long	2815122120
	.long	2816434710
	.long	2816698733
	.long	2816962763
	.long	2817226801
	.long	2839510943
	.long	2839774997
	.long	2840039059
	.long	2840303128
	.long	2841615782
	.long	2841879867
	.long	2842143960
	.long	2842408062
	.long	2847915051
	.long	2848179168
	.long	2848443292
	.long	2848707425
	.long	2850020142
	.long	2850284290
	.long	2850548446
	.long	2850812611
	.long	0
	.size	bias, 1028

	.type	prod12,%object
	.p2align	2, 0x0
prod12:
	.long	2097152
	.long	2129920
	.long	2162688
	.long	2196480
	.long	2228224
	.long	2263040
	.long	2297856
	.long	2333760
	.long	2359296
	.long	2396160
	.long	2433024
	.long	2471040
	.long	2506752
	.long	2545920
	.long	2585088
	.long	2625480
	.long	2621440
	.long	2662400
	.long	2703360
	.long	2745600
	.long	2785280
	.long	2828800
	.long	2872320
	.long	2917200
	.long	2949120
	.long	2995200
	.long	3041280
	.long	3088800
	.long	3133440
	.long	3182400
	.long	3231360
	.long	3281850
	.long	3145728
	.long	3194880
	.long	3244032
	.long	3294720
	.long	3342336
	.long	3394560
	.long	3446784
	.long	3500640
	.long	3538944
	.long	3594240
	.long	3649536
	.long	3706560
	.long	3760128
	.long	3818880
	.long	3877632
	.long	3938220
	.long	3932160
	.long	3993600
	.long	4055040
	.long	4118400
	.long	4177920
	.long	4243200
	.long	4308480
	.long	4375800
	.long	4423680
	.long	4492800
	.long	4561920
	.long	4633200
	.long	4700160
	.long	4773600
	.long	4847040
	.long	4922775
	.size	prod12, 256

	.section	".note.GNU-stack","",%progbits
