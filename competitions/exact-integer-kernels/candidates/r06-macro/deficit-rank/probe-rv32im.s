	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	dr_sigmoid
	.p2align	2
	.type	dr_sigmoid,@function
dr_sigmoid:
	slli	a1, a0, 1
	srli	a1, a1, 1
	lui	a2, 788224
	add	a1, a1, a2
	srli	a2, a1, 20
	bnez	a2, .LBB0_4
	srli	a2, a0, 30
	srli	a1, a1, 10
	lui	a3, %hi(a32)
	addi	a3, a3, %lo(a32)
	li	a4, 1
	andi	a2, a2, 2
	andi	a1, a1, -4
	add	a1, a3, a1
	lw	a3, 0(a1)
	xori	a1, a2, 7
	sll	a4, a4, a1
	srli	a2, a4, 1
	srli	a5, a3, 13
	add	a2, a2, a3
	srli	a3, a3, 9
	mul	a5, a5, a5
	srli	a5, a5, 14
	sub	a3, a3, a5
	slli	a5, a0, 20
	srli	a5, a5, 20
	addi	a5, a5, -2048
	mul	a3, a3, a5
	addi	a5, a4, -1
	srai	a3, a3, 14
	sub	a2, a2, a3
	addi	a2, a2, -3
	and	a5, a2, a5
	addi	a4, a4, -11
	bgeu	a5, a4, .LBB0_6
	srl	a1, a2, a1
	bltz	a0, .LBB0_7
	lui	a0, 260096
	sub	a0, a0, a1
	ret
.LBB0_4:
	lui	a1, 781312
	add	a1, a0, a1
	srli	a2, a1, 22
	bnez	a2, .LBB0_6
	srli	a1, a1, 13
	lui	a2, %hi(a16)
	addi	a2, a2, %lo(a16)
	slli	a0, a0, 18
	andi	a1, a1, -2
	add	a1, a2, a1
	lui	a2, 65
	srli	a0, a0, 20
	lhu	a1, 0(a1)
	addi	a2, a2, -2048
	sub	a2, a2, a0
	lui	a0, 4032
	mul	a1, a2, a1
	lui	a2, 8064
	add	a0, a1, a0
	and	a1, a0, a2
	xor	a1, a1, a2
	lui	a2, 260096
	srli	a0, a0, 25
	seqz	a1, a1
	sub	a2, a2, a0
	addi	a0, a1, -1
	and	a0, a0, a2
	ret
.LBB0_6:
	li	a0, 0
	ret
.LBB0_7:
	lui	a0, 251904
	add	a0, a1, a0
	ret
.Lfunc_end0:
	.size	dr_sigmoid, .Lfunc_end0-dr_sigmoid

	.globl	dr_tanh
	.p2align	2
	.type	dr_tanh,@function
dr_tanh:
	slli	a2, a0, 1
	lui	a1, 524288
	srli	a2, a2, 1
	lui	a3, 790272
	add	a3, a2, a3
	srli	a4, a3, 20
	and	a1, a0, a1
	bnez	a4, .LBB1_3
	srli	a3, a3, 10
	lui	a2, %hi(a32)
	addi	a2, a2, %lo(a32)
	andi	a3, a3, -4
	add	a2, a2, a3
	lw	a2, 0(a2)
	slli	a0, a0, 20
	srli	a0, a0, 20
	addi	a0, a0, -2048
	srli	a3, a2, 13
	srli	a4, a2, 9
	mul	a3, a3, a3
	srli	a3, a3, 14
	sub	a4, a4, a3
	mul	a0, a4, a0
	srai	a0, a0, 14
	sub	a0, a2, a0
	addi	a0, a0, 29
	andi	a2, a0, 63
	li	a3, 52
	bltu	a3, a2, .LBB1_5
	srli	a0, a0, 6
	lui	a2, 260096
	add	a1, a1, a2
	sub	a0, a1, a0
	ret
.LBB1_3:
	lui	a3, 783360
	add	a2, a2, a3
	srli	a3, a2, 22
	bnez	a3, .LBB1_5
	srli	a2, a2, 13
	lui	a3, 260096
	add	a1, a1, a3
	lui	a3, %hi(a16)
	addi	a3, a3, %lo(a16)
	slli	a0, a0, 18
	andi	a2, a2, -2
	add	a2, a3, a2
	lui	a3, 65
	srli	a0, a0, 20
	lhu	a2, 0(a2)
	addi	a3, a3, -2048
	sub	a3, a3, a0
	lui	a0, 1984
	mul	a2, a3, a2
	lui	a3, 3968
	add	a0, a2, a0
	and	a2, a0, a3
	srli	a0, a0, 24
	xor	a2, a2, a3
	seqz	a2, a2
	sub	a1, a1, a0
	addi	a0, a2, -1
	and	a0, a0, a1
	ret
.LBB1_5:
	li	a0, 0
	ret
.Lfunc_end1:
	.size	dr_tanh, .Lfunc_end1-dr_tanh

	.globl	dr_sigmoid_hi
	.p2align	2
	.type	dr_sigmoid_hi,@function
dr_sigmoid_hi:
	lui	a1, 781312
	add	a1, a0, a1
	srli	a2, a1, 22
	bnez	a2, .LBB2_2
	srli	a1, a1, 13
	lui	a2, %hi(a16)
	addi	a2, a2, %lo(a16)
	slli	a0, a0, 18
	andi	a1, a1, -2
	add	a1, a2, a1
	lui	a2, 65
	srli	a0, a0, 20
	lhu	a1, 0(a1)
	addi	a2, a2, -2048
	sub	a2, a2, a0
	lui	a0, 4032
	mul	a1, a2, a1
	lui	a2, 8064
	add	a0, a1, a0
	and	a1, a0, a2
	xor	a1, a1, a2
	lui	a2, 260096
	srli	a0, a0, 25
	seqz	a1, a1
	sub	a2, a2, a0
	addi	a0, a1, -1
	and	a0, a0, a2
	ret
.LBB2_2:
	li	a0, 0
	ret
.Lfunc_end2:
	.size	dr_sigmoid_hi, .Lfunc_end2-dr_sigmoid_hi

	.globl	dr_tanh_hi
	.p2align	2
	.type	dr_tanh_hi,@function
dr_tanh_hi:
	slli	a1, a0, 1
	srli	a1, a1, 1
	lui	a2, 783360
	add	a1, a1, a2
	srli	a2, a1, 22
	bnez	a2, .LBB3_2
	lui	a2, 524288
	srli	a1, a1, 13
	lui	a3, %hi(a16)
	addi	a3, a3, %lo(a16)
	and	a2, a0, a2
	slli	a0, a0, 18
	andi	a1, a1, -2
	add	a1, a3, a1
	lui	a3, 65
	srli	a0, a0, 20
	addi	a3, a3, -2048
	sub	a3, a3, a0
	lhu	a0, 0(a1)
	lui	a1, 260096
	add	a1, a2, a1
	lui	a2, 1984
	mul	a0, a3, a0
	lui	a3, 3968
	add	a0, a0, a2
	and	a2, a0, a3
	srli	a0, a0, 24
	xor	a2, a2, a3
	seqz	a2, a2
	sub	a1, a1, a0
	addi	a0, a2, -1
	and	a0, a0, a1
	ret
.LBB3_2:
	li	a0, 0
	ret
.Lfunc_end3:
	.size	dr_tanh_hi, .Lfunc_end3-dr_tanh_hi

	.type	a32,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
a32:
	.word	526219061
	.word	526025104
	.word	525831195
	.word	525637334
	.word	525443521
	.word	525249757
	.word	525056041
	.word	524862373
	.word	524668754
	.word	524475183
	.word	524281660
	.word	524088186
	.word	523894760
	.word	523701383
	.word	523508054
	.word	523314773
	.word	523121540
	.word	522928356
	.word	522735221
	.word	522542133
	.word	522349095
	.word	522156104
	.word	521963162
	.word	521770268
	.word	521577423
	.word	521384626
	.word	521191878
	.word	520999178
	.word	520806526
	.word	520613923
	.word	520421368
	.word	520228862
	.word	520036404
	.word	519843995
	.word	519651634
	.word	519459322
	.word	519267058
	.word	519074842
	.word	518882675
	.word	518690557
	.word	518498487
	.word	518306465
	.word	518114492
	.word	517922567
	.word	517730691
	.word	517538864
	.word	517347085
	.word	517155354
	.word	516963672
	.word	516772039
	.word	516580454
	.word	516388918
	.word	516197430
	.word	516005990
	.word	515814600
	.word	515623257
	.word	515431964
	.word	515240719
	.word	515049522
	.word	514858374
	.word	514667275
	.word	514476224
	.word	514285222
	.word	514094268
	.word	513903363
	.word	513712507
	.word	513521699
	.word	513330940
	.word	513140229
	.word	512949567
	.word	512758953
	.word	512568389
	.word	512377873
	.word	512187405
	.word	511996986
	.word	511806616
	.word	511616294
	.word	511426021
	.word	511235797
	.word	511045621
	.word	510855494
	.word	510665416
	.word	510475386
	.word	510285405
	.word	510095473
	.word	509905589
	.word	509715754
	.word	509525968
	.word	509336230
	.word	509146541
	.word	508956901
	.word	508767309
	.word	508577767
	.word	508388272
	.word	508198827
	.word	508009430
	.word	507820082
	.word	507630783
	.word	507441533
	.word	507252331
	.word	507063178
	.word	506874073
	.word	506685018
	.word	506496011
	.word	506307053
	.word	506118143
	.word	505929283
	.word	505740471
	.word	505551708
	.word	505362994
	.word	505174328
	.word	504985711
	.word	504797143
	.word	504608624
	.word	504420154
	.word	504231732
	.word	504043359
	.word	503855035
	.word	503666760
	.word	503478534
	.word	503290356
	.word	503102227
	.word	502914147
	.word	502726116
	.word	502538134
	.word	502350200
	.word	502162315
	.word	501974480
	.word	501786692
	.word	501598954
	.word	501411265
	.word	501223624
	.word	501036033
	.word	500848490
	.word	500660996
	.word	500473551
	.word	500286154
	.word	500098807
	.word	499911508
	.word	499724259
	.word	499537058
	.word	499349906
	.word	499162803
	.word	498975749
	.word	498788743
	.word	498601787
	.word	498414880
	.word	498228021
	.word	498041211
	.word	497854450
	.word	497667738
	.word	497481075
	.word	497294461
	.word	497107896
	.word	496921380
	.word	496734913
	.word	496548494
	.word	496362125
	.word	496175804
	.word	495989532
	.word	495803310
	.word	495617136
	.word	495431011
	.word	495244935
	.word	495058908
	.word	494872930
	.word	494687001
	.word	494501121
	.word	494315290
	.word	494129508
	.word	493943774
	.word	493758090
	.word	493572455
	.word	493386868
	.word	493201331
	.word	493015843
	.word	492830403
	.word	492645013
	.word	492459671
	.word	492274379
	.word	492089136
	.word	491903941
	.word	491718796
	.word	491533699
	.word	491348652
	.word	491163653
	.word	490978704
	.word	490793803
	.word	490608952
	.word	490424149
	.word	490239396
	.word	490054691
	.word	489870036
	.word	489685430
	.word	489500872
	.word	489316364
	.word	489131905
	.word	488947494
	.word	488763133
	.word	488578821
	.word	488394558
	.word	488210344
	.word	488026179
	.word	487842063
	.word	487657996
	.word	487473978
	.word	487290009
	.word	487106089
	.word	486922218
	.word	486738397
	.word	486554624
	.word	486370900
	.word	486187226
	.word	486003600
	.word	485820024
	.word	485636497
	.word	485453019
	.word	485269589
	.word	485086209
	.word	484902878
	.word	484719597
	.word	484536364
	.word	484353180
	.word	484170045
	.word	483986960
	.word	483803923
	.word	483620936
	.word	483437998
	.word	483255109
	.word	483072269
	.word	482889478
	.word	482706736
	.word	482524043
	.word	482341400
	.word	482158805
	.word	481976260
	.word	481793764
	.word	481611316
	.word	481428918
	.word	481246569
	.word	481064270
	.word	480882019
	.word	480699818
	.word	480517665
	.word	480335562
	.word	480153508
	.word	479971503
	.word	479789547
	.word	479607640
	.word	479425783
	.word	479243974
	.word	479062215
	.word	478880505
	.word	478698844
	.word	478517232
	.word	478335669
	.size	a32, 1024

	.type	a16,@object
	.p2align	1, 0x0
a16:
	.half	13092
	.half	12889
	.half	12689
	.half	12492
	.half	12299
	.half	12108
	.half	11920
	.half	11735
	.half	11554
	.half	11374
	.half	11198
	.half	11024
	.half	10854
	.half	10685
	.half	10520
	.half	10357
	.half	10196
	.half	10038
	.half	9882
	.half	9729
	.half	9578
	.half	9430
	.half	9284
	.half	9140
	.half	8998
	.half	8858
	.half	8721
	.half	8586
	.half	8453
	.half	8322
	.half	8193
	.half	8066
	.half	7941
	.half	7818
	.half	7696
	.half	7577
	.half	7460
	.half	7344
	.half	7230
	.half	7118
	.half	7008
	.half	6899
	.half	6792
	.half	6687
	.half	6583
	.half	6481
	.half	6380
	.half	6282
	.half	6184
	.half	6088
	.half	5994
	.half	5901
	.half	5809
	.half	5719
	.half	5631
	.half	5543
	.half	5458
	.half	5373
	.half	5290
	.half	5208
	.half	5127
	.half	5047
	.half	4969
	.half	4892
	.half	4816
	.half	4742
	.half	4668
	.half	4596
	.half	4524
	.half	4454
	.half	4385
	.half	4317
	.half	4250
	.half	4184
	.half	4120
	.half	4056
	.half	3993
	.half	3931
	.half	3870
	.half	3810
	.half	3751
	.half	3693
	.half	3635
	.half	3579
	.half	3524
	.half	3469
	.half	3415
	.half	3362
	.half	3310
	.half	3259
	.half	3208
	.half	3159
	.half	3110
	.half	3061
	.half	3014
	.half	2967
	.half	2921
	.half	2876
	.half	2831
	.half	2787
	.half	2744
	.half	2702
	.half	2660
	.half	2619
	.half	2578
	.half	2538
	.half	2499
	.half	2460
	.half	2422
	.half	2384
	.half	2347
	.half	2311
	.half	2275
	.half	2240
	.half	2205
	.half	2171
	.half	2137
	.half	2104
	.half	2071
	.half	2039
	.half	2008
	.half	1977
	.half	1946
	.half	1916
	.half	1886
	.half	1857
	.half	1828
	.half	1800
	.half	1772
	.half	1744
	.half	1717
	.half	1691
	.half	1664
	.half	1639
	.half	1613
	.half	1588
	.half	1564
	.half	1539
	.half	1515
	.half	1492
	.half	1469
	.half	1446
	.half	1424
	.half	1402
	.half	1380
	.half	1358
	.half	1337
	.half	1317
	.half	1296
	.half	1276
	.half	1256
	.half	1237
	.half	1218
	.half	1199
	.half	1180
	.half	1162
	.half	1144
	.half	1126
	.half	1109
	.half	1092
	.half	1075
	.half	1058
	.half	1042
	.half	1025
	.half	1010
	.half	994
	.half	978
	.half	963
	.half	948
	.half	934
	.half	919
	.half	905
	.half	891
	.half	877
	.half	864
	.half	850
	.half	837
	.half	824
	.half	811
	.half	799
	.half	786
	.half	774
	.half	762
	.half	750
	.half	739
	.half	727
	.half	716
	.half	705
	.half	694
	.half	683
	.half	672
	.half	662
	.half	652
	.half	642
	.half	632
	.half	622
	.half	612
	.half	603
	.half	593
	.half	584
	.half	575
	.half	566
	.half	558
	.half	549
	.half	540
	.half	532
	.half	524
	.half	516
	.half	508
	.half	500
	.half	492
	.half	484
	.half	477
	.half	469
	.half	462
	.half	455
	.half	448
	.half	441
	.half	434
	.half	427
	.half	421
	.half	414
	.half	408
	.half	402
	.half	395
	.half	389
	.half	383
	.half	377
	.half	371
	.half	366
	.half	360
	.half	354
	.half	349
	.half	343
	.half	338
	.half	333
	.half	328
	.half	323
	.half	318
	.half	313
	.half	308
	.half	303
	.half	298
	.half	294
	.half	289
	.half	285
	.half	280
	.half	276
	.half	272
	.half	268
	.half	263
	.half	259
	.half	255
	.half	251
	.half	247
	.half	244
	.size	a16, 512

	.section	".note.GNU-stack","",@progbits
