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
	push	{r4, r5, r6, lr}
	mov	r1, r0
	movs	r0, #129
	lsls	r0, r0, #23
	adds	r2, r1, r0
	movs	r0, #0
	lsrs	r3, r2, #23
	bne	.LBB0_4
	lsrs	r2, r2, #16
	lsls	r2, r2, #2
	ldr	r3, .LCPI0_0
	ldr	r2, [r3, r2]
	cmp	r2, #0
	beq	.LBB0_4
	uxth	r1, r1
	ldr	r3, .LCPI0_1
	adds	r1, r1, r3
	mov	r3, r1
	adds	r3, #32
	muls	r1, r3, r1
	asrs	r1, r1, #15
	lsls	r3, r3, #9
	subs	r1, r1, r3
	uxth	r3, r1
	movs	r4, #1
	lsls	r4, r4, #15
	lsrs	r5, r2, #16
	orrs	r5, r4
	mov	r4, r3
	muls	r4, r5, r4
	uxth	r6, r2
	muls	r3, r6, r3
	lsrs	r3, r3, #16
	adds	r3, r4, r3
	lsrs	r4, r3, #16
	asrs	r1, r1, #16
	muls	r5, r1, r5
	adds	r2, r5, r2
	adds	r2, r2, r4
	uxth	r3, r3
	muls	r1, r6, r1
	adds	r1, r3, r1
	asrs	r1, r1, #16
	adds	r1, r2, r1
	lsls	r2, r1, #24
	lsrs	r2, r2, #29
	beq	.LBB0_4
	movs	r0, #31
	lsls	r0, r0, #25
	lsrs	r1, r1, #8
	adds	r0, r1, r0
.LBB0_4:
	pop	{r4, r5, r6, pc}
	.p2align	2
.LCPI0_0:
	.long	bank
.LCPI0_1:
	.long	4294934496
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe
	.cantunwind
	.fnend

	.type	bank,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
bank:
	.long	3147740574
	.long	3123244663
	.long	3098939382
	.long	3074823245
	.long	3050894782
	.long	3027152532
	.long	3003595045
	.long	2980220884
	.long	2957028622
	.long	2934016844
	.long	2911184145
	.long	2888529131
	.long	2866050420
	.long	2843746640
	.long	2821616429
	.long	2799658437
	.long	2777871323
	.long	2756253758
	.long	2734804423
	.long	2713522007
	.long	2692405212
	.long	2671452750
	.long	2650663341
	.long	2630035716
	.long	2609568617
	.long	2589260794
	.long	2569111007
	.long	2549118028
	.long	2529280635
	.long	2509597618
	.long	2490067776
	.long	2470689916
	.long	2451462856
	.long	2432385421
	.long	2413456449
	.long	2394674783
	.long	2376039277
	.long	2357548794
	.long	2339202205
	.long	2320998390
	.long	2302936238
	.long	2285014647
	.long	2267232523
	.long	2249588781
	.long	2232082343
	.long	2214712142
	.long	2197477116
	.long	2180376215
	.long	2163408394
	.long	0
	.long	2112251923
	.long	2079102399
	.long	2046210847
	.long	2013575258
	.long	1981193642
	.long	1949064022
	.long	1917184436
	.long	1885552939
	.long	1854167601
	.long	1823026505
	.long	1792127751
	.long	1761469453
	.long	1731049739
	.long	1700866754
	.long	1670918655
	.long	1641203614
	.long	1611719816
	.long	1582465464
	.long	1553438771
	.long	1524637965
	.long	1496061289
	.long	1467706999
	.long	1439573363
	.long	1411658665
	.long	1383961201
	.long	1356479280
	.long	1329211226
	.long	1302155373
	.long	1275310070
	.long	1248673679
	.long	1222244574
	.long	1196021142
	.long	1170001782
	.long	1144184907
	.long	1118568940
	.long	1093152319
	.long	1067933491
	.long	1042910917
	.long	1018083071
	.long	993448436
	.long	969005510
	.long	944752800
	.long	920688826
	.long	896812120
	.long	873121223
	.long	849614691
	.long	826291087
	.long	803148990
	.long	780186986
	.long	757403673
	.long	734797662
	.long	712367572
	.long	690112034
	.long	668029691
	.long	646119193
	.long	624379204
	.long	602808398
	.long	581405456
	.long	560169074
	.long	539097954
	.long	518190812
	.long	497446369
	.long	476863362
	.long	456440533
	.long	436176635
	.long	416070432
	.long	396120697
	.long	376326212
	.long	356685769
	.long	337198169
	.long	317862223
	.long	298676751
	.long	279640580
	.long	260752551
	.long	242011509
	.long	223416312
	.long	204965823
	.long	186658917
	.size	bank, 512

	.section	".note.GNU-stack","",%progbits
