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
	.globl	kj_exp
	.p2align	2
	.type	kj_exp,%function
	.code	16
	.thumb_func
kj_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #4
	mov	r1, r0
	movs	r2, #1
	lsls	r0, r2, #31
	mov	r3, r1
	bics	r3, r0
	movs	r0, #195
	lsls	r0, r0, #24
	adds	r4, r3, r0
	movs	r0, #0
	lsrs	r4, r4, #26
	bne	.LBB0_7
	ldr	r5, .LCPI0_0
	asrs	r4, r1, #31
	ands	r1, r5
	adds	r1, r1, r5
	adds	r1, r1, #1
	lsrs	r3, r3, #23
	subs	r3, #122
	lsls	r1, r3
	eors	r1, r4
	subs	r3, r1, r4
	lsrs	r1, r3, #23
	lsls	r1, r1, #2
	lsls	r2, r2, #10
	eors	r2, r1
	ldr	r4, .LCPI0_1
	ldr	r1, [r4, r2]
	adds	r2, r4, r2
	ldr	r4, [r2, #4]
	mov	r6, r4
	eors	r6, r1
	ldr	r2, .LCPI0_2
	adds	r7, r2, #1
	cmp	r6, r7
	bhs	.LBB0_7
	ands	r3, r5
	mov	r0, r3
	adds	r0, #32
	lsrs	r0, r0, #6
	ldr	r5, .LCPI0_3
	adds	r5, r0, r5
	subs	r6, r0, #1
	movs	r0, #0
	ldr	r7, .LCPI0_4
	cmp	r6, r7
	blo	.LBB0_4
	mov	r6, r0
	b	.LBB0_5
.LBB0_4:
	mov	r6, r5
	muls	r6, r5, r6
	mvns	r6, r6
	lsrs	r6, r6, #15
.LBB0_5:
	lsrs	r7, r6, #6
	asrs	r5, r5, #5
	muls	r5, r7, r5
	ldr	r7, .LCPI0_5
	muls	r7, r5, r7
	asrs	r5, r7, #22
	adds	r5, r6, r5
	lsls	r3, r3, #2
	subs	r5, r3, r5
	lsrs	r3, r5, #12
	subs	r4, r4, r1
	ldr	r6, .LCPI0_6
	ands	r6, r4
	mov	r7, r3
	muls	r7, r6, r7
	str	r1, [sp]
	ldr	r1, .LCPI0_7
	ands	r1, r5
	lsrs	r4, r4, #13
	muls	r3, r4, r3
	muls	r4, r1, r4
	lsls	r4, r4, #1
	adds	r4, r4, r7
	muls	r1, r6, r1
	lsrs	r1, r1, #12
	adds	r1, r4, r1
	lsrs	r1, r1, #13
	ldr	r4, [sp]
	ands	r2, r4
	adds	r2, r3, r2
	adds	r2, r2, r1
	adds	r1, r2, #4
	lsls	r1, r1, #28
	ldr	r1, [sp]
	bmi	.LBB0_7
	adds	r2, #8
	lsrs	r0, r2, #4
	lsrs	r1, r1, #27
	lsls	r1, r1, #23
	adds	r0, r1, r0
	movs	r1, #111
	lsls	r1, r1, #23
	adds	r0, r0, r1
.LBB0_7:
	add	sp, #4
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	8388607
.LCPI0_1:
	.long	bank
.LCPI0_2:
	.long	134217727
.LCPI0_3:
	.long	4294901760
.LCPI0_4:
	.long	131071
.LCPI0_5:
	.long	683
.LCPI0_6:
	.long	8191
.LCPI0_7:
	.long	4095
.Lfunc_end0:
	.size	kj_exp, .Lfunc_end0-kj_exp
	.cantunwind
	.fnend

	.globl	kj_gift
	.p2align	2
	.type	kj_gift,%function
	.code	16
	.thumb_func
kj_gift:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #4
	mov	r2, r0
	movs	r3, #1
	lsls	r0, r3, #31
	mov	r4, r2
	bics	r4, r0
	movs	r0, #195
	lsls	r0, r0, #24
	adds	r5, r4, r0
	movs	r0, #0
	lsrs	r5, r5, #26
	bne	.LBB1_4
	ldr	r5, .LCPI1_0
	asrs	r6, r2, #31
	ands	r2, r5
	adds	r2, r2, r5
	adds	r2, r2, #1
	lsrs	r4, r4, #23
	subs	r4, #122
	lsls	r2, r4
	eors	r2, r6
	subs	r2, r2, r6
	lsrs	r2, r2, #23
	lsls	r2, r2, #2
	lsls	r3, r3, #10
	eors	r3, r2
	ldr	r4, .LCPI1_1
	ldr	r2, [r4, r3]
	adds	r3, r4, r3
	ldr	r4, [r3, #4]
	mov	r5, r4
	eors	r5, r2
	ldr	r3, .LCPI1_2
	adds	r6, r3, #1
	cmp	r5, r6
	bhs	.LBB1_4
	ldr	r5, .LCPI1_3
	ands	r5, r1
	subs	r6, r4, r2
	lsrs	r4, r6, #13
	str	r0, [sp]
	mov	r0, r2
	mov	r7, r4
	muls	r7, r5, r7
	lsls	r7, r7, #1
	ldr	r2, .LCPI1_4
	ands	r2, r6
	lsrs	r1, r1, #12
	mov	r6, r1
	muls	r6, r2, r6
	adds	r6, r7, r6
	mov	r7, r0
	ldr	r0, [sp]
	muls	r2, r5, r2
	lsrs	r2, r2, #12
	adds	r2, r6, r2
	lsrs	r2, r2, #13
	ands	r3, r7
	muls	r1, r4, r1
	adds	r1, r1, r3
	adds	r1, r1, r2
	adds	r2, r1, #4
	lsls	r2, r2, #28
	bmi	.LBB1_4
	adds	r1, #8
	lsrs	r1, r1, #4
	lsrs	r0, r7, #27
	lsls	r0, r0, #23
	adds	r0, r0, r1
	movs	r1, #111
	lsls	r1, r1, #23
	adds	r0, r0, r1
.LBB1_4:
	add	sp, #4
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	8388607
.LCPI1_1:
	.long	bank
.LCPI1_2:
	.long	134217727
.LCPI1_3:
	.long	4095
.LCPI1_4:
	.long	8191
.Lfunc_end1:
	.size	kj_gift, .Lfunc_end1-kj_gift
	.cantunwind
	.fnend

	.type	bank,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
bank:
	.long	587075714
	.long	592929914
	.long	598969945
	.long	605201708
	.long	611631289
	.long	618264966
	.long	625109218
	.long	632170731
	.long	639456400
	.long	646973341
	.long	654728895
	.long	662730637
	.long	670986382
	.long	675296416
	.long	679690513
	.long	684224094
	.long	688901586
	.long	693727558
	.long	698706722
	.long	703843942
	.long	709144235
	.long	714612777
	.long	720254910
	.long	726076143
	.long	732082162
	.long	738278832
	.long	744672205
	.long	751268527
	.long	758074237
	.long	765095985
	.long	772340626
	.long	779815237
	.long	787527118
	.long	795483800
	.long	803693054
	.long	808734633
	.long	813103986
	.long	817612037
	.long	822263189
	.long	827061984
	.long	832013110
	.long	837121401
	.long	842391846
	.long	847829594
	.long	853439954
	.long	859228406
	.long	865200603
	.long	871362378
	.long	877719749
	.long	884278925
	.long	891046311
	.long	898028517
	.long	905232362
	.long	912664881
	.long	920333334
	.long	928245210
	.long	936408236
	.long	942177240
	.long	946521988
	.long	951004653
	.long	955629613
	.long	960401385
	.long	965324629
	.long	970404154
	.long	975644921
	.long	981052047
	.long	986630813
	.long	992386669
	.long	998325235
	.long	1004452312
	.long	1010773883
	.long	1017296122
	.long	1024025399
	.long	1030968286
	.long	1038131564
	.long	1045522230
	.long	1053147500
	.long	1061014822
	.long	1069131879
	.long	1075624212
	.long	1079944493
	.long	1084401915
	.long	1089000831
	.long	1093745732
	.long	1098641252
	.long	1103692173
	.long	1108903427
	.long	1114280104
	.long	1119827455
	.long	1125550898
	.long	1131456023
	.long	1137548596
	.long	1143834569
	.long	1150320079
	.long	1157011462
	.long	1163915252
	.long	1171038192
	.long	1178387238
	.long	1185969568
	.long	1193792587
	.long	1201863936
	.long	1209075524
	.long	1213371477
	.long	1217803798
	.long	1222376816
	.long	1227094997
	.long	1231962949
	.long	1236985427
	.long	1242167335
	.long	1247513735
	.long	1253029847
	.long	1258721060
	.long	1264592931
	.long	1270651196
	.long	1276901770
	.long	1283350759
	.long	1290004461
	.long	1296869374
	.long	1303952203
	.long	1311259865
	.long	1318799497
	.long	1326578462
	.long	1334604359
	.long	1342531152
	.long	1346802913
	.long	1351210275
	.long	1355757541
	.long	1360449153
	.long	1365289692
	.long	1370283887
	.long	1375436614
	.long	1380752907
	.long	1386237957
	.long	1391897121
	.long	1397735926
	.long	1403760075
	.long	1409975451
	.long	1416388124
	.long	1423004357
	.long	1429830612
	.long	1436873555
	.long	1444140066
	.long	1451637240
	.long	1459372400
	.long	1467353100
	.long	1475587136
	.long	1480238778
	.long	1484621320
	.long	1489142979
	.long	1493808171
	.long	1498621452
	.long	1503587523
	.long	1508711235
	.long	1513997590
	.long	1519451752
	.long	1525079048
	.long	1530884973
	.long	1536875198
	.long	1543055574
	.long	1549432135
	.long	1556011110
	.long	1562798925
	.long	1569802208
	.long	1577027798
	.long	1584482754
	.long	1592174356
	.long	1600110115
	.long	1608297782
	.long	1613679045
	.long	1618036908
	.long	1622533104
	.long	1627172025
	.long	1631958202
	.long	1636896308
	.long	1641991166
	.long	1647247752
	.long	1652671200
	.long	1658266807
	.long	1664040038
	.long	1669996531
	.long	1676142103
	.long	1682482756
	.long	1689024683
	.long	1695774274
	.long	1702738119
	.long	1709923021
	.long	1717335996
	.long	1724984284
	.long	1732875354
	.long	1741016915
	.long	1747123690
	.long	1751457013
	.long	1755927890
	.long	1760540688
	.long	1765299912
	.long	1770210210
	.long	1775276378
	.long	1780503363
	.long	1785896270
	.long	1791460367
	.long	1797201087
	.long	1803124037
	.long	1809235002
	.long	1815539949
	.long	1822045037
	.long	1828756619
	.long	1835681249
	.long	1842825691
	.long	1850196921
	.long	1857802140
	.long	1865648774
	.long	1873744486
	.long	1880572688
	.long	1884881609
	.long	1889327310
	.long	1893914132
	.long	1898646556
	.long	1903529202
	.long	1908566841
	.long	1913764392
	.long	1919126930
	.long	1924659694
	.long	1930368087
	.long	1936257683
	.long	1942334235
	.long	1948603678
	.long	1955072134
	.long	1961745921
	.long	1968631557
	.long	1975735766
	.long	1983065487
	.long	1990627878
	.long	1998430326
	.long	2006480450
	.long	2014026016
	.long	2018310672
	.long	2022731338
	.long	2027292330
	.long	2031998104
	.long	2036853256
	.long	2041862526
	.long	2047030808
	.long	2052363149
	.long	2057864756
	.long	2063541003
	.long	2069397433
	.long	2075439767
	.long	2081673905
	.long	2088105935
	.long	2094742140
	.long	2101589001
	.long	2108653205
	.long	2115941650
	.long	2123461456
	.long	2131219966
	.long	2139224757
	.long	2147483648
	.long	2151744176
	.long	2156139948
	.long	2160675256
	.long	2165354531
	.long	2170182342
	.long	2175163404
	.long	2180302581
	.long	2185604894
	.long	2191075520
	.long	2196719803
	.long	2202543254
	.long	2208551562
	.long	2214750594
	.long	2221146404
	.long	2227745239
	.long	2234553543
	.long	2241577966
	.long	2248825369
	.long	2256302828
	.long	2264017648
	.long	2271977362
	.long	2280189745
	.long	2285182096
	.long	2289553114
	.long	2294062883
	.long	2298715808
	.long	2303516432
	.long	2308469444
	.long	2313579682
	.long	2318852136
	.long	2324291955
	.long	2329904454
	.long	2335695112
	.long	2341669585
	.long	2347833708
	.long	2354193502
	.long	2360755177
	.long	2367525142
	.long	2374510009
	.long	2381716599
	.long	2389151951
	.long	2396823326
	.long	2404738217
	.long	2412904354
	.long	2418624408
	.long	2422970811
	.long	2427455185
	.long	2432081907
	.long	2436855498
	.long	2441780618
	.long	2446862079
	.long	2452104842
	.long	2457514029
	.long	2463094922
	.long	2468852971
	.long	2474793800
	.long	2480923212
	.long	2487247192
	.long	2493771916
	.long	2500503758
	.long	2507449291
	.long	2514615299
	.long	2522008781
	.long	2529636956
	.long	2537507277
	.long	2545627428
	.long	2552071086
	.long	2556393014
	.long	2560852134
	.long	2565452803
	.long	2570199512
	.long	2575096897
	.long	2580149743
	.long	2585362983
	.long	2590741709
	.long	2596291174
	.long	2602016799
	.long	2607924174
	.long	2614019069
	.long	2620307437
	.long	2626795419
	.long	2633489352
	.long	2640395773
	.long	2647521427
	.long	2654873274
	.long	2662458493
	.long	2670284494
	.long	2678358918
	.long	2685522106
	.long	2689819696
	.long	2694253706
	.long	2698828467
	.long	2703548446
	.long	2708418253
	.long	2713442645
	.long	2718626528
	.long	2723974965
	.long	2729493179
	.long	2735186561
	.long	2741060670
	.long	2747121243
	.long	2753374200
	.long	2759825646
	.long	2766481884
	.long	2773349413
	.long	2780434941
	.long	2787745388
	.long	2795287893
	.long	2803069823
	.long	2811098778
	.long	2818977444
	.long	2823250833
	.long	2827659874
	.long	2832208873
	.long	2836902272
	.long	2841744656
	.long	2846740754
	.long	2851895446
	.long	2857213764
	.long	2862700904
	.long	2868362225
	.long	2874203255
	.long	2880229700
	.long	2886447444
	.long	2892862561
	.long	2899481315
	.long	2906310172
	.long	2913355799
	.long	2920625079
	.long	2928125110
	.long	2935863218
	.long	2943846960
	.long	2952084133
	.long	2956686399
	.long	2961070611
	.long	2965593994
	.long	2970260964
	.long	2975076079
	.long	2980044043
	.long	2985169706
	.long	2990458076
	.long	2995914317
	.long	3001543757
	.long	3007351895
	.long	3013344403
	.long	3019527134
	.long	3025906125
	.long	3032487608
	.long	3039278009
	.long	3046283960
	.long	3053512305
	.long	3060970101
	.long	3068664634
	.long	3076603417
	.long	3084794205
	.long	3090126370
	.long	3094485894
	.long	3098983803
	.long	3103624492
	.long	3108412493
	.long	3113352480
	.long	3118449280
	.long	3123707870
	.long	3129133385
	.long	3134731124
	.long	3140506555
	.long	3146465317
	.long	3152613232
	.long	3158956301
	.long	3165500722
	.long	3172252884
	.long	3179219384
	.long	3186407023
	.long	3193822823
	.long	3201474026
	.long	3209368104
	.long	3217512766
	.long	3223570720
	.long	3227905694
	.long	3232378276
	.long	3236992832
	.long	3241753869
	.long	3246666039
	.long	3251734137
	.long	3256963114
	.long	3262358076
	.long	3267924294
	.long	3273667201
	.long	3279592409
	.long	3285705702
	.long	3292013052
	.long	3298520619
	.long	3305234759
	.long	3312162028
	.long	3319309192
	.long	3326683231
	.long	3334291348
	.long	3342140972
	.long	3350239770
	.long	3357019426
	.long	3361329989
	.long	3365777383
	.long	3370365954
	.long	3375100181
	.long	3379984688
	.long	3385024247
	.long	3390223778
	.long	3395588360
	.long	3401123232
	.long	3406833800
	.long	3412725641
	.long	3418804509
	.long	3425076341
	.long	3431547262
	.long	3438223592
	.long	3445111852
	.long	3452218769
	.long	3459551283
	.long	3467116557
	.long	3474921977
	.long	3482975169
	.long	3490472462
	.long	3494758751
	.long	3499181101
	.long	3503743832
	.long	3508451400
	.long	3513308401
	.long	3518319581
	.long	3523489832
	.long	3528824205
	.long	3534327908
	.long	3540006319
	.long	3545864981
	.long	3551909617
	.long	3558146131
	.long	3564580612
	.long	3571219347
	.long	3578068817
	.long	3585135712
	.long	3592426935
	.long	3599949607
	.long	3607711073
	.long	3615718915
	.long	3623929805
	.long	3628191956
	.long	3632589403
	.long	3637126440
	.long	3641807498
	.long	3646637148
	.long	3651620108
	.long	3656761245
	.long	3662065578
	.long	3667538289
	.long	3673184723
	.long	3679010393
	.long	3685020991
	.size	bank, 2052

	.section	".note.GNU-stack","",%progbits
