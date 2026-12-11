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
	sub	sp, #12
	mov	r1, r0
	movs	r7, #1
	lsls	r0, r7, #31
	mov	r2, r1
	bics	r2, r0
	ldr	r0, .LCPI0_0
	adds	r0, r2, r0
	lsrs	r4, r0, #23
	movs	r0, #0
	cmp	r4, #4
	bhi	.LBB0_3
	str	r0, [sp, #8]
	ldr	r2, .LCPI0_1
	mov	r3, r1
	ands	r3, r2
	adds	r2, r3, r2
	adds	r2, r2, #1
	lsls	r2, r4
	lsrs	r0, r2, #12
	ldr	r3, .LCPI0_2
	muls	r3, r0, r3
	lsls	r0, r7, #25
	adds	r0, r3, r0
	lsrs	r3, r0, #26
	ldr	r0, .LCPI0_3
	muls	r0, r3, r0
	adds	r0, r0, r2
	asrs	r5, r1, #31
	eors	r0, r5
	uxth	r1, r0
	ldr	r2, .LCPI0_4
	adds	r4, r1, r2
	asrs	r0, r0, #16
	lsls	r0, r0, #3
	ldr	r1, .LCPI0_5
	adds	r1, r1, r0
	movs	r0, #45
	lsls	r0, r0, #3
	ldr	r0, [r1, r0]
	str	r0, [sp]
	sxth	r0, r0
	str	r0, [sp, #4]
	mov	r6, r4
	muls	r6, r0, r6
	asrs	r2, r6, #16
	movs	r0, #91
	lsls	r0, r0, #2
	ldr	r1, [r1, r0]
	uxtb	r0, r1
	adds	r2, r2, r0
	muls	r2, r4, r2
	lsls	r0, r7, #16
	ands	r0, r5
	eors	r3, r5
	subs	r3, r3, r5
	ldr	r4, .LCPI0_6
	muls	r4, r3, r4
	adds	r0, r0, r4
	ldr	r4, .LCPI0_4
	adds	r0, r0, r4
	ldr	r4, [sp, #4]
	muls	r0, r4, r0
	asrs	r0, r0, #8
	adds	r2, r2, r0
	ldr	r0, [sp, #8]
	asrs	r2, r2, #8
	adds	r1, r6, r1
	adds	r2, r1, r2
	lsls	r1, r2, #18
	lsrs	r1, r1, #29
	beq	.LBB0_3
	lsls	r1, r3, #23
	ldr	r0, [sp]
	adds	r1, r0, r1
	lsrs	r0, r2, #14
	adds	r0, r1, r0
.LBB0_3:
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	3229614080
.LCPI0_1:
	.long	8388607
.LCPI0_2:
	.long	47274
.LCPI0_3:
	.long	4289152756
.LCPI0_4:
	.long	4294934528
.LCPI0_5:
	.long	bank
.LCPI0_6:
	.long	1047
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe
	.cantunwind
	.fnend

	.type	bank,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
bank:
	.long	1060264553
	.long	2652479859
	.long	1060395806
	.long	2024828667
	.long	1060461525
	.long	2482829808
	.long	1060592782
	.long	1879093588
	.long	1060658504
	.long	2361214506
	.long	1060789763
	.long	1781803638
	.long	1060855488
	.long	2288424505
	.long	1060986750
	.long	1733706360
	.long	1061052478
	.long	2265214004
	.long	1061183743
	.long	1735578225
	.long	1061249474
	.long	2292365107
	.long	1061380742
	.long	1788207227
	.long	1061446476
	.long	2370672462
	.long	1061577747
	.long	1892394670
	.long	1061643484
	.long	2500943262
	.long	1061774759
	.long	2048937505
	.long	1061840499
	.long	2683981115
	.long	1061971776
	.long	2258694895
	.long	1062103056
	.long	1846893120
	.long	1062168801
	.long	2522456625
	.long	1062300083
	.long	2138008774
	.long	1062431368
	.long	1767366401
	.long	1062497117
	.long	2484429287
	.long	1062628405
	.long	2141773946
	.long	1062759694
	.long	1813285310
	.long	1062825449
	.long	2572800438
	.long	1062956742
	.long	2272947302
	.long	1063088036
	.long	1987597265
	.long	1063219332
	.long	1716848122
	.long	1063285094
	.long	2534556134
	.long	1063416394
	.long	2293353367
	.long	1063547696
	.long	2067098385
	.long	1063678999
	.long	1855924825
	.long	1063810304
	.long	1659934832
	.long	1063876075
	.long	2552989788
	.long	1064007384
	.long	2387725855
	.long	1064138694
	.long	2238022845
	.long	1064270007
	.long	2103970107
	.long	1064401321
	.long	1985723547
	.long	1064532637
	.long	1883390691
	.long	1064663956
	.long	1797080596
	.long	1064795276
	.long	1726951476
	.long	1064926598
	.long	1673114694
	.long	1065057922
	.long	1635697743
	.long	1065189248
	.long	1614829905
	.long	1065238592
	.long	2415937833
	.long	1065304257
	.long	2422248746
	.long	1065369923
	.long	2437030446
	.long	1065435590
	.long	2460350263
	.long	1065501258
	.long	2492274504
	.long	1065566927
	.long	2532871521
	.long	1065632597
	.long	2582208902
	.long	1065698268
	.long	2640355512
	.long	1065829476
	.long	1633638905
	.long	1065895150
	.long	1709595725
	.long	1065960824
	.long	1794587827
	.long	1066026500
	.long	1888652848
	.long	1066092176
	.long	1991894981
	.long	1066157854
	.long	2104353652
	.long	1066223533
	.long	2226117439
	.long	1066289213
	.long	2357259818
	.long	1066354894
	.long	2497854517
	.long	1066420576
	.long	2647975267
	.long	1066551795
	.long	1733955767
	.long	1066617480
	.long	1903338291
	.long	1066683165
	.long	2082489817
	.long	1066748852
	.long	2271454379
	.long	1066814540
	.long	2470325420
	.long	1066880229
	.long	2679181022
	.long	1067011456
	.long	1824341060
	.long	1067077147
	.long	2053401312
	.long	1067142840
	.long	2292666549
	.long	1067208534
	.long	2542233540
	.long	1067339766
	.long	1728425233
	.long	1067405462
	.long	1998839453
	.long	1067471160
	.long	2279783788
	.long	1067536859
	.long	2571357568
	.long	1067668095
	.long	1799902427
	.long	1067733797
	.long	2112969600
	.long	1067799500
	.long	2436918642
	.long	1067930740
	.long	1698092978
	.long	1067996446
	.long	2044046405
	.long	1068062153
	.long	2401140268
	.long	1068193397
	.long	1695719787
	.long	1068259107
	.long	2075340803
	.long	1068324817
	.long	2466383096
	.long	1068456066
	.long	1795145036
	.long	1068521780
	.long	2209233666
	.long	1068587495
	.long	2634998045
	.long	1068718747
	.long	1998787743
	.size	bank, 720

	.section	".note.GNU-stack","",%progbits
