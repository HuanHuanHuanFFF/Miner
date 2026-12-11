	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	blk_exp
	.p2align	2
	.type	blk_exp,@function
blk_exp:
	slli	a1, a0, 1
	lui	a2, 780288
	srli	a1, a1, 1
	add	a2, a1, a2
	srli	a2, a2, 23
	li	a3, 502
	bltu	a3, a2, .LBB0_2
	li	a0, 0
	ret
.LBB0_2:
	srli	a1, a1, 23
	slli	a2, a0, 9
	lui	a3, 2048
	srai	a4, a0, 31
	srli	a0, a0, 31
	srli	a2, a2, 9
	or	a2, a2, a3
	andi	a3, a4, -3
	add	a0, a3, a0
	lui	a3, 12
	addi	a1, a1, -122
	addi	a3, a3, -1878
	sll	a1, a2, a1
	srli	a2, a1, 16
	mul	a2, a2, a3
	lui	a3, 685167
	slli	a1, a1, 3
	xor	a1, a1, a4
	add	a1, a0, a1
	lui	a5, 363409
	addi	a3, a3, 1028
	srli	a0, a2, 27
	xor	a0, a0, a4
	mul	a2, a0, a3
	add	a1, a1, a2
	addi	a2, a5, -1032
	bgeu	a2, a1, .LBB0_4
	li	a0, 1
	ret
.LBB0_4:
	srli	a2, a1, 29
	lui	a5, %hi(log1)
	addi	a5, a5, %lo(log1)
	slli	a3, a2, 2
	add	a5, a5, a3
	lw	a3, 4(a5)
	sltu	a4, a1, a3
	bgeu	a1, a3, .LBB0_6
	lw	a3, 0(a5)
.LBB0_6:
	sub	a1, a1, a3
	srli	a3, a1, 25
	lui	a7, %hi(log3)
	addi	a7, a7, %lo(log3)
	slli	a5, a3, 2
	add	a7, a7, a5
	lw	a6, 4(a7)
	xori	a4, a4, 1
	sltu	a5, a1, a6
	xori	a5, a5, 1
	bgeu	a1, a6, .LBB0_8
	lw	a6, 0(a7)
.LBB0_8:
	add	a2, a2, a4
	sub	a1, a1, a6
	lui	a6, %hi(bias)
	addi	a6, a6, %lo(bias)
	srli	a7, a1, 17
	slli	a4, a7, 2
	add	a6, a6, a4
	lw	a4, 4(a6)
	add	a3, a3, a5
	lui	a5, 32
	addi	a5, a5, -8
	srli	t0, a4, 15
	andi	t0, t0, -8
	and	a5, a1, a5
	add	a5, a5, t0
	srli	t0, a5, 17
	add	a5, a7, t0
	bnez	t0, .LBB0_10
	lw	a4, 0(a6)
.LBB0_10:
	slli	a4, a4, 14
	srli	a6, a1, 1
	slli	a3, a3, 2
	slli	a2, a2, 6
	mul	a5, a5, a6
	lui	a6, %hi(prod12)
	addi	a6, a6, %lo(prod12)
	srli	a4, a4, 14
	or	a2, a2, a3
	srli	a5, a5, 13
	sub	a3, a1, a4
	add	a2, a6, a2
	lw	a1, 0(a2)
	add	a3, a3, a5
	srli	a2, a3, 10
	andi	a3, a3, 1023
	srli	a4, a1, 6
	slli	a5, a1, 26
	mul	a6, a2, a4
	mul	a3, a3, a4
	srli	a5, a5, 22
	srli	a4, a6, 5
	mul	a2, a5, a2
	add	a2, a3, a2
	srli	a2, a2, 15
	add	a2, a2, a4
	andi	a3, a2, 255
	xori	a3, a3, 128
	li	a4, 192
	bgeu	a4, a3, .LBB0_12
	li	a0, 2
	ret
.LBB0_12:
	slli	a1, a1, 10
	add	a1, a2, a1
	slli	a2, a2, 24
	slli	a0, a0, 23
	srli	a2, a2, 31
	srli	a1, a1, 8
	or	a0, a0, a2
	lui	a2, 258048
	add	a1, a1, a2
	add	a0, a0, a1
	ret
.Lfunc_end0:
	.size	blk_exp, .Lfunc_end0-blk_exp

	.globl	blk_ideal
	.p2align	2
	.type	blk_ideal,@function
blk_ideal:
	slli	a2, a0, 1
	lui	a3, 780288
	srli	a2, a2, 1
	add	a3, a2, a3
	srli	a3, a3, 23
	li	a4, 502
	bltu	a4, a3, .LBB1_2
	li	a0, 0
	ret
.LBB1_2:
	srli	a2, a2, 23
	slli	a3, a0, 9
	lui	a4, 2048
	srai	a5, a0, 31
	srli	a0, a0, 31
	srli	a3, a3, 9
	or	a3, a3, a4
	andi	a4, a5, -3
	add	a0, a4, a0
	lui	a4, 12
	addi	a2, a2, -122
	addi	a4, a4, -1878
	sll	a2, a3, a2
	srli	a3, a2, 16
	mul	a3, a3, a4
	lui	a4, 685167
	slli	a2, a2, 3
	xor	a2, a2, a5
	add	a2, a0, a2
	lui	a6, 363409
	addi	a4, a4, 1028
	srli	a0, a3, 27
	xor	a0, a0, a5
	mul	a3, a0, a4
	add	a2, a2, a3
	addi	a3, a6, -1032
	bgeu	a3, a2, .LBB1_4
	li	a0, 1
	ret
.LBB1_4:
	srli	a2, a1, 8
	slli	a1, a1, 24
	slli	a0, a0, 23
	srli	a1, a1, 31
	add	a1, a1, a2
	lui	a2, 258048
	add	a1, a1, a2
	add	a0, a1, a0
	ret
.Lfunc_end1:
	.size	blk_ideal, .Lfunc_end1-blk_ideal

	.type	log1,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
log1:
	.word	0
	.word	479197128
	.word	870729690
	.word	1349926818
	.word	4294967295
	.size	log1, 20

	.type	log3,@object
	.p2align	2, 0x0
log3:
	.word	0
	.word	33294988
	.word	66081634
	.word	99376621
	.word	130190385
	.word	163485372
	.word	196272018
	.word	229567005
	.word	252937144
	.word	286232131
	.word	319018777
	.word	352313764
	.word	383127528
	.word	416422515
	.word	449209161
	.word	482504148
	.word	4294967295
	.size	log3, 68

	.type	bias,@object
	.p2align	2, 0x0
bias:
	.word	0
	.word	4
	.word	262160
	.word	524324
	.word	1835072
	.word	2097252
	.word	2359440
	.word	2621636
	.word	8126720
	.word	8388932
	.word	8651152
	.word	8913380
	.word	10224192
	.word	10486436
	.word	10748688
	.word	11010948
	.word	33293312
	.word	33555588
	.word	33817872
	.word	34080164
	.word	35391040
	.word	35653348
	.word	35915664
	.word	36177988
	.word	41683199
	.word	41945539
	.word	42207887
	.word	42470243
	.word	43781183
	.word	44043555
	.word	44305934
	.word	44568322
	.word	133959678
	.word	133959938
	.word	134484493
	.word	134484769
	.word	136057917
	.word	136058208
	.word	136582796
	.word	136583104
	.word	142350587
	.word	142350911
	.word	142875530
	.word	142875870
	.word	144449082
	.word	144449437
	.word	144974089
	.word	144974460
	.word	167519224
	.word	167519611
	.word	168044294
	.word	168044698
	.word	169617973
	.word	169618392
	.word	170143108
	.word	170143543
	.word	175911154
	.word	175911605
	.word	176436353
	.word	176436820
	.word	178010159
	.word	178010642
	.word	178535421
	.word	178535920
	.word	535314411
	.word	535577070
	.word	535839737
	.word	536102412
	.word	537413671
	.word	537676362
	.word	537939061
	.word	538201767
	.word	543707362
	.word	543970085
	.word	544232816
	.word	544495554
	.word	545806877
	.word	546069631
	.word	546332394
	.word	546595164
	.word	568878039
	.word	569140825
	.word	569403620
	.word	569666422
	.word	570977808
	.word	571240627
	.word	571503453
	.word	571766287
	.word	577272009
	.word	577534859
	.word	577797717
	.word	578060583
	.word	579372033
	.word	579634915
	.word	579897805
	.word	580160703
	.word	669552569
	.word	669553338
	.word	670078404
	.word	670079190
	.word	671652847
	.word	671653649
	.word	672178746
	.word	672179564
	.word	677947557
	.word	677948390
	.word	678473520
	.word	678474369
	.word	680048090
	.word	680048955
	.word	680574116
	.word	680574997
	.word	702858126
	.word	703121167
	.word	703384216
	.word	703647273
	.word	704958914
	.word	705221986
	.word	705485067
	.word	705748156
	.word	711254132
	.word	711517237
	.word	711780349
	.word	712043469
	.word	713355174
	.word	713618310
	.word	713881454
	.word	714144606
	.word	2136276822
	.word	2136539990
	.word	2136803166
	.word	2137066350
	.word	2138378118
	.word	2138641318
	.word	2138904525
	.word	2139167741
	.word	2144673845
	.word	2144937076
	.word	2145200315
	.word	2145463563
	.word	2146775394
	.word	2147038657
	.word	2147301928
	.word	2147565208
	.word	2169848591
	.word	2169849741
	.word	2170375188
	.word	2170376355
	.word	2171950394
	.word	2171951576
	.word	2172477055
	.word	2172478253
	.word	2178246628
	.word	2178247842
	.word	2178773352
	.word	2178774583
	.word	2180348685
	.word	2180349931
	.word	2180875473
	.word	2180876735
	.word	2270269109
	.word	2270532530
	.word	2270795960
	.word	2271059397
	.word	2272371419
	.word	2272634872
	.word	2272898334
	.word	2273161803
	.word	2278668160
	.word	2278931645
	.word	2279195138
	.word	2279458639
	.word	2280770724
	.word	2281034241
	.word	2281297765
	.word	2281561298
	.word	2303844935
	.word	2304108483
	.word	2304372039
	.word	2304635604
	.word	2305947752
	.word	2306211332
	.word	2306474920
	.word	2306738516
	.word	2312244999
	.word	2312508611
	.word	2312772231
	.word	2313035858
	.word	2314348070
	.word	2314611713
	.word	2314875364
	.word	2315139023
	.word	2671918531
	.word	2671920062
	.word	2672445889
	.word	2672447436
	.word	2674021854
	.word	2674023417
	.word	2674549275
	.word	2674550854
	.word	2680319608
	.word	2680321202
	.word	2680847092
	.word	2680848702
	.word	2682423184
	.word	2682424810
	.word	2682950732
	.word	2682952373
	.word	2705498407
	.word	2705500064
	.word	2706026018
	.word	2706027691
	.word	2707602236
	.word	2707603925
	.word	2708129910
	.word	2708131615
	.word	2713900495
	.word	2713902216
	.word	2714428232
	.word	2714429969
	.word	2716004577
	.word	2716006329
	.word	2716532377
	.word	2716534145
	.word	2805927025
	.word	2806190953
	.word	2806454888
	.word	2806718832
	.word	2808031359
	.word	2808295318
	.word	2808559286
	.word	2808823261
	.word	2814330124
	.word	2814594114
	.word	2814858113
	.word	2815122120
	.word	2816434710
	.word	2816698733
	.word	2816962763
	.word	2817226801
	.word	2839510943
	.word	2839774997
	.word	2840039059
	.word	2840303128
	.word	2841615782
	.word	2841879867
	.word	2842143960
	.word	2842408062
	.word	2847915051
	.word	2848179168
	.word	2848443292
	.word	2848707425
	.word	2850020142
	.word	2850284290
	.word	2850548446
	.word	2850812611
	.word	0
	.size	bias, 1028

	.type	prod12,@object
	.p2align	2, 0x0
prod12:
	.word	2097152
	.word	2129920
	.word	2162688
	.word	2196480
	.word	2228224
	.word	2263040
	.word	2297856
	.word	2333760
	.word	2359296
	.word	2396160
	.word	2433024
	.word	2471040
	.word	2506752
	.word	2545920
	.word	2585088
	.word	2625480
	.word	2621440
	.word	2662400
	.word	2703360
	.word	2745600
	.word	2785280
	.word	2828800
	.word	2872320
	.word	2917200
	.word	2949120
	.word	2995200
	.word	3041280
	.word	3088800
	.word	3133440
	.word	3182400
	.word	3231360
	.word	3281850
	.word	3145728
	.word	3194880
	.word	3244032
	.word	3294720
	.word	3342336
	.word	3394560
	.word	3446784
	.word	3500640
	.word	3538944
	.word	3594240
	.word	3649536
	.word	3706560
	.word	3760128
	.word	3818880
	.word	3877632
	.word	3938220
	.word	3932160
	.word	3993600
	.word	4055040
	.word	4118400
	.word	4177920
	.word	4243200
	.word	4308480
	.word	4375800
	.word	4423680
	.word	4492800
	.word	4561920
	.word	4633200
	.word	4700160
	.word	4773600
	.word	4847040
	.word	4922775
	.size	prod12, 256

	.section	".note.GNU-stack","",@progbits
