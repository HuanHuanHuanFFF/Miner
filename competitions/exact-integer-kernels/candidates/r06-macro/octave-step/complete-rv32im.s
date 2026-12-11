	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	probe
	.p2align	2
	.type	probe,@function
probe:
	slli	a1, a0, 1
	lui	a2, 788480
	srli	a1, a1, 1
	add	a1, a1, a2
	srli	a1, a1, 23
	li	a2, 4
	bltu	a2, a1, .LBB0_3
	slli	a2, a0, 9
	lui	a3, 2048
	srai	a0, a0, 31
	lui	a4, 12
	lui	a5, 8192
	lui	a6, 1047156
	li	a7, 1047
	lui	t0, 16
	srli	a2, a2, 9
	or	a2, a2, a3
	lui	a3, 1048568
	addi	a4, a4, -1878
	sll	a2, a2, a1
	srli	a1, a2, 12
	mul	a1, a1, a4
	lui	a4, %hi(bank)
	addi	a4, a4, %lo(bank)
	add	a1, a1, a5
	li	a5, 7
	addi	a6, a6, 1780
	and	t0, a0, t0
	add	t0, t0, a3
	srli	a1, a1, 26
	mul	a6, a1, a6
	xor	a1, a1, a0
	sub	a1, a1, a0
	add	a2, a6, a2
	xor	a0, a2, a0
	mul	a2, a1, a7
	add	a2, t0, a2
	srai	a6, a0, 15
	slli	a7, a0, 16
	slli	a6, a6, 2
	andi	a0, a6, -8
	add	a4, a4, a0
	lw	a0, 360(a4)
	lw	a4, 364(a4)
	srli	a6, a7, 16
	add	a3, a6, a3
	slli	a6, a0, 16
	andi	a7, a4, 255
	srai	a6, a6, 16
	mul	t0, a6, a3
	mul	a2, a6, a2
	srai	a6, t0, 16
	srai	a2, a2, 8
	add	a4, t0, a4
	add	a6, a6, a7
	mul	a3, a6, a3
	add	a2, a3, a2
	srai	a2, a2, 8
	add	a2, a4, a2
	slli	a5, a5, 11
	and	a5, a2, a5
	beqz	a5, .LBB0_3
	slli	a1, a1, 23
	add	a0, a0, a1
	srli	a2, a2, 14
	add	a0, a0, a2
	ret
.LBB0_3:
	li	a0, 0
	ret
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe

	.type	bank,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
bank:
	.word	1060264553
	.word	2652479859
	.word	1060395806
	.word	2024828667
	.word	1060461525
	.word	2482829808
	.word	1060592782
	.word	1879093588
	.word	1060658504
	.word	2361214506
	.word	1060789763
	.word	1781803638
	.word	1060855488
	.word	2288424505
	.word	1060986750
	.word	1733706360
	.word	1061052478
	.word	2265214004
	.word	1061183743
	.word	1735578225
	.word	1061249474
	.word	2292365107
	.word	1061380742
	.word	1788207227
	.word	1061446476
	.word	2370672462
	.word	1061577747
	.word	1892394670
	.word	1061643484
	.word	2500943262
	.word	1061774759
	.word	2048937505
	.word	1061840499
	.word	2683981115
	.word	1061971776
	.word	2258694895
	.word	1062103056
	.word	1846893120
	.word	1062168801
	.word	2522456625
	.word	1062300083
	.word	2138008774
	.word	1062431368
	.word	1767366401
	.word	1062497117
	.word	2484429287
	.word	1062628405
	.word	2141773946
	.word	1062759694
	.word	1813285310
	.word	1062825449
	.word	2572800438
	.word	1062956742
	.word	2272947302
	.word	1063088036
	.word	1987597265
	.word	1063219332
	.word	1716848122
	.word	1063285094
	.word	2534556134
	.word	1063416394
	.word	2293353367
	.word	1063547696
	.word	2067098385
	.word	1063678999
	.word	1855924825
	.word	1063810304
	.word	1659934832
	.word	1063876075
	.word	2552989788
	.word	1064007384
	.word	2387725855
	.word	1064138694
	.word	2238022845
	.word	1064270007
	.word	2103970107
	.word	1064401321
	.word	1985723547
	.word	1064532637
	.word	1883390691
	.word	1064663956
	.word	1797080596
	.word	1064795276
	.word	1726951476
	.word	1064926598
	.word	1673114694
	.word	1065057922
	.word	1635697743
	.word	1065189248
	.word	1614829905
	.word	1065238592
	.word	2415937833
	.word	1065304257
	.word	2422248746
	.word	1065369923
	.word	2437030446
	.word	1065435590
	.word	2460350263
	.word	1065501258
	.word	2492274504
	.word	1065566927
	.word	2532871521
	.word	1065632597
	.word	2582208902
	.word	1065698268
	.word	2640355512
	.word	1065829476
	.word	1633638905
	.word	1065895150
	.word	1709595725
	.word	1065960824
	.word	1794587827
	.word	1066026500
	.word	1888652848
	.word	1066092176
	.word	1991894981
	.word	1066157854
	.word	2104353652
	.word	1066223533
	.word	2226117439
	.word	1066289213
	.word	2357259818
	.word	1066354894
	.word	2497854517
	.word	1066420576
	.word	2647975267
	.word	1066551795
	.word	1733955767
	.word	1066617480
	.word	1903338291
	.word	1066683165
	.word	2082489817
	.word	1066748852
	.word	2271454379
	.word	1066814540
	.word	2470325420
	.word	1066880229
	.word	2679181022
	.word	1067011456
	.word	1824341060
	.word	1067077147
	.word	2053401312
	.word	1067142840
	.word	2292666549
	.word	1067208534
	.word	2542233540
	.word	1067339766
	.word	1728425233
	.word	1067405462
	.word	1998839453
	.word	1067471160
	.word	2279783788
	.word	1067536859
	.word	2571357568
	.word	1067668095
	.word	1799902427
	.word	1067733797
	.word	2112969600
	.word	1067799500
	.word	2436918642
	.word	1067930740
	.word	1698092978
	.word	1067996446
	.word	2044046405
	.word	1068062153
	.word	2401140268
	.word	1068193397
	.word	1695719787
	.word	1068259107
	.word	2075340803
	.word	1068324817
	.word	2466383096
	.word	1068456066
	.word	1795145036
	.word	1068521780
	.word	2209233666
	.word	1068587495
	.word	2634998045
	.word	1068718747
	.word	1998787743
	.size	bank, 720

	.section	".note.GNU-stack","",@progbits
