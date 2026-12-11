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
	.globl	fr_crt
	.p2align	2
	.type	fr_crt,%function
	.code	16
	.thumb_func
fr_crt:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	movs	r2, #1
	lsls	r3, r2, #31
	mov	r1, r0
	bics	r1, r3
	movs	r3, #195
	lsls	r3, r3, #24
	adds	r3, r1, r3
	lsrs	r3, r3, #26
	bne	.LBB0_7
	cmp	r0, #0
	bge	.LBB0_3
	movs	r3, #254
	b	.LBB0_4
.LBB0_3:
	movs	r3, #0
	mvns	r3, r3
.LBB0_4:
	ldr	r5, .LCPI0_0
	mov	r4, r0
	ands	r4, r5
	adds	r4, r4, r5
	adds	r6, r4, #1
	lsrs	r1, r1, #23
	subs	r1, #122
	lsls	r6, r1
	lsrs	r1, r6, #23
	adds	r1, r3, r1
	movs	r3, #3
	muls	r3, r1, r3
	lsls	r3, r3, #2
	ldr	r1, .LCPI0_1
	ldr	r1, [r1, r3]
	cmp	r1, #0
	beq	.LBB0_7
	ands	r6, r5
	ldr	r5, .LCPI0_2
	adds	r5, r6, r5
	asrs	r0, r0, #31
	eors	r5, r0
	subs	r5, r5, r0
	asrs	r0, r5, #31
	lsls	r6, r5, #3
	eors	r5, r0
	subs	r5, r5, r0
	ldr	r7, .LCPI0_3
	ands	r7, r5
	lsrs	r4, r5, #13
	muls	r7, r4, r7
	lsrs	r7, r7, #12
	muls	r4, r4, r4
	adds	r4, r7, r4
	adds	r6, r6, r4
	lsrs	r4, r4, #5
	lsrs	r5, r5, #9
	muls	r5, r4, r5
	lsrs	r4, r5, #9
	ldr	r5, .LCPI0_4
	muls	r5, r4, r5
	lsrs	r4, r5, #21
	eors	r4, r0
	subs	r0, r4, r0
	adds	r0, r6, r0
	lsls	r2, r2, #25
	adds	r5, r0, r2
	ldr	r0, .LCPI0_1
	adds	r0, r3, r0
	ldr	r2, [r0, #4]
	ldr	r3, [r0, #8]
	lsrs	r0, r2, #20
	muls	r0, r5, r0
	lsls	r4, r0, #21
	lsrs	r4, r4, #1
	lsls	r6, r3, #24
	lsrs	r6, r6, #1
	adds	r6, r4, r6
	ldr	r4, .LCPI0_5
	ands	r4, r2
	muls	r4, r5, r4
	adds	r2, r6, r4
	ldr	r7, .LCPI0_7
	subs	r7, r7, r2
	lsls	r7, r7, #1
	lsrs	r7, r7, #30
	beq	.LBB0_7
	uxth	r7, r5
	lsrs	r5, r5, #16
	adds	r5, r5, r7
	uxth	r7, r5
	lsrs	r5, r5, #16
	adds	r5, r5, r7
	lsrs	r3, r3, #8
	muls	r3, r5, r3
	lsrs	r5, r6, #16
	adds	r3, r5, r3
	uxth	r5, r3
	lsrs	r6, r2, #16
	uxth	r4, r4
	adds	r4, r6, r4
	subs	r4, r5, r4
	lsrs	r3, r3, #16
	adds	r3, r4, r3
	ldr	r4, .LCPI0_6
	adds	r4, r3, r4
	lsrs	r4, r4, #16
	adds	r3, r4, r3
	lsls	r3, r3, #1
	lsrs	r2, r2, #31
	adds	r2, r3, r2
	uxth	r2, r2
	lsrs	r0, r0, #11
	adds	r0, r1, r0
	adds	r0, r0, r2
	subs	r0, r0, #4
	pop	{r4, r5, r6, r7, pc}
.LBB0_7:
	movs	r0, #0
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	8388607
.LCPI0_1:
	.long	bank
.LCPI0_2:
	.long	4290772992
.LCPI0_3:
	.long	8191
.LCPI0_4:
	.long	21845
.LCPI0_5:
	.long	1048575
.LCPI0_6:
	.long	131075
.LCPI0_7:
	.long	268435455
.Lfunc_end0:
	.size	fr_crt, .Lfunc_end0-fr_crt
	.cantunwind
	.fnend

	.globl	fr_split
	.p2align	2
	.type	fr_split,%function
	.code	16
	.thumb_func
fr_split:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #12
	movs	r3, #1
	lsls	r1, r3, #31
	mov	r2, r0
	bics	r2, r1
	movs	r1, #195
	lsls	r1, r1, #24
	adds	r1, r2, r1
	lsrs	r1, r1, #26
	bne	.LBB1_7
	movs	r1, #0
	cmp	r0, #0
	bge	.LBB1_3
	movs	r4, #254
	b	.LBB1_4
.LBB1_3:
	mvns	r4, r1
.LBB1_4:
	ldr	r6, .LCPI1_0
	mov	r5, r0
	ands	r5, r6
	adds	r5, r5, r6
	adds	r7, r5, #1
	lsrs	r2, r2, #23
	subs	r2, #122
	lsls	r7, r2
	lsrs	r2, r7, #23
	adds	r2, r4, r2
	movs	r4, #3
	muls	r4, r2, r4
	lsls	r4, r4, #2
	ldr	r2, .LCPI1_1
	ldr	r2, [r2, r4]
	cmp	r2, #0
	beq	.LBB1_7
	ands	r7, r6
	ldr	r6, .LCPI1_2
	adds	r6, r7, r6
	asrs	r0, r0, #31
	eors	r6, r0
	subs	r6, r6, r0
	asrs	r0, r6, #31
	lsls	r7, r6, #3
	eors	r6, r0
	subs	r6, r6, r0
	ldr	r5, .LCPI1_3
	ands	r5, r6
	str	r2, [sp, #8]
	lsrs	r2, r6, #13
	muls	r5, r2, r5
	lsrs	r5, r5, #12
	muls	r2, r2, r2
	adds	r2, r5, r2
	adds	r5, r7, r2
	lsrs	r2, r2, #5
	lsrs	r6, r6, #9
	muls	r6, r2, r6
	lsrs	r2, r6, #9
	ldr	r6, .LCPI1_4
	muls	r6, r2, r6
	lsrs	r2, r6, #21
	eors	r2, r0
	subs	r0, r2, r0
	adds	r0, r5, r0
	lsls	r2, r3, #25
	adds	r6, r0, r2
	lsrs	r2, r6, #16
	ldr	r0, .LCPI1_1
	adds	r0, r4, r0
	str	r0, [sp, #4]
	ldr	r4, [r0, #4]
	uxth	r0, r4
	str	r0, [sp]
	mov	r5, r2
	muls	r5, r0, r5
	uxth	r0, r6
	mov	r3, r1
	lsls	r1, r4, #12
	lsrs	r1, r1, #28
	mov	r7, r0
	muls	r7, r1, r7
	adds	r7, r7, r5
	lsrs	r5, r7, #16
	muls	r2, r1, r2
	adds	r5, r5, r2
	lsls	r1, r7, #16
	ldr	r2, [sp]
	muls	r0, r2, r0
	adds	r0, r1, r0
	adcs	r3, r3
	lsrs	r4, r4, #20
	muls	r4, r6, r4
	lsls	r1, r4, #21
	lsrs	r1, r1, #1
	ldr	r2, [sp, #4]
	ldr	r2, [r2, #8]
	lsls	r2, r2, #24
	lsrs	r2, r2, #1
	adds	r1, r1, r2
	ldr	r2, [sp, #8]
	adds	r0, r1, r0
	adcs	r3, r5
	ldr	r1, .LCPI1_5
	subs	r1, r1, r0
	lsls	r1, r1, #1
	lsrs	r1, r1, #30
	beq	.LBB1_7
	lsls	r1, r3, #1
	lsrs	r0, r0, #31
	adds	r0, r1, r0
	lsrs	r1, r4, #11
	adds	r1, r1, r2
	adds	r0, r1, r0
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
.LBB1_7:
	movs	r0, #0
	add	sp, #12
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	8388607
.LCPI1_1:
	.long	bank
.LCPI1_2:
	.long	4290772992
.LCPI1_3:
	.long	8191
.LCPI1_4:
	.long	21845
.LCPI1_5:
	.long	268435455
.Lfunc_end1:
	.size	fr_split, .Lfunc_end1-fr_split
	.cantunwind
	.fnend

	.type	bank,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
bank:
	.long	1065618431
	.long	8791186
	.long	2398445
	.long	1065893133
	.long	9070248
	.long	6730437
	.long	1066176555
	.long	9358168
	.long	13330070
	.long	1066468974
	.long	9655229
	.long	5488685
	.long	1066770675
	.long	9961718
	.long	65057
	.long	1067081953
	.long	10277937
	.long	13909273
	.long	1067403112
	.long	10604194
	.long	13542167
	.long	1067734465
	.long	10940807
	.long	15830467
	.long	1068076337
	.long	11288106
	.long	4077243
	.long	1068429061
	.long	11646429
	.long	11919073
	.long	1068792982
	.long	12016126
	.long	5899698
	.long	1069168455
	.long	12397559
	.long	2884761
	.long	1069555847
	.long	12791100
	.long	2965322
	.long	1069955536
	.long	13197133
	.long	6247965
	.long	1070367912
	.long	13616055
	.long	12830316
	.long	1070793378
	.long	14048275
	.long	6035957
	.long	1071232351
	.long	14494215
	.long	2757697
	.long	1071685258
	.long	14954311
	.long	3099399
	.long	1072152541
	.long	15429011
	.long	7184027
	.long	1072634658
	.long	15918781
	.long	15122266
	.long	1073132079
	.long	16424097
	.long	10267426
	.long	0
	.long	0
	.long	0
	.long	1073958307
	.long	8741680
	.long	6501875
	.long	1074231462
	.long	9019171
	.long	10431712
	.long	1074513288
	.long	9305470
	.long	16616363
	.long	1074804060
	.long	9600857
	.long	8346514
	.long	1075104062
	.long	9905621
	.long	2481297
	.long	1075413587
	.long	10220060
	.long	15869861
	.long	1075732938
	.long	10544479
	.long	15032091
	.long	1076062425
	.long	10879197
	.long	58327
	.long	1076402372
	.long	11224540
	.long	4581283
	.long	1076753110
	.long	11580845
	.long	11906432
	.long	1077114981
	.long	11948460
	.long	5354235
	.long	1077488340
	.long	12327745
	.long	1789311
	.long	1077873550
	.long	12719070
	.long	1302703
	.long	1078270988
	.long	13122816
	.long	3999937
	.long	1078681042
	.long	13539379
	.long	9978333
	.long	1079104113
	.long	13969165
	.long	2560636
	.long	1079540613
	.long	14412594
	.long	15416784
	.long	1079990970
	.long	14870099
	.long	15095077
	.long	1080455622
	.long	15342127
	.long	1718611
	.long	1080935024
	.long	15829138
	.long	8950566
	.long	1081429643
	.long	16331609
	.long	3367633
	.long	0
	.long	0
	.long	0
	.long	1082298458
	.long	8692453
	.long	10676582
	.long	1082570075
	.long	8968382
	.long	14206493
	.long	1082850313
	.long	9253069
	.long	3201759
	.long	1083139448
	.long	9546792
	.long	11282781
	.long	1083437760
	.long	9849840
	.long	4978423
	.long	1083745543
	.long	10162508
	.long	1136391
	.long	1084063095
	.long	10485100
	.long	16612132
	.long	1084390727
	.long	10817933
	.long	1151601
	.long	1084728759
	.long	11161331
	.long	5176808
	.long	1085077522
	.long	11515630
	.long	11992493
	.long	1085437356
	.long	11881175
	.long	4906076
	.long	1085808612
	.long	12258324
	.long	794469
	.long	1086191653
	.long	12647445
	.long	16520540
	.long	1086586853
	.long	13048918
	.long	1858906
	.long	1086994598
	.long	13463135
	.long	7236694
	.long	1087415286
	.long	13890501
	.long	15976585
	.long	1087849328
	.long	14331433
	.long	11416528
	.long	1088297149
	.long	14786361
	.long	10435091
	.long	1088759184
	.long	15255731
	.long	13155244
	.long	1089235886
	.long	15740000
	.long	2908379
	.long	1089727721
	.long	16239641
	.long	13377585
	.long	0
	.long	0
	.long	0
	.long	1090638881
	.long	8643504
	.long	14922681
	.long	1090908968
	.long	8917878
	.long	1277669
	.long	1091187629
	.long	9200962
	.long	6639245
	.long	1091475135
	.long	9493032
	.long	14297305
	.long	1091771768
	.long	9794373
	.long	7555731
	.long	1092077817
	.long	10105280
	.long	3263087
	.long	1092393581
	.long	10426056
	.long	1496916
	.long	1092719368
	.long	10757014
	.long	2333349
	.long	1093055497
	.long	11098479
	.long	5863567
	.long	1093402296
	.long	11450782
	.long	12168282
	.long	1093760103
	.long	11814269
	.long	4555192
	.long	1094129269
	.long	12189294
	.long	16676637
	.long	1094510153
	.long	12576224
	.long	15068947
	.long	1094903127
	.long	12975436
	.long	16601494
	.long	1095308576
	.long	13387321
	.long	4605300
	.long	1095726895
	.long	13812280
	.long	12728997
	.long	1096158493
	.long	14250729
	.long	7533239
	.long	1096603792
	.long	14703096
	.long	5896238
	.long	1097063225
	.long	15169822
	.long	7939567
	.long	1097537243
	.long	15651364
	.long	13775534
	.long	1098026308
	.long	16148191
	.long	6743390
	.long	0
	.long	0
	.long	0
	.long	1098979576
	.long	8594830
	.long	2462052
	.long	1099248142
	.long	8867659
	.long	5198497
	.long	1099525234
	.long	9149149
	.long	10151955
	.long	1099811121
	.long	9439574
	.long	611929
	.long	1100106083
	.long	9739218
	.long	10213032
	.long	1100410409
	.long	10048374
	.long	5472019
	.long	1100724394
	.long	10367344
	.long	3243729
	.long	1101048347
	.long	10696439
	.long	3603081
	.long	1101382583
	.long	11035980
	.long	6640799
	.long	1101727429
	.long	11386300
	.long	12437887
	.long	1102083221
	.long	11747740
	.long	4300789
	.long	1102450308
	.long	12120653
	.long	15881595
	.long	1102829047
	.long	12505404
	.long	13716117
	.long	1103219809
	.long	12902368
	.long	14672935
	.long	1103622974
	.long	13311933
	.long	2083028
	.long	1104038938
	.long	13734499
	.long	9593947
	.long	1104468105
	.long	14170479
	.long	3766268
	.long	1104910896
	.long	14620299
	.long	1481434
	.long	1105367743
	.long	15084397
	.long	2847594
	.long	1105839091
	.long	15563227
	.long	7989463
	.long	1106325402
	.long	16057257
	.long	241273
	.long	0
	.long	0
	.long	0
	.long	1107320540
	.long	8546430
	.long	6848734
	.long	1107587594
	.long	8817723
	.long	9191869
	.long	1107863125
	.long	9097628
	.long	13739727
	.long	1108147403
	.long	9386417
	.long	3784749
	.long	1108440704
	.long	9684374
	.long	12949881
	.long	1108743316
	.long	9991789
	.long	7763239
	.long	1109055533
	.long	10308963
	.long	5075138
	.long	1109377662
	.long	10636204
	.long	4959799
	.long	1109710016
	.long	10973834
	.long	7508257
	.long	1110052920
	.long	11322181
	.long	12800278
	.long	1110406708
	.long	11681585
	.long	4142076
	.long	1110771728
	.long	12052399
	.long	15185497
	.long	1111148334
	.long	12434983
	.long	12465323
	.long	1111536895
	.long	12829712
	.long	12850114
	.long	1111937791
	.long	13236970
	.long	16446233
	.long	1112351412
	.long	13657157
	.long	6571322
	.long	1112778163
	.long	14090681
	.long	114713
	.long	1113218460
	.long	14537968
	.long	13958526
	.long	1113672734
	.long	14999452
	.long	14655598
	.long	1114141428
	.long	15475586
	.long	2330258
	.long	1114625000
	.long	15966834
	.long	10646952
	.long	1115123922
	.long	16473676
	.long	6182905
	.long	0
	.long	0
	.long	0
	.long	1115927323
	.long	8768068
	.long	13257129
	.long	1116201303
	.long	9046397
	.long	624420
	.long	1116483979
	.long	9333560
	.long	7030442
	.long	1116775629
	.long	9629839
	.long	15765838
	.long	1117076536
	.long	9935523
	.long	10136294
	.long	1117386996
	.long	10250910
	.long	6990420
	.long	1117707310
	.long	10576309
	.long	6403787
	.long	1118037793
	.long	10912037
	.long	8465186
	.long	1118378766
	.long	11258422
	.long	13254939
	.long	1118730562
	.long	11615803
	.long	4078778
	.long	1119093526
	.long	11984528
	.long	14587537
	.long	1119468012
	.long	12364958
	.long	11315742
	.long	1119854385
	.long	12757464
	.long	11131422
	.long	1120253022
	.long	13162429
	.long	14140905
	.long	1120664314
	.long	13580250
	.long	3664340
	.long	1121088662
	.long	14011333
	.long	13355661
	.long	1121526480
	.long	14456101
	.long	9777540
	.long	1121978196
	.long	14914986
	.long	9809233
	.long	1122444251
	.long	15388439
	.long	13574429
	.long	1122925100
	.long	15876920
	.long	4405780
	.long	1123421212
	.long	16380908
	.long	15988180
	.long	0
	.long	0
	.long	0
	.long	1124267327
	.long	8718693
	.long	617173
	.long	1124539764
	.long	8995454
	.long	4360054
	.long	1124820849
	.long	9281000
	.long	10351913
	.long	1125110856
	.long	9575611
	.long	1883506
	.long	1125410069
	.long	9879573
	.long	12589964
	.long	1125718780
	.long	10193185
	.long	8989874
	.long	1126037291
	.long	10516751
	.long	7933794
	.long	1126365912
	.long	10850589
	.long	9511601
	.long	1126704965
	.long	11195023
	.long	13801870
	.long	1127054781
	.long	11550391
	.long	4110109
	.long	1127415701
	.long	11917040
	.long	14087427
	.long	1127788077
	.long	12295328
	.long	10267580
	.long	1128172274
	.long	12685623
	.long	9517303
	.long	1128568667
	.long	13088308
	.long	11942892
	.long	1128977643
	.long	13503776
	.long	863935
	.long	1129399601
	.long	13932432
	.long	9934042
	.long	1129834954
	.long	14374694
	.long	5714266
	.long	1130284126
	.long	14830996
	.long	5084779
	.long	1130747556
	.long	15301783
	.long	8167613
	.long	1131225697
	.long	15787513
	.long	15071723
	.long	1131719016
	.long	16288663
	.long	9150445
	.long	0
	.long	0
	.long	0
	.long	1132607605
	.long	8669596
	.long	4825268
	.long	1132878508
	.long	8944798
	.long	8169004
	.long	1133158010
	.long	9228737
	.long	13749506
	.long	1133446384
	.long	9521688
	.long	4856111
	.long	1133743912
	.long	9823939
	.long	15124567
	.long	1134050885
	.long	10135784
	.long	11072013
	.long	1134367602
	.long	10457529
	.long	9553952
	.long	1134694372
	.long	10789486
	.long	10646240
	.long	1135031516
	.long	11131981
	.long	14440050
	.long	1135379362
	.long	11485348
	.long	4240153
	.long	1135738249
	.long	11849932
	.long	13684879
	.long	1136108529
	.long	12226089
	.long	9319253
	.long	1136490563
	.long	12614187
	.long	8006411
	.long	1136884723
	.long	13014605
	.long	9851855
	.long	1137291396
	.long	13427732
	.long	14950548
	.long	1137710978
	.long	13853974
	.long	6625672
	.long	1138143879
	.long	14293747
	.long	1768817
	.long	1138590522
	.long	14747479
	.long	481306
	.long	1139051342
	.long	15215614
	.long	2885305
	.long	1139526791
	.long	15698610
	.long	9093469
	.long	1140017332
	.long	16196937
	.long	2445404
	.long	0
	.long	0
	.long	0
	.long	1140948155
	.long	8620775
	.long	9104061
	.long	1141217532
	.long	8894428
	.long	12051374
	.long	1141495460
	.long	9176767
	.long	445329
	.long	1141782210
	.long	9468069
	.long	7906773
	.long	1142078063
	.long	9768618
	.long	962439
	.long	1142383307
	.long	10078707
	.long	13237400
	.long	1142698241
	.long	10398639
	.long	11255078
	.long	1143023171
	.long	10728728
	.long	11869125
	.long	1143358416
	.long	11069294
	.long	15169227
	.long	1143704303
	.long	11420671
	.long	4459939
	.long	1144061170
	.long	11783202
	.long	13378843
	.long	1144429364
	.long	12157241
	.long	8471228
	.long	1144809247
	.long	12543153
	.long	6602781
	.long	1145201188
	.long	12941316
	.long	7866689
	.long	1145605570
	.long	13352117
	.long	12370162
	.long	1146022790
	.long	13775959
	.long	3430686
	.long	1146453253
	.long	14213255
	.long	14716736
	.long	1146897380
	.long	14664432
	.long	12779455
	.long	1147355606
	.long	15129931
	.long	14504285
	.long	1147828377
	.long	15610207
	.long	3239328
	.long	1148316156
	.long	16105728
	.long	12649794
	.long	0
	.long	0
	.long	0
	.long	1149288976
	.long	8572229
	.long	13453157
	.long	1149556836
	.long	8844341
	.long	16005992
	.long	1149833199
	.long	9125090
	.long	3992885
	.long	1150118334
	.long	9414752
	.long	11038645
	.long	1150412521
	.long	9713608
	.long	3656800
	.long	1150716046
	.long	10021951
	.long	15484809
	.long	1151029206
	.long	10340082
	.long	13041565
	.long	1151352307
	.long	10668311
	.long	13179254
	.long	1151685664
	.long	11006960
	.long	15988642
	.long	1152029603
	.long	11356358
	.long	4772786
	.long	1152384460
	.long	11716848
	.long	13169294
	.long	1152750581
	.long	12088780
	.long	7722184
	.long	1153128324
	.long	12472520
	.long	5297906
	.long	1153518058
	.long	12868440
	.long	5987574
	.long	1153920164
	.long	13276928
	.long	9898615
	.long	1154335034
	.long	13698383
	.long	348202
	.long	1154763073
	.long	14133216
	.long	11003710
	.long	1155204699
	.long	14581853
	.long	8416190
	.long	1155660344
	.long	15044730
	.long	9469944
	.long	1156130453
	.long	15522301
	.long	14289390
	.long	1156615485
	.long	16015032
	.long	6208704
	.long	0
	.long	0
	.long	0
	.long	1157630066
	.long	8523956
	.long	1095209
	.long	1157896417
	.long	8794536
	.long	3256008
	.long	1158171224
	.long	9073704
	.long	7615055
	.long	1158454754
	.long	9361735
	.long	14243106
	.long	1158747284
	.long	9658908
	.long	6430505
	.long	1159049100
	.long	9965515
	.long	1037078
	.long	1159360496
	.long	10281854
	.long	14912174
	.long	1159681778
	.long	10608235
	.long	14576656
	.long	1160013258
	.long	10944977
	.long	120834
	.long	1160355260
	.long	11292408
	.long	5178434
	.long	1160708118
	.long	11650867
	.long	13055188
	.long	1161072178
	.long	12020705
	.long	7071828
	.long	1064334792
	.long	16008931
	.long	4646730
	.long	1063849945
	.long	15516388
	.long	12775485
	.long	1063380015
	.long	15038999
	.long	8002652
	.long	1062924543
	.long	14576298
	.long	6994101
	.long	1062483085
	.long	14127832
	.long	9625457
	.long	1062055209
	.long	13693165
	.long	15789420
	.long	1061640497
	.long	13271870
	.long	8603843
	.long	1061238545
	.long	12863538
	.long	4732528
	.long	1060848959
	.long	12467768
	.long	4081379
	.long	1060471360
	.long	12084175
	.long	6543263
	.long	1060105378
	.long	11712384
	.long	12026590
	.long	1059750657
	.long	11352032
	.long	3665199
	.long	1059406849
	.long	11002767
	.long	14915109
	.long	1059073618
	.long	10664247
	.long	12138998
	.long	1058750641
	.long	10336143
	.long	12033074
	.long	1058437600
	.long	10018133
	.long	14507369
	.long	1058134190
	.long	9709908
	.long	2709729
	.long	1057840116
	.long	9411165
	.long	10120263
	.long	1057555089
	.long	9121614
	.long	3103078
	.long	1057278831
	.long	8840972
	.long	15143648
	.long	1057011073
	.long	8568963
	.long	12617191
	.long	0
	.long	0
	.long	0
	.long	1056035428
	.long	16099592
	.long	11079113
	.long	1055547835
	.long	15604260
	.long	1716984
	.long	1055075244
	.long	15124167
	.long	13028814
	.long	1054617193
	.long	14658846
	.long	11349439
	.long	1054173235
	.long	14207840
	.long	13330543
	.long	1053742936
	.long	13770711
	.long	2087240
	.long	1053325876
	.long	13347031
	.long	11067916
	.long	1052921647
	.long	12936386
	.long	6604647
	.long	1052529855
	.long	12538375
	.long	5379729
	.long	1052150117
	.long	12152610
	.long	7285735
	.long	1051782063
	.long	11778713
	.long	12229769
	.long	1051425333
	.long	11416321
	.long	3346178
	.long	1051079577
	.long	11065077
	.long	14089710
	.long	1050744460
	.long	10724641
	.long	10822813
	.long	1050419653
	.long	10394678
	.long	10241222
	.long	1050104840
	.long	10074867
	.long	12254257
	.long	1049799712
	.long	9764896
	.long	9575
	.long	1049503972
	.long	9464462
	.long	6983273
	.long	1049217331
	.long	9173271
	.long	16327265
	.long	1048939509
	.long	8891039
	.long	11183710
	.long	1048670235
	.long	8617491
	.long	8263178
	.long	0
	.long	0
	.long	0
	.long	1047736570
	.long	16190767
	.long	865968
	.long	1047246216
	.long	15692629
	.long	7562382
	.long	1046770949
	.long	15209818
	.long	1401353
	.long	1046310303
	.long	14741861
	.long	15820278
	.long	1045863831
	.long	14288302
	.long	374897
	.long	1045431095
	.long	13848697
	.long	5274737
	.long	1045011673
	.long	13422617
	.long	13641044
	.long	1044605155
	.long	13009647
	.long	8582521
	.long	1044211144
	.long	12609382
	.long	6776541
	.long	1043829256
	.long	12221432
	.long	8127150
	.long	1043459117
	.long	11845418
	.long	12529399
	.long	1043100367
	.long	11480973
	.long	3120184
	.long	1042752654
	.long	11127741
	.long	13354515
	.long	1042415638
	.long	10785376
	.long	9594096
	.long	1042088992
	.long	10453545
	.long	8534186
	.long	1041772396
	.long	10131923
	.long	10083646
	.long	1041465540
	.long	9820197
	.long	14166648
	.long	1041168125
	.long	9518061
	.long	3927720
	.long	1040879861
	.long	9225221
	.long	12849493
	.long	1040600465
	.long	8941391
	.long	7297016
	.long	1040329666
	.long	8666293
	.long	3979699
	.long	0
	.long	0
	.long	0
	.long	1039438220
	.long	16282458
	.long	7561947
	.long	1038945089
	.long	15781499
	.long	13532102
	.long	1038467130
	.long	15295954
	.long	6675389
	.long	1038003876
	.long	14825346
	.long	3638517
	.long	1037554875
	.long	14369219
	.long	4312831
	.long	1037119689
	.long	13927124
	.long	8575064
	.long	1036697891
	.long	13498632
	.long	16324090
	.long	1036289071
	.long	13083322
	.long	10666483
	.long	1035892829
	.long	12680791
	.long	8280318
	.long	1035508779
	.long	12290644
	.long	9068319
	.long	1035136544
	.long	11912501
	.long	12925504
	.long	1034775761
	.long	11545991
	.long	2983896
	.long	1034426079
	.long	11190759
	.long	12710283
	.long	1034087155
	.long	10846455
	.long	8453335
	.long	1033758659
	.long	10512745
	.long	6908344
	.long	1033440270
	.long	10189302
	.long	7995741
	.long	1033131676
	.long	9875810
	.long	11626705
	.long	1032832577
	.long	9571963
	.long	949682
	.long	1032542680
	.long	9277465
	.long	9447139
	.long	1032261703
	.long	8992027
	.long	3482692
	.long	1031989370
	.long	8715372
	.long	16543851
	.long	0
	.long	0
	.long	0
	.long	1031140382
	.long	16374668
	.long	14390571
	.long	1030644458
	.long	15870872
	.long	2857576
	.long	1030163792
	.long	15382577
	.long	12073886
	.long	1029697915
	.long	14909305
	.long	8354908
	.long	1029246371
	.long	14450594
	.long	8367779
	.long	1028808720
	.long	14005996
	.long	11989364
	.long	1028384534
	.long	13575076
	.long	2339682
	.long	1027973399
	.long	13157415
	.long	12857125
	.long	1027574913
	.long	12752604
	.long	9887285
	.long	1027188687
	.long	12360248
	.long	10110053
	.long	1026814344
	.long	11979963
	.long	13418880
	.long	1026451518
	.long	11611378
	.long	2946029
	.long	1026099856
	.long	11254134
	.long	12157266
	.long	1025759013
	.long	10907880
	.long	7401021
	.long	1025428656
	.long	10572280
	.long	5372363
	.long	1025108464
	.long	10247005
	.long	5990745
	.long	1024798123
	.long	9931738
	.long	9167152
	.long	1024497330
	.long	9626171
	.long	14826809
	.long	1024205791
	.long	9330005
	.long	6120367
	.long	1023923222
	.long	9042950
	.long	16519127
	.long	1023649347
	.long	8764728
	.long	12402107
	.long	0
	.long	0
	.long	0
	.long	1022843057
	.long	16467400
	.long	4576134
	.long	1022344325
	.long	15960752
	.long	9089861
	.long	1021860937
	.long	15469691
	.long	821093
	.long	1021392421
	.long	14993738
	.long	13192909
	.long	1020938320
	.long	14532430
	.long	12540906
	.long	1020498191
	.long	14085314
	.long	15517759
	.long	1020071602
	.long	13651954
	.long	5239537
	.long	1019658139
	.long	13231928
	.long	15155553
	.long	1019257396
	.long	12824824
	.long	11598785
	.long	1018868983
	.long	12430246
	.long	11252655
	.long	1018492520
	.long	12047807
	.long	14010068
	.long	1018127640
	.long	11677135
	.long	3002756
	.long	1017773986
	.long	11317868
	.long	11696228
	.long	1017431213
	.long	10969653
	.long	6437904
	.long	1017098985
	.long	10632153
	.long	3922882
	.long	1016776980
	.long	10305036
	.long	4069635
	.long	1016464881
	.long	9987983
	.long	6788951
	.long	1016162384
	.long	9680685
	.long	12005616
	.long	1015869195
	.long	9382842
	.long	2869599
	.long	1015585026
	.long	9094162
	.long	12852300
	.long	1015309600
	.long	8814364
	.long	8331824
	.long	1015042648
	.long	8543175
	.long	6015245
	.long	0
	.long	0
	.long	0
	.long	1014044693
	.long	16051140
	.long	15452206
	.long	1013558567
	.long	15557298
	.long	6471629
	.long	1013087398
	.long	15078650
	.long	1376494
	.long	1012630726
	.long	14614729
	.long	55399
	.long	1012188104
	.long	14165081
	.long	2384181
	.long	1011759100
	.long	13729267
	.long	8254482
	.long	1011343295
	.long	13306862
	.long	784640
	.long	1010940282
	.long	12897453
	.long	13414888
	.long	1010549670
	.long	12500640
	.long	12496433
	.long	1010171075
	.long	12116036
	.long	14699614
	.long	1009804128
	.long	11743265
	.long	3155119
	.long	1009448471
	.long	11381962
	.long	11327426
	.long	1009103757
	.long	11031776
	.long	5564480
	.long	1008769648
	.long	10692364
	.long	2559869
	.long	1008445819
	.long	10363395
	.long	2232621
	.long	1008131953
	.long	10044547
	.long	4492299
	.long	1007827743
	.long	9735508
	.long	9263246
	.long	1007532893
	.long	9435978
	.long	16472476
	.long	1007247115
	.long	9145664
	.long	9259838
	.long	1006970129
	.long	8864281
	.long	4333658
	.long	1006701665
	.long	8591556
	.long	1623916
	.long	0
	.long	0
	.long	0
	.long	1005745564
	.long	16142040
	.long	5168889
	.long	1005256686
	.long	15645401
	.long	12248983
	.long	1004782849
	.long	15164043
	.long	6460011
	.long	1004323590
	.long	14697495
	.long	4462510
	.long	1003878461
	.long	14245300
	.long	6143449
	.long	1003447028
	.long	13807018
	.long	11381809
	.long	1003028868
	.long	13382221
	.long	3299675
	.long	1002623573
	.long	12970493
	.long	15336177
	.long	1002230749
	.long	12571433
	.long	13842464
	.long	1001850010
	.long	12184651
	.long	15488067
	.long	1001480985
	.long	11809769
	.long	3403135
	.long	1001123314
	.long	11446420
	.long	11051631
	.long	1000776647
	.long	11094251
	.long	4781248
	.long	1000440646
	.long	10752917
	.long	1284578
	.long	1000114983
	.long	10422084
	.long	480172
	.long	999799340
	.long	10101430
	.long	2277393
	.long	999493407
	.long	9790642
	.long	6600651
	.long	999196888
	.long	9489416
	.long	13371409
	.long	998909491
	.long	9197457
	.long	5741899
	.long	998630936
	.long	8914481
	.long	408010
	.long	998360952
	.long	8640211
	.long	14079617
	.long	0
	.long	0
	.long	0
	.long	997446943
	.long	16233455
	.long	11794049
	.long	996955296
	.long	15734004
	.long	1373319
	.long	996478775
	.long	15249919
	.long	11667441
	.long	996016916
	.long	14780729
	.long	8993369
	.long	995569266
	.long	14325974
	.long	10018991
	.long	995135389
	.long	13885210
	.long	14622144
	.long	994714861
	.long	13458007
	.long	5924047
	.long	994307272
	.long	13043947
	.long	586278
	.long	993912222
	.long	12642627
	.long	15287221
	.long	993529327
	.long	12253655
	.long	16376232
	.long	993158213
	.long	11876649
	.long	3747341
	.long	992798516
	.long	11511243
	.long	10869361
	.long	992449886
	.long	11157079
	.long	4088200
	.long	992111982
	.long	10813812
	.long	96726
	.long	991784475
	.long	10481106
	.long	15589720
	.long	991467044
	.long	10158636
	.long	145203
	.long	991159379
	.long	9846088
	.long	4017762
	.long	990861180
	.long	9543156
	.long	10351979
	.long	990572156
	.long	9249544
	.long	2299154
	.long	990292024
	.long	8964965
	.long	13331730
	.long	990020510
	.long	8689142
	.long	9829075
	.long	0
	.long	0
	.long	0
	.long	989148831
	.long	16325387
	.long	1774756
	.long	988654400
	.long	15823108
	.long	7406949
	.long	988175181
	.long	15336282
	.long	222258
	.long	987710706
	.long	14864434
	.long	13644805
	.long	987260521
	.long	14407104
	.long	14011199
	.long	986824187
	.long	13963844
	.long	1198387
	.long	986401277
	.long	13534221
	.long	8657854
	.long	985991379
	.long	13117817
	.long	2720215
	.long	985594093
	.long	12714224
	.long	61996
	.long	985209029
	.long	12323049
	.long	587194
	.long	984835813
	.long	11943909
	.long	4189041
	.long	984474079
	.long	11576433
	.long	10777040
	.long	984123475
	.long	11220264
	.long	3486606
	.long	983783658
	.long	10875052
	.long	15774018
	.long	983454296
	.long	10540462
	.long	14003723
	.long	983135067
	.long	10216166
	.long	14872892
	.long	982825660
	.long	9901848
	.long	1515281
	.long	982525772
	.long	9597200
	.long	7410267
	.long	982235111
	.long	9301925
	.long	15708728
	.long	981953392
	.long	9015735
	.long	9552073
	.long	981680341
	.long	8738350
	.long	5649386
	.long	0
	.long	0
	.long	0
	.long	980851232
	.long	16417841
	.long	8665926
	.long	980354000
	.long	15912717
	.long	13570044
	.long	979872067
	.long	15423134
	.long	5679589
	.long	979404962
	.long	14948614
	.long	1641043
	.long	978952228
	.long	14488693
	.long	1344021
	.long	978513423
	.long	14042923
	.long	4665602
	.long	978088118
	.long	13610868
	.long	11502477
	.long	977675899
	.long	13192105
	.long	4960853
	.long	977276362
	.long	12786227
	.long	1717956
	.long	976889118
	.long	12392836
	.long	1675686
	.long	976513788
	.long	12011549
	.long	4728007
	.long	976150006
	.long	11641992
	.long	10783128
	.long	975797416
	.long	11283806
	.long	2976464
	.long	975455675
	.long	10936640
	.long	14763540
	.long	975124447
	.long	10600155
	.long	12508322
	.long	974803410
	.long	10274022
	.long	12907259
	.long	974492251
	.long	9957924
	.long	15870872
	.long	974190665
	.long	9651551
	.long	4547218
	.long	973898358
	.long	9354604
	.long	12417632
	.long	973615044
	.long	9066793
	.long	5845894
	.long	973340447
	.long	8787837
	.long	1540948
	.long	0
	.long	0
	.long	0
	.long	972554148
	.long	16510817
	.long	15690830
	.long	972054101
	.long	16002833
	.long	3085598
	.long	971569438
	.long	15510477
	.long	11262403
	.long	971099687
	.long	15033270
	.long	6536167
	.long	970644389
	.long	14570745
	.long	5572545
	.long	970203099
	.long	14122450
	.long	8247721
	.long	969775386
	.long	13687948
	.long	14453922
	.long	969360832
	.long	13266814
	.long	7309556
	.long	968959033
	.long	12858637
	.long	3477952
	.long	968569596
	.long	12463019
	.long	2865564
	.long	968192141
	.long	12079572
	.long	5364784
	.long	967826298
	.long	11707923
	.long	10884570
	.size	bank, 6120

	.section	".note.GNU-stack","",%progbits
