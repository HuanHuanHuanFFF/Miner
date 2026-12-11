	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	carry_rank_exp
	.p2align	2
	.type	carry_rank_exp,@function
carry_rank_exp:
	slli	a1, a0, 1
	srli	a1, a1, 1
	lui	a2, 798720
	add	a2, a1, a2
	srli	a2, a2, 26
	bnez	a2, .LBB0_3
	slli	a2, a0, 9
	lui	a3, 2048
	srli	a1, a1, 23
	lui	a4, 464199
	srai	a5, a0, 31
	lui	a6, %hi(rows)
	addi	a6, a6, %lo(rows)
	srli	a2, a2, 9
	or	a2, a2, a3
	lui	a3, 11
	addi	a1, a1, -122
	sll	a1, a2, a1
	lui	a2, 983040
	addi	a4, a4, 1618
	addi	a3, a3, 370
	mulhu	a4, a1, a4
	add	a1, a1, a4
	xor	a1, a1, a5
	add	a1, a1, a5
	srli	a4, a1, 17
	slli	a5, a1, 12
	and	a1, a1, a2
	andi	a2, a4, 2040
	srli	a5, a5, 12
	add	a2, a6, a2
	srli	a4, a5, 5
	lw	a6, 0(a2)
	lw	a2, 4(a2)
	mul	a4, a4, a4
	srli	a4, a4, 14
	mul	a3, a4, a3
	srli	a3, a3, 21
	add	a3, a3, a5
	add	a1, a6, a1
	andi	a4, a3, 1023
	srli	a3, a3, 10
	mul	a4, a2, a4
	mul	a2, a2, a3
	srli	a4, a4, 10
	add	a2, a4, a2
	srli	a2, a2, 10
	add	a1, a1, a2
	addi	a1, a1, 16
	andi	a2, a1, 31
	li	a3, 23
	bgeu	a2, a3, .LBB0_3
	srli	a0, a0, 31
	srli	a1, a1, 5
	slli	a0, a0, 27
	lui	a2, 260096
	sub	a0, a0, a2
	sub	a0, a1, a0
	ret
.LBB0_3:
	li	a0, 0
	ret
.Lfunc_end0:
	.size	carry_rank_exp, .Lfunc_end0-carry_rank_exp

	.type	rows,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
rows:
	.word	0
	.word	726817
	.word	727802
	.word	728788
	.word	1457577
	.word	730764
	.word	2189332
	.word	732745
	.word	2923070
	.word	734732
	.word	3658798
	.word	736724
	.word	4396520
	.word	738721
	.word	5136242
	.word	740724
	.word	5877971
	.word	742732
	.word	6621710
	.word	744746
	.word	7367465
	.word	746765
	.word	8115243
	.word	748790
	.word	8865048
	.word	750820
	.word	9616886
	.word	752856
	.word	10370762
	.word	754897
	.word	11126683
	.word	756944
	.word	11884652
	.word	758996
	.word	12644677
	.word	761054
	.word	13406763
	.word	763117
	.word	14170915
	.word	765186
	.word	14937138
	.word	767261
	.word	15705439
	.word	769341
	.word	16475823
	.word	771427
	.word	17248296
	.word	773519
	.word	18022864
	.word	775616
	.word	18799531
	.word	777719
	.word	19578304
	.word	779827
	.word	20359188
	.word	781942
	.word	21142190
	.word	784062
	.word	21927315
	.word	786188
	.word	22714568
	.word	788319
	.word	23503956
	.word	790456
	.word	24295484
	.word	792600
	.word	25089158
	.word	794749
	.word	25884984
	.word	796903
	.word	26682968
	.word	799064
	.word	27483115
	.word	801230
	.word	28285432
	.word	803403
	.word	29089924
	.word	805581
	.word	29896597
	.word	807765
	.word	30705457
	.word	809955
	.word	31516510
	.word	812151
	.word	32329762
	.word	814353
	.word	33145220
	.word	816561
	.word	33962888
	.word	818775
	.word	34782773
	.word	820995
	.word	35604881
	.word	823221
	.word	36429218
	.word	825453
	.word	37255790
	.word	827691
	.word	38084603
	.word	829935
	.word	38915663
	.word	832185
	.word	39748977
	.word	834442
	.word	40584549
	.word	836704
	.word	41422388
	.word	838973
	.word	42262497
	.word	841247
	.word	43104885
	.word	843528
	.word	43949557
	.word	845815
	.word	44796518
	.word	848108
	.word	45645776
	.word	850408
	.word	46497337
	.word	852713
	.word	47351206
	.word	855025
	.word	48207391
	.word	857344
	.word	49065897
	.word	859668
	.word	49926730
	.word	861999
	.word	50789898
	.word	864336
	.word	51655405
	.word	866679
	.word	52523260
	.word	869029
	.word	53393467
	.word	871385
	.word	54266034
	.word	873748
	.word	55140966
	.word	876117
	.word	56018271
	.word	878492
	.word	56897954
	.word	880874
	.word	57780023
	.word	883263
	.word	58664483
	.word	885657
	.word	59551341
	.word	888059
	.word	60440603
	.word	890466
	.word	61332276
	.word	892881
	.word	62226367
	.word	895301
	.word	63122883
	.word	897729
	.word	64021828
	.word	900163
	.word	64923212
	.word	902603
	.word	65827039
	.word	905051
	.word	66733316
	.word	907505
	.word	67642051
	.word	909965
	.word	68553249
	.word	912432
	.word	69466919
	.word	914906
	.word	70383065
	.word	917387
	.word	71301695
	.word	919874
	.word	72222816
	.word	922368
	.word	73146434
	.word	924869
	.word	74072557
	.word	927376
	.word	75001190
	.word	929891
	.word	75932341
	.word	932412
	.word	76866017
	.word	934940
	.word	77802224
	.word	937475
	.word	78740970
	.word	940017
	.word	79682261
	.word	942565
	.word	80626104
	.word	945121
	.word	81572505
	.word	947683
	.word	82521473
	.word	950253
	.word	83473014
	.word	952829
	.word	84427135
	.word	955412
	.word	85383842
	.word	958003
	.word	86343144
	.word	960600
	.word	87305046
	.word	963205
	.word	88269556
	.word	965816
	.word	89236682
	.word	968435
	.word	90206429
	.word	971060
	.word	91178806
	.word	973693
	.word	92153819
	.word	976333
	.word	93131476
	.word	978980
	.word	94111783
	.word	981635
	.word	95094749
	.word	984296
	.word	96080379
	.word	986965
	.word	97068682
	.word	989641
	.word	98059664
	.word	992324
	.word	99053333
	.word	995014
	.word	100049696
	.word	997712
	.word	101048761
	.word	1000417
	.word	102050534
	.word	1003130
	.word	103055024
	.word	1005849
	.word	104062237
	.word	1008577
	.word	105072180
	.word	1011311
	.word	106084862
	.word	1014053
	.word	107100290
	.word	1016802
	.word	108118471
	.word	1019559
	.word	109139412
	.word	1022324
	.word	110163121
	.word	1025095
	.word	111189606
	.word	1027875
	.word	112218874
	.word	1030662
	.word	113250933
	.word	1033456
	.word	114285789
	.word	1036258
	.word	115323452
	.word	1039067
	.word	116363928
	.word	1041885
	.word	117407225
	.word	1044710
	.word	118453350
	.word	1047542
	.word	119502312
	.word	1050382
	.word	120554118
	.word	1053230
	.word	121608776
	.word	1056086
	.word	122666293
	.word	1058949
	.word	123726678
	.word	1061820
	.word	124789937
	.word	1064699
	.word	125856079
	.word	1067586
	.word	126925112
	.word	1070480
	.word	127997043
	.word	1073383
	.word	129071881
	.word	1076293
	.word	130149633
	.word	1079211
	.word	131230306
	.word	1082137
	.word	132313910
	.word	1085071
	.word	133400452
	.word	1088013
	.word	134489940
	.word	1090963
	.word	135582381
	.word	1093921
	.word	136677785
	.word	1096887
	.word	137776158
	.word	1099861
	.word	138877510
	.word	1102843
	.word	139981847
	.word	1105833
	.word	141089179
	.word	1108831
	.word	142199513
	.word	1111837
	.word	143312857
	.word	1114852
	.word	144429220
	.word	1117874
	.word	145548610
	.word	1120905
	.word	146671034
	.word	1123944
	.word	147796502
	.word	1126992
	.word	148925022
	.word	1130047
	.word	150056601
	.word	1133111
	.word	151191248
	.word	1136183
	.word	152328971
	.word	1139264
	.word	153469779
	.word	1142353
	.word	154613680
	.word	1145450
	.word	155760683
	.word	1148556
	.word	156910795
	.word	1151670
	.word	158064026
	.word	1154792
	.word	159220383
	.word	1157923
	.word	160379876
	.word	1161063
	.word	161542512
	.word	1164211
	.word	162708301
	.word	1167367
	.word	163877250
	.word	1170532
	.word	165049369
	.word	1173706
	.word	166224665
	.word	1176888
	.word	167403149
	.word	1180079
	.word	168584827
	.word	1183278
	.word	169769709
	.word	1186487
	.word	170957804
	.word	1189703
	.word	172149120
	.word	1192929
	.word	173343666
	.word	1196163
	.word	174541450
	.word	1199407
	.word	175742483
	.word	1202658
	.word	176946771
	.word	1205919
	.word	178154325
	.word	1209189
	.word	179365153
	.word	1212467
	.word	180579263
	.word	1215755
	.word	181796666
	.word	1219051
	.word	183017369
	.word	1222356
	.word	184241382
	.word	1225670
	.word	185468713
	.word	1228993
	.word	186699372
	.word	1232325
	.word	187933368
	.word	1235667
	.word	189170709
	.word	1239017
	.word	190411405
	.word	1242376
	.word	191655465
	.word	1245745
	.word	192902898
	.word	1249122
	.word	194153714
	.word	1252509
	.word	195407920
	.word	1255905
	.word	196665527
	.word	1259310
	.word	197926544
	.word	1262724
	.word	199190979
	.word	1266148
	.word	200458843
	.word	1269581
	.word	201730145
	.word	1273023
	.word	203004893
	.word	1276474
	.word	204283097
	.word	1279935
	.word	205564767
	.word	1283405
	.word	206849912
	.word	1286885
	.word	208138542
	.word	1290374
	.word	209430665
	.word	1293873
	.word	210726292
	.word	1297381
	.word	212025431
	.word	1300898
	.word	213328092
	.word	1304425
	.word	214634286
	.word	1307962
	.word	215944021
	.word	1311508
	.word	217257307
	.word	1315064
	.word	218574154
	.word	1318630
	.word	219894571
	.word	1322205
	.word	221218568
	.word	1325790
	.word	222546154
	.word	1329384
	.word	223877340
	.word	1332989
	.word	225212136
	.word	1336603
	.word	226550550
	.word	1340227
	.word	227892593
	.word	1343860
	.word	229238275
	.word	1347504
	.word	230587606
	.word	1351157
	.word	231940595
	.word	1354821
	.word	233297252
	.word	1358494
	.word	234657587
	.word	1362177
	.word	236021611
	.word	1365871
	.word	237389332
	.word	1369574
	.word	238760763
	.word	1373287
	.word	240135911
	.word	1377010
	.word	241514788
	.word	1380744
	.word	242897403
	.word	1384488
	.word	244283767
	.word	1388241
	.word	245673890
	.word	1392005
	.word	247067782
	.word	1395779
	.word	248465453
	.word	1399564
	.word	249866914
	.word	1403358
	.word	251272174
	.word	1407163
	.word	252681244
	.word	1410978
	.word	254094135
	.word	1414804
	.word	255510856
	.word	1418640
	.word	256931419
	.word	1422486
	.word	258355833
	.word	1426343
	.word	259784109
	.word	1430210
	.word	261216258
	.word	1434088
	.word	262652289
	.word	1437976
	.word	264092214
	.word	1441875
	.word	265536043
	.word	1445784
	.word	266983787
	.word	1449704
	.size	rows, 2048

	.section	".note.GNU-stack","",@progbits
