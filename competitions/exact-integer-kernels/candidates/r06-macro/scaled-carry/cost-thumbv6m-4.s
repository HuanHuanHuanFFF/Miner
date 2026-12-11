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
	.globl	seam
	.p2align	2
	.type	seam,%function
	.code	16
	.thumb_func
seam:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #20
	mov	r3, r0
	ldr	r2, .LCPI0_0
	ands	r0, r2
	ldr	r2, .LCPI0_1
	adds	r2, r0, r2
	movs	r4, #40
	muls	r4, r1, r4
	ldr	r0, .LCPI0_2
	adds	r1, r0, r4
	adds	r7, r1, #4
	ldm	r7, {r0, r6, r7}
	asrs	r5, r7, #12
	muls	r5, r2, r5
	adds	r5, r5, r6
	ldr	r6, .LCPI0_0
	ands	r7, r6
	muls	r7, r2, r7
	asrs	r6, r7, #12
	adds	r5, r5, r6
	asrs	r6, r5, #12
	muls	r6, r2, r6
	adds	r0, r6, r0
	ldr	r6, .LCPI0_0
	ands	r5, r6
	muls	r5, r2, r5
	asrs	r5, r5, #12
	adds	r0, r0, r5
	asrs	r5, r0, #12
	muls	r5, r2, r5
	ldr	r7, .LCPI0_2
	ldr	r4, [r7, r4]
	adds	r4, r5, r4
	ands	r0, r6
	muls	r0, r2, r0
	asrs	r0, r0, #12
	adds	r4, r4, r0
	asrs	r5, r4, #16
	uxth	r7, r4
	muls	r7, r2, r7
	movs	r6, #1
	movs	r0, #0
	str	r3, [sp, #16]
	cmp	r3, #0
	mov	r3, r6
	bmi	.LBB0_2
	mov	r3, r0
.LBB0_2:
	str	r3, [sp, #4]
	str	r0, [sp]
	muls	r5, r2, r5
	asrs	r0, r7, #16
	str	r0, [sp, #12]
	ldr	r0, [r1, #16]
	ldr	r7, [r1, #20]
	movs	r3, #16
	str	r3, [sp, #8]
	muls	r4, r2, r4
	ldr	r2, [sp, #16]
	cmp	r2, r0
	bhs	.LBB0_4
	ldr	r6, [sp]
.LBB0_4:
	ldr	r0, [sp, #12]
	adds	r0, r0, r5
	ldr	r2, [sp, #8]
	subs	r2, r2, r7
	lsls	r4, r7
	ldr	r3, [sp, #4]
	eors	r3, r6
	beq	.LBB0_6
	adds	r1, #8
.LBB0_6:
	asrs	r0, r2
	ldr	r2, [r1, #24]
	ldr	r1, [r1, #28]
	cmp	r1, r4
	bls	.LBB0_8
	subs	r2, r2, #1
.LBB0_8:
	adds	r0, r2, r0
	lsrs	r0, r3
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	4095
.LCPI0_1:
	.long	4294965248
.LCPI0_2:
	.long	rows
.Lfunc_end0:
	.size	seam, .Lfunc_end0-seam
	.cantunwind
	.fnend

	.type	rows,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
rows:
	.long	536919299
	.long	65542
	.long	5
	.long	0
	.long	1060205080
	.long	3
	.long	1073743337
	.long	1717591249
	.long	2147485162
	.long	3865074897
	.long	536967691
	.long	131096
	.long	21
	.long	0
	.long	1068593688
	.long	4
	.long	1082133457
	.long	702368498
	.long	2164263890
	.long	2849852146
	.long	536950537
	.long	262183
	.long	85
	.long	0
	.long	1074075026
	.long	5
	.long	1090521529
	.long	943310564
	.long	2181040570
	.long	3090794212
	.long	537064487
	.long	262239
	.long	85
	.long	0
	.long	1076982296
	.long	5
	.long	1098913698
	.long	1210688212
	.long	2197821347
	.long	3358171860
	.long	536654129
	.long	262038
	.long	85
	.long	0
	.long	1079889566
	.long	5
	.long	1107289483
	.long	4175247899
	.long	2214585739
	.long	2027764251
	.long	537030174
	.long	524444
	.long	341
	.long	0
	.long	1082463634
	.long	6
	.long	1115689842
	.long	2449070743
	.long	2231374706
	.long	301587095
	.long	537144141
	.long	524555
	.long	342
	.long	0
	.long	1083917269
	.long	6
	.long	1124082011
	.long	448131850
	.long	2248155484
	.long	2595615498
	.long	537258132
	.long	524666
	.long	342
	.long	0
	.long	1085370904
	.long	6
	.long	1132474182
	.long	3790976475
	.long	2264936262
	.long	1643492827
	.long	537372147
	.long	524777
	.long	342
	.long	0
	.long	1086824539
	.long	6
	.long	1140866353
	.long	3886981137
	.long	2281717041
	.long	1739497489
	.long	536437433
	.long	523865
	.long	341
	.long	0
	.long	1088278174
	.long	6
	.long	1149225751
	.long	3044217761
	.long	2298465047
	.long	896734113
	.long	536551274
	.long	523976
	.long	341
	.long	0
	.long	1089731809
	.long	6
	.long	1157617916
	.long	746599973
	.long	2315245821
	.long	2894083621
	.long	537189483
	.long	1049198
	.long	1366
	.long	1
	.long	1090852242
	.long	7
	.long	1166026468
	.long	704548642
	.long	2332042981
	.long	2852032290
	.long	536255087
	.long	1047373
	.long	1364
	.long	1
	.long	1091579060
	.long	7
	.long	1174385876
	.long	166568158
	.long	2348790997
	.long	2314051806
	.long	537417508
	.long	1049644
	.long	1367
	.long	1
	.long	1092305877
	.long	7
	.long	1182810810
	.long	1560141212
	.long	2365604539
	.long	3707624860
	.long	536482716
	.long	1047818
	.long	1364
	.long	1
	.long	1093032695
	.long	7
	.long	1191170206
	.long	2717521965
	.long	2382352542
	.long	570038317
	.long	537645631
	.long	1050089
	.long	1367
	.long	1
	.long	1093759512
	.long	7
	.long	1199595155
	.long	2309422999
	.long	2399166099
	.long	161939351
	.long	536710441
	.long	1048263
	.long	1365
	.long	1
	.long	1094486330
	.long	7
	.long	1207954538
	.long	889794817
	.long	2415914091
	.long	3037278465
	.long	537873850
	.long	1050535
	.long	1368
	.long	1
	.long	1095213147
	.long	7
	.long	1216379503
	.long	2946879505
	.long	2432727663
	.long	799395857
	.long	536938264
	.long	1048708
	.long	1366
	.long	1
	.long	1095939965
	.long	7
	.long	1224738874
	.long	3267816400
	.long	2449475642
	.long	1120332752
	.long	536004305
	.long	1046883
	.long	1363
	.long	1
	.long	1096666782
	.long	7
	.long	1233098296
	.long	4209650369
	.long	2466223672
	.long	2062166721
	.long	537166183
	.long	1049153
	.long	1366
	.long	1
	.long	1097393600
	.long	7
	.long	1241523212
	.long	1256144881
	.long	2483037197
	.long	3403628529
	.long	536231827
	.long	1047328
	.long	1364
	.long	1
	.long	1098120417
	.long	7
	.long	1249882622
	.long	3868444514
	.long	2499785214
	.long	1720960866
	.long	537394198
	.long	1049598
	.long	1367
	.long	1
	.long	1098847235
	.long	7
	.long	1258307554
	.long	3439205275
	.long	2516598754
	.long	1291721627
	.long	3758144767
	.long	65530
	.long	4294967291
	.long	0
	.long	3207688729
	.long	3
	.long	1056963097
	.long	1992098444
	.long	2113927706
	.long	4139582092
	.long	3758193145
	.long	131048
	.long	4294967275
	.long	0
	.long	3216077337
	.long	4
	.long	1048572977
	.long	1251488384
	.long	2097148978
	.long	3398972032
	.long	3758175997
	.long	262105
	.long	4294967211
	.long	0
	.long	3221558675
	.long	5
	.long	1040184905
	.long	1766857745
	.long	2080372298
	.long	3914341393
	.long	3758289889
	.long	262050
	.long	4294967211
	.long	0
	.long	3224465945
	.long	5
	.long	1031792738
	.long	2309771945
	.long	2063591522
	.long	162288297
	.long	3757879513
	.long	262250
	.long	4294967211
	.long	0
	.long	3227373215
	.long	5
	.long	1023416954
	.long	1251146368
	.long	2046827131
	.long	3398630016
	.long	3758255599
	.long	524133
	.long	4294966955
	.long	0
	.long	3229947283
	.long	6
	.long	1015016594
	.long	4096635163
	.long	2030038162
	.long	1949151515
	.long	3758369474
	.long	524021
	.long	4294966955
	.long	0
	.long	3231400918
	.long	6
	.long	1006624427
	.long	2372722845
	.long	2013257387
	.long	225239197
	.long	3758483325
	.long	523910
	.long	4294966955
	.long	0
	.long	3232854553
	.long	6
	.long	998232261
	.long	1700928343
	.long	1996476614
	.long	3848411991
	.long	3758597152
	.long	523799
	.long	4294966955
	.long	0
	.long	3234308188
	.long	6
	.long	989840096
	.long	2081939698
	.long	1979695841
	.long	4229423346
	.long	3757662555
	.long	524712
	.long	4294966954
	.long	0
	.long	3235761823
	.long	6
	.long	981480694
	.long	1481488207
	.long	1962947831
	.long	3628971855
	.long	3757776556
	.long	524600
	.long	4294966954
	.long	0
	.long	3237215458
	.long	6
	.long	973088524
	.long	3760912182
	.long	1946167052
	.long	1613428534
	.long	3758414766
	.long	1047954
	.long	4294965931
	.long	1
	.long	3238335891
	.long	7
	.long	964679972
	.long	4003437946
	.long	1929369892
	.long	1855954298
	.long	3757479852
	.long	1049780
	.long	4294965929
	.long	1
	.long	3239062708
	.long	7
	.long	956320580
	.long	3698619551
	.long	1912621892
	.long	1551135903
	.long	3758642424
	.long	1047510
	.long	4294965932
	.long	1
	.long	3239789526
	.long	7
	.long	947895641
	.long	1133338146
	.long	1895808346
	.long	3280821794
	.long	3757707907
	.long	1049335
	.long	4294965930
	.long	1
	.long	3240516343
	.long	7
	.long	939536237
	.long	2530808646
	.long	1879060333
	.long	383324998
	.long	3758869986
	.long	1047065
	.long	4294965933
	.long	1
	.long	3241243160
	.long	7
	.long	931111314
	.long	2478307615
	.long	1862246802
	.long	330823967
	.long	3757935865
	.long	1048890
	.long	4294965930
	.long	1
	.long	3241969978
	.long	7
	.long	922751897
	.long	1260509239
	.long	1845498778
	.long	3407992887
	.long	3759097452
	.long	1046621
	.long	4294965933
	.long	1
	.long	3242696795
	.long	7
	.long	914326990
	.long	3748880005
	.long	1828685262
	.long	1601396357
	.long	3758163727
	.long	1048444
	.long	4294965931
	.long	1
	.long	3243423613
	.long	7
	.long	905967561
	.long	4188199159
	.long	1811937225
	.long	2040715511
	.long	3757228376
	.long	1050271
	.long	4294965928
	.long	1
	.long	3244150430
	.long	7
	.long	897608182
	.long	1008240944
	.long	1795189239
	.long	3155724592
	.long	3758391492
	.long	1048000
	.long	4294965931
	.long	1
	.long	3244877248
	.long	7
	.long	889183227
	.long	2729452011
	.long	1778375675
	.long	581968363
	.long	3757456538
	.long	1049826
	.long	4294965929
	.long	1
	.long	3245604065
	.long	7
	.long	880823836
	.long	1276693155
	.long	1761627677
	.long	3424176803
	.long	3758619161
	.long	1047555
	.long	4294965932
	.long	1
	.long	3246330883
	.long	7
	.long	872398896
	.long	1184740952
	.long	1744814129
	.long	3332224600
	.long	3892269093
	.long	49149
	.long	2
	.long	0
	.long	3213664085
	.long	4
	.long	1048578815
	.long	2543793375
	.long	2097154815
	.long	396309727
	.long	3825252730
	.long	86011
	.long	4294967290
	.long	0
	.long	3220771734
	.long	4
	.long	1040185415
	.long	3752207316
	.long	2080372807
	.long	1604723668
	.long	3791847156
	.long	214969
	.long	4294967244
	.long	0
	.long	3224195250
	.long	5
	.long	1031791773
	.long	1790780558
	.long	2063590558
	.long	3938264206
	.long	3774919834
	.long	238060
	.long	4294967228
	.long	0
	.long	3227240051
	.long	5
	.long	1023408636
	.long	2766287766
	.long	2046818812
	.long	618804118
	.long	3766699956
	.long	499771
	.long	4294966991
	.long	0
	.long	3229914256
	.long	6
	.long	1015014635
	.long	3338393111
	.long	2030036203
	.long	1190909463
	.long	3762573490
	.long	511796
	.long	4294966973
	.long	0
	.long	3231384469
	.long	6
	.long	1006623983
	.long	1339313832
	.long	2013256944
	.long	3486797480
	.long	3760580012
	.long	517788
	.long	4294966964
	.long	0
	.long	3232846344
	.long	6
	.long	998232181
	.long	4024717934
	.long	1996476533
	.long	1877234286
	.long	3759643817
	.long	520737
	.long	4294966960
	.long	0
	.long	3234304088
	.long	6
	.long	989840095
	.long	3857624273
	.long	1979695839
	.long	1710140625
	.long	3758711289
	.long	522665
	.long	4294966957
	.long	0
	.long	3235759774
	.long	6
	.long	981464300
	.long	3484482383
	.long	1962931436
	.long	1336998735
	.long	3758301084
	.long	523576
	.long	4294966956
	.long	0
	.long	3237214433
	.long	6
	.long	973080326
	.long	2721901381
	.long	1946158854
	.long	574417733
	.long	3758676503
	.long	1046932
	.long	4294965934
	.long	1
	.long	3238335634
	.long	7
	.long	964675881
	.long	332705073
	.long	1929365802
	.long	2480188721
	.long	3757611201
	.long	1049267
	.long	4294965930
	.long	1
	.long	3239062580
	.long	7
	.long	956318527
	.long	1360604664
	.long	1912619840
	.long	3508088312
	.long	3758707821
	.long	1047254
	.long	4294965933
	.long	1
	.long	3239789462
	.long	7
	.long	947894619
	.long	513894755
	.long	1895807324
	.long	2661378403
	.long	3757740721
	.long	1049207
	.long	4294965930
	.long	1
	.long	3240516311
	.long	7
	.long	939535724
	.long	1352144906
	.long	1879059821
	.long	3499628554
	.long	3758886323
	.long	1047001
	.long	4294965933
	.long	1
	.long	3241243144
	.long	7
	.long	931111059
	.long	3590177621
	.long	1862246547
	.long	1442693973
	.long	3757944062
	.long	1048857
	.long	4294965930
	.long	1
	.long	3241969970
	.long	7
	.long	922751769
	.long	1585102459
	.long	1845498650
	.long	3732586107
	.long	3759101533
	.long	1046605
	.long	4294965933
	.long	1
	.long	3242696791
	.long	7
	.long	914326926
	.long	2723699438
	.long	1828685198
	.long	576215790
	.long	3758165775
	.long	1048436
	.long	4294965931
	.long	1
	.long	3243423611
	.long	7
	.long	905967529
	.long	4153459556
	.long	1811937193
	.long	2005975908
	.long	3757229403
	.long	1050267
	.long	4294965928
	.long	1
	.long	3244150429
	.long	7
	.long	897608166
	.long	1230564896
	.long	1795189223
	.long	3378048544
	.long	3758392004
	.long	1047998
	.long	4294965931
	.long	1
	.long	3244877247
	.long	7
	.long	889183219
	.long	2691672169
	.long	1778375667
	.long	544188521
	.long	3757456794
	.long	1049825
	.long	4294965929
	.long	1
	.long	3245604065
	.long	7
	.long	880823832
	.long	1317663622
	.long	1761627673
	.long	3465147270
	.long	3758619289
	.long	1047554
	.long	4294965932
	.long	1
	.long	3246330883
	.long	7
	.long	872398894
	.long	1168019217
	.long	1744814127
	.long	3315502865
	.long	536346709
	.long	4294967040
	.long	0
	.long	0
	.long	1023412909
	.long	4
	.long	1023408810
	.long	3003107986
	.long	2046818986
	.long	855624338
	.long	534774113
	.long	4294966276
	.long	0
	.long	0
	.long	1031809733
	.long	4
	.long	1031797374
	.long	2762515544
	.long	2063596158
	.long	615031896
	.long	528484463
	.long	4294963265
	.long	4294967295
	.long	0
	.long	1040231497
	.long	4
	.long	1040185233
	.long	65300543
	.long	2080372626
	.long	2212784191
	.long	503311619
	.long	4294951935
	.long	4294967294
	.long	0
	.long	1048757624
	.long	4
	.long	1048577216
	.long	789632517
	.long	2097153217
	.long	2937116165
	.long	402698203
	.long	4294918147
	.long	4294967294
	.long	0
	.long	1057791828
	.long	4
	.long	1056961795
	.long	1751173921
	.long	2113926404
	.long	3898657569
	.long	257
	.long	4294967295
	.long	0
	.long	0
	.long	1091579060
	.long	4
	.long	1065353216
	.long	4935059
	.long	2130706433
	.long	2152418707
	.size	rows, 2960

	.section	".note.GNU-stack","",%progbits
