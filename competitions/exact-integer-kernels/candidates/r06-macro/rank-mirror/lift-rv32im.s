	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	probe
	.p2align	2
	.type	probe,@function
probe:
	lui	a1, 264192
	add	a1, a0, a1
	srli	a2, a1, 23
	bnez	a2, .LBB0_4
	srli	a1, a1, 14
	andi	a1, a1, -4
	lui	a2, %hi(bank)
	addi	a2, a2, %lo(bank)
	add	a1, a2, a1
	lw	a1, 0(a1)
	beqz	a1, .LBB0_4
	slli	a0, a0, 16
	lui	a2, 1048568
	srli	a3, a1, 17
	lui	a4, 4
	or	a3, a3, a4
	slli	a4, a1, 15
	srli	a0, a0, 16
	srli	a4, a4, 8
	add	a0, a0, a2
	slli	a2, a3, 5
	mul	a3, a3, a0
	add	a2, a2, a4
	sub	a2, a2, a3
	srai	a2, a2, 16
	mul	a0, a2, a0
	srai	a0, a0, 8
	add	a0, a0, a3
	srai	a0, a0, 6
	sub	a0, a1, a0
	andi	a1, a0, 224
	beqz	a1, .LBB0_4
	srli	a0, a0, 8
	lui	a1, 253952
	or	a0, a0, a1
	ret
.LBB0_4:
	li	a0, 0
	ret
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe

	.type	bank,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
bank:
	.word	3147740574
	.word	3123244663
	.word	3098939382
	.word	3074823245
	.word	3050894782
	.word	3027152532
	.word	3003595045
	.word	2980220884
	.word	2957028622
	.word	2934016844
	.word	2911184145
	.word	2888529131
	.word	2866050420
	.word	2843746640
	.word	2821616429
	.word	2799658437
	.word	2777871323
	.word	2756253758
	.word	2734804423
	.word	2713522007
	.word	2692405212
	.word	2671452750
	.word	2650663341
	.word	2630035716
	.word	2609568617
	.word	2589260794
	.word	2569111007
	.word	2549118028
	.word	2529280635
	.word	2509597618
	.word	2490067776
	.word	2470689916
	.word	2451462856
	.word	2432385421
	.word	2413456449
	.word	2394674783
	.word	2376039277
	.word	2357548794
	.word	2339202205
	.word	2320998390
	.word	2302936238
	.word	2285014647
	.word	2267232523
	.word	2249588781
	.word	2232082343
	.word	2214712142
	.word	2197477116
	.word	2180376215
	.word	2163408394
	.word	0
	.word	2112251923
	.word	2079102399
	.word	2046210847
	.word	2013575258
	.word	1981193642
	.word	1949064022
	.word	1917184436
	.word	1885552939
	.word	1854167601
	.word	1823026505
	.word	1792127751
	.word	1761469453
	.word	1731049739
	.word	1700866754
	.word	1670918655
	.word	1641203614
	.word	1611719816
	.word	1582465464
	.word	1553438771
	.word	1524637965
	.word	1496061289
	.word	1467706999
	.word	1439573363
	.word	1411658665
	.word	1383961201
	.word	1356479280
	.word	1329211226
	.word	1302155373
	.word	1275310070
	.word	1248673679
	.word	1222244574
	.word	1196021142
	.word	1170001782
	.word	1144184907
	.word	1118568940
	.word	1093152319
	.word	1067933491
	.word	1042910917
	.word	1018083071
	.word	993448436
	.word	969005510
	.word	944752800
	.word	920688826
	.word	896812120
	.word	873121223
	.word	849614691
	.word	826291087
	.word	803148990
	.word	780186986
	.word	757403673
	.word	734797662
	.word	712367572
	.word	690112034
	.word	668029691
	.word	646119193
	.word	624379204
	.word	602808398
	.word	581405456
	.word	560169074
	.word	539097954
	.word	518190812
	.word	497446369
	.word	476863362
	.word	456440533
	.word	436176635
	.word	416070432
	.word	396120697
	.word	376326212
	.word	356685769
	.word	337198169
	.word	317862223
	.word	298676751
	.word	279640580
	.word	260752551
	.word	242011509
	.word	223416312
	.word	204965823
	.word	186658917
	.size	bank, 512

	.section	".note.GNU-stack","",@progbits
