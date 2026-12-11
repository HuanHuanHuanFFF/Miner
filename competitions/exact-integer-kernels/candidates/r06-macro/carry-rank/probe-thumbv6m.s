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
	.globl	carry_rank_exp
	.p2align	2
	.type	carry_rank_exp,%function
	.code	16
	.thumb_func
carry_rank_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	movs	r1, #1
	lsls	r1, r1, #31
	mov	r2, r0
	bics	r2, r1
	movs	r1, #195
	lsls	r1, r1, #24
	adds	r3, r2, r1
	movs	r1, #0
	lsrs	r3, r3, #26
	bne	.LBB0_3
	ldr	r3, .LCPI0_0
	mov	r4, r0
	ands	r4, r3
	adds	r3, r4, r3
	adds	r3, r3, #1
	lsrs	r2, r2, #23
	subs	r2, #122
	lsls	r3, r2
	lsrs	r4, r3, #16
	ldr	r2, .LCPI0_1
	mov	r5, r2
	muls	r5, r4, r5
	adds	r5, r5, r3
	ldr	r6, .LCPI0_2
	muls	r4, r6, r4
	uxth	r3, r3
	muls	r6, r3, r6
	lsrs	r6, r6, #16
	adds	r4, r6, r4
	lsrs	r6, r4, #16
	adds	r5, r5, r6
	ldr	r6, .LCPI0_3
	ands	r6, r4
	muls	r2, r3, r2
	adds	r2, r6, r2
	lsrs	r2, r2, #16
	adds	r2, r5, r2
	asrs	r3, r0, #31
	eors	r2, r3
	adds	r2, r2, r3
	ldr	r3, .LCPI0_4
	ands	r3, r2
	lsrs	r4, r3, #5
	muls	r4, r4, r4
	lsrs	r4, r4, #14
	ldr	r5, .LCPI0_5
	muls	r5, r4, r5
	lsrs	r4, r5, #21
	adds	r6, r4, r3
	lsrs	r5, r6, #10
	lsrs	r4, r2, #17
	movs	r3, #255
	lsls	r3, r3, #3
	ands	r3, r4
	ldr	r4, .LCPI0_6
	adds	r7, r4, r3
	ldr	r7, [r7, #4]
	muls	r5, r7, r5
	ldr	r4, .LCPI0_7
	ands	r4, r6
	muls	r4, r7, r4
	lsrs	r4, r4, #10
	adds	r4, r4, r5
	lsrs	r4, r4, #10
	movs	r5, #15
	lsls	r5, r5, #28
	ands	r5, r2
	ldr	r2, .LCPI0_6
	ldr	r2, [r2, r3]
	adds	r2, r2, r5
	adds	r2, r2, r4
	adds	r2, #16
	movs	r3, #31
	ands	r3, r2
	cmp	r3, #23
	bhs	.LBB0_3
	lsrs	r1, r2, #5
	lsrs	r0, r0, #31
	lsls	r0, r0, #27
	subs	r0, r1, r0
	movs	r1, #127
	lsls	r1, r1, #23
	adds	r1, r0, r1
.LBB0_3:
	mov	r0, r1
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	8388607
.LCPI0_1:
	.long	29012
.LCPI0_2:
	.long	30290
.LCPI0_3:
	.long	65532
.LCPI0_4:
	.long	1048575
.LCPI0_5:
	.long	45426
.LCPI0_6:
	.long	rows
.LCPI0_7:
	.long	1023
.Lfunc_end0:
	.size	carry_rank_exp, .Lfunc_end0-carry_rank_exp
	.cantunwind
	.fnend

	.type	rows,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
rows:
	.long	0
	.long	726817
	.long	727802
	.long	728788
	.long	1457577
	.long	730764
	.long	2189332
	.long	732745
	.long	2923070
	.long	734732
	.long	3658798
	.long	736724
	.long	4396520
	.long	738721
	.long	5136242
	.long	740724
	.long	5877971
	.long	742732
	.long	6621710
	.long	744746
	.long	7367465
	.long	746765
	.long	8115243
	.long	748790
	.long	8865048
	.long	750820
	.long	9616886
	.long	752856
	.long	10370762
	.long	754897
	.long	11126683
	.long	756944
	.long	11884652
	.long	758996
	.long	12644677
	.long	761054
	.long	13406763
	.long	763117
	.long	14170915
	.long	765186
	.long	14937138
	.long	767261
	.long	15705439
	.long	769341
	.long	16475823
	.long	771427
	.long	17248296
	.long	773519
	.long	18022864
	.long	775616
	.long	18799531
	.long	777719
	.long	19578304
	.long	779827
	.long	20359188
	.long	781942
	.long	21142190
	.long	784062
	.long	21927315
	.long	786188
	.long	22714568
	.long	788319
	.long	23503956
	.long	790456
	.long	24295484
	.long	792600
	.long	25089158
	.long	794749
	.long	25884984
	.long	796903
	.long	26682968
	.long	799064
	.long	27483115
	.long	801230
	.long	28285432
	.long	803403
	.long	29089924
	.long	805581
	.long	29896597
	.long	807765
	.long	30705457
	.long	809955
	.long	31516510
	.long	812151
	.long	32329762
	.long	814353
	.long	33145220
	.long	816561
	.long	33962888
	.long	818775
	.long	34782773
	.long	820995
	.long	35604881
	.long	823221
	.long	36429218
	.long	825453
	.long	37255790
	.long	827691
	.long	38084603
	.long	829935
	.long	38915663
	.long	832185
	.long	39748977
	.long	834442
	.long	40584549
	.long	836704
	.long	41422388
	.long	838973
	.long	42262497
	.long	841247
	.long	43104885
	.long	843528
	.long	43949557
	.long	845815
	.long	44796518
	.long	848108
	.long	45645776
	.long	850408
	.long	46497337
	.long	852713
	.long	47351206
	.long	855025
	.long	48207391
	.long	857344
	.long	49065897
	.long	859668
	.long	49926730
	.long	861999
	.long	50789898
	.long	864336
	.long	51655405
	.long	866679
	.long	52523260
	.long	869029
	.long	53393467
	.long	871385
	.long	54266034
	.long	873748
	.long	55140966
	.long	876117
	.long	56018271
	.long	878492
	.long	56897954
	.long	880874
	.long	57780023
	.long	883263
	.long	58664483
	.long	885657
	.long	59551341
	.long	888059
	.long	60440603
	.long	890466
	.long	61332276
	.long	892881
	.long	62226367
	.long	895301
	.long	63122883
	.long	897729
	.long	64021828
	.long	900163
	.long	64923212
	.long	902603
	.long	65827039
	.long	905051
	.long	66733316
	.long	907505
	.long	67642051
	.long	909965
	.long	68553249
	.long	912432
	.long	69466919
	.long	914906
	.long	70383065
	.long	917387
	.long	71301695
	.long	919874
	.long	72222816
	.long	922368
	.long	73146434
	.long	924869
	.long	74072557
	.long	927376
	.long	75001190
	.long	929891
	.long	75932341
	.long	932412
	.long	76866017
	.long	934940
	.long	77802224
	.long	937475
	.long	78740970
	.long	940017
	.long	79682261
	.long	942565
	.long	80626104
	.long	945121
	.long	81572505
	.long	947683
	.long	82521473
	.long	950253
	.long	83473014
	.long	952829
	.long	84427135
	.long	955412
	.long	85383842
	.long	958003
	.long	86343144
	.long	960600
	.long	87305046
	.long	963205
	.long	88269556
	.long	965816
	.long	89236682
	.long	968435
	.long	90206429
	.long	971060
	.long	91178806
	.long	973693
	.long	92153819
	.long	976333
	.long	93131476
	.long	978980
	.long	94111783
	.long	981635
	.long	95094749
	.long	984296
	.long	96080379
	.long	986965
	.long	97068682
	.long	989641
	.long	98059664
	.long	992324
	.long	99053333
	.long	995014
	.long	100049696
	.long	997712
	.long	101048761
	.long	1000417
	.long	102050534
	.long	1003130
	.long	103055024
	.long	1005849
	.long	104062237
	.long	1008577
	.long	105072180
	.long	1011311
	.long	106084862
	.long	1014053
	.long	107100290
	.long	1016802
	.long	108118471
	.long	1019559
	.long	109139412
	.long	1022324
	.long	110163121
	.long	1025095
	.long	111189606
	.long	1027875
	.long	112218874
	.long	1030662
	.long	113250933
	.long	1033456
	.long	114285789
	.long	1036258
	.long	115323452
	.long	1039067
	.long	116363928
	.long	1041885
	.long	117407225
	.long	1044710
	.long	118453350
	.long	1047542
	.long	119502312
	.long	1050382
	.long	120554118
	.long	1053230
	.long	121608776
	.long	1056086
	.long	122666293
	.long	1058949
	.long	123726678
	.long	1061820
	.long	124789937
	.long	1064699
	.long	125856079
	.long	1067586
	.long	126925112
	.long	1070480
	.long	127997043
	.long	1073383
	.long	129071881
	.long	1076293
	.long	130149633
	.long	1079211
	.long	131230306
	.long	1082137
	.long	132313910
	.long	1085071
	.long	133400452
	.long	1088013
	.long	134489940
	.long	1090963
	.long	135582381
	.long	1093921
	.long	136677785
	.long	1096887
	.long	137776158
	.long	1099861
	.long	138877510
	.long	1102843
	.long	139981847
	.long	1105833
	.long	141089179
	.long	1108831
	.long	142199513
	.long	1111837
	.long	143312857
	.long	1114852
	.long	144429220
	.long	1117874
	.long	145548610
	.long	1120905
	.long	146671034
	.long	1123944
	.long	147796502
	.long	1126992
	.long	148925022
	.long	1130047
	.long	150056601
	.long	1133111
	.long	151191248
	.long	1136183
	.long	152328971
	.long	1139264
	.long	153469779
	.long	1142353
	.long	154613680
	.long	1145450
	.long	155760683
	.long	1148556
	.long	156910795
	.long	1151670
	.long	158064026
	.long	1154792
	.long	159220383
	.long	1157923
	.long	160379876
	.long	1161063
	.long	161542512
	.long	1164211
	.long	162708301
	.long	1167367
	.long	163877250
	.long	1170532
	.long	165049369
	.long	1173706
	.long	166224665
	.long	1176888
	.long	167403149
	.long	1180079
	.long	168584827
	.long	1183278
	.long	169769709
	.long	1186487
	.long	170957804
	.long	1189703
	.long	172149120
	.long	1192929
	.long	173343666
	.long	1196163
	.long	174541450
	.long	1199407
	.long	175742483
	.long	1202658
	.long	176946771
	.long	1205919
	.long	178154325
	.long	1209189
	.long	179365153
	.long	1212467
	.long	180579263
	.long	1215755
	.long	181796666
	.long	1219051
	.long	183017369
	.long	1222356
	.long	184241382
	.long	1225670
	.long	185468713
	.long	1228993
	.long	186699372
	.long	1232325
	.long	187933368
	.long	1235667
	.long	189170709
	.long	1239017
	.long	190411405
	.long	1242376
	.long	191655465
	.long	1245745
	.long	192902898
	.long	1249122
	.long	194153714
	.long	1252509
	.long	195407920
	.long	1255905
	.long	196665527
	.long	1259310
	.long	197926544
	.long	1262724
	.long	199190979
	.long	1266148
	.long	200458843
	.long	1269581
	.long	201730145
	.long	1273023
	.long	203004893
	.long	1276474
	.long	204283097
	.long	1279935
	.long	205564767
	.long	1283405
	.long	206849912
	.long	1286885
	.long	208138542
	.long	1290374
	.long	209430665
	.long	1293873
	.long	210726292
	.long	1297381
	.long	212025431
	.long	1300898
	.long	213328092
	.long	1304425
	.long	214634286
	.long	1307962
	.long	215944021
	.long	1311508
	.long	217257307
	.long	1315064
	.long	218574154
	.long	1318630
	.long	219894571
	.long	1322205
	.long	221218568
	.long	1325790
	.long	222546154
	.long	1329384
	.long	223877340
	.long	1332989
	.long	225212136
	.long	1336603
	.long	226550550
	.long	1340227
	.long	227892593
	.long	1343860
	.long	229238275
	.long	1347504
	.long	230587606
	.long	1351157
	.long	231940595
	.long	1354821
	.long	233297252
	.long	1358494
	.long	234657587
	.long	1362177
	.long	236021611
	.long	1365871
	.long	237389332
	.long	1369574
	.long	238760763
	.long	1373287
	.long	240135911
	.long	1377010
	.long	241514788
	.long	1380744
	.long	242897403
	.long	1384488
	.long	244283767
	.long	1388241
	.long	245673890
	.long	1392005
	.long	247067782
	.long	1395779
	.long	248465453
	.long	1399564
	.long	249866914
	.long	1403358
	.long	251272174
	.long	1407163
	.long	252681244
	.long	1410978
	.long	254094135
	.long	1414804
	.long	255510856
	.long	1418640
	.long	256931419
	.long	1422486
	.long	258355833
	.long	1426343
	.long	259784109
	.long	1430210
	.long	261216258
	.long	1434088
	.long	262652289
	.long	1437976
	.long	264092214
	.long	1441875
	.long	265536043
	.long	1445784
	.long	266983787
	.long	1449704
	.size	rows, 2048

	.section	".note.GNU-stack","",%progbits
