	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	mb_sigmoid
	.p2align	2
	.type	mb_sigmoid,@function
mb_sigmoid:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 4
	bltu	a3, a2, .LBB0_13
	slli	a2, a0, 9
	lui	a3, 2048
	addi	a1, a1, -122
	lui	a4, 340696
	lui	a5, %hi(mb_cut)
	addi	a5, a5, %lo(mb_cut)
	srli	a2, a2, 9
	addi	a4, a4, -1220
	or	a2, a2, a3
	sll	a3, a2, a1
	sltu	a1, a4, a3
	slli	a2, a1, 5
	add	a2, a5, a2
	lw	a2, 16(a2)
	slli	a1, a1, 3
	sltu	a2, a2, a3
	slli	a2, a2, 2
	or	a2, a1, a2
	slli	a1, a2, 2
	add	a1, a5, a1
	lw	a4, 8(a1)
	li	a1, -4
	sltu	a4, a4, a3
	slli	a4, a4, 1
	or	a2, a2, a4
	slli	a4, a2, 2
	add	a4, a5, a4
	lw	a4, 4(a4)
	lui	a5, %hi(mb_log)
	addi	a5, a5, %lo(mb_log)
	li	a6, 45
	li	a7, 105
	sltu	a4, a4, a3
	or	a2, a2, a4
	slli	a4, a2, 2
	add	a4, a5, a4
	lw	a4, 0(a4)
	lui	a5, 430080
	addi	t0, a1, 2
	slli	a3, a3, 3
	sub	a4, a3, a4
	srai	a3, a4, 31
	xor	t1, a4, a3
	sub	a3, t1, a3
	srli	t1, a3, 8
	andi	t2, a3, 255
	mul	t1, t1, a7
	mul	a7, t2, a7
	mul	t2, a3, a3
	srli	a7, a7, 8
	add	a7, a7, t1
	mulhu	t1, a3, a3
	slli	t1, t1, 1
	srli	t2, t2, 31
	or	t2, t2, t1
	srli	t1, t1, 9
	and	t0, t2, t0
	andi	t2, t2, 510
	mul	t1, t1, a6
	mul	a6, t2, a6
	mulhu	t2, t0, t0
	mulhu	a3, t0, a3
	srli	a6, a6, 9
	srli	t0, t2, 10
	slli	t2, a3, 2
	add	a6, t1, a6
	add	a5, t0, a5
	add	t2, t2, a3
	add	a3, a6, a5
	srli	a5, t2, 8
	add	a5, a7, a5
	bgez	a4, .LBB0_3
	neg	a5, a5
.LBB0_3:
	add	a4, a5, a3
	sub	a3, a3, a5
	srl	a5, a3, a2
	bltz	a0, .LBB0_5
	li	a2, 127
	mv	a3, a4
	j	.LBB0_6
.LBB0_5:
	xori	a2, a2, 127
.LBB0_6:
	add	a4, a5, a4
.LBB0_7:
	mv	a5, a3
	bgeu	a3, a4, .LBB0_9
	slli	a3, a5, 1
	addi	a2, a2, -1
	bgez	a5, .LBB0_7
	j	.LBB0_10
.LBB0_9:
	mv	a3, a5
.LBB0_10:
	not	a5, a4
	lui	a6, %hi(mb_recip)
	addi	a6, a6, %lo(mb_recip)
	srli	a5, a5, 31
	sll	a7, a4, a5
	srli	t0, a7, 23
	slli	t0, t0, 2
	add	a6, t0, a6
	lw	a6, -1024(a6)
	sub	a3, a3, a4
	lui	a4, 524288
	sll	a3, a3, a5
	mulhu	a5, a6, a7
	sub	a5, a4, a5
	mul	t0, a5, a6
	mulhu	a5, a5, a6
	lui	a6, 786432
	slli	a5, a5, 2
	srli	t0, t0, 30
	or	a5, t0, a5
	addi	t0, a6, 24
	and	a5, a5, a1
	mulhu	a7, a5, a7
	sub	a4, a4, a7
	mul	a7, a5, a4
	mulhu	a4, a5, a4
	slli	a4, a4, 2
	srli	a5, a7, 30
	or	a4, a5, a4
	and	a1, a4, a1
	mulhu	a1, a1, a3
	add	t0, a1, t0
	addi	a3, a6, 48
	bltu	t0, a3, .LBB0_13
	addi	a3, a1, 40
	andi	a3, a3, 127
	li	a4, 81
	bgeu	a3, a4, .LBB0_13
	lui	a0, 262144
	slli	a2, a2, 23
	addi	a0, a0, 64
	add	a0, a1, a0
	lui	a1, 1046528
	srli	a0, a0, 7
	add	a1, a2, a1
	add	a0, a1, a0
.LBB0_13:
	ret
.Lfunc_end0:
	.size	mb_sigmoid, .Lfunc_end0-mb_sigmoid

	.globl	mb_tanh
	.p2align	2
	.type	mb_tanh,@function
mb_tanh:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 4
	bltu	a3, a2, .LBB1_10
	slli	a2, a0, 9
	lui	a3, 2048
	addi	a1, a1, -121
	lui	a4, 704104
	lui	a5, %hi(mb_cut)
	addi	a5, a5, %lo(mb_cut)
	srli	a2, a2, 9
	addi	a4, a4, 1848
	or	a2, a2, a3
	sll	a2, a2, a1
	sltu	a1, a4, a2
	slli	a3, a1, 6
	add	a3, a5, a3
	lw	a3, 32(a3)
	slli	a1, a1, 4
	sltu	a3, a3, a2
	slli	a3, a3, 3
	or	a1, a1, a3
	slli	a3, a1, 2
	add	a3, a5, a3
	lw	a3, 16(a3)
	sltu	a3, a3, a2
	slli	a3, a3, 2
	or	a3, a1, a3
	slli	a1, a3, 2
	add	a1, a5, a1
	lw	a4, 8(a1)
	li	a1, -4
	sltu	a4, a4, a2
	slli	a4, a4, 1
	or	a3, a3, a4
	slli	a4, a3, 2
	add	a4, a4, a5
	lw	a4, 4(a4)
	lui	a5, %hi(mb_log)
	addi	a5, a5, %lo(mb_log)
	li	a6, 45
	li	a7, 105
	sltu	a4, a4, a2
	or	a3, a3, a4
	slli	a4, a3, 2
	add	a4, a5, a4
	lw	a4, 0(a4)
	lui	a5, 430080
	addi	t0, a1, 2
	slli	a2, a2, 3
	sub	t1, a2, a4
	srai	a2, t1, 31
	xor	a4, t1, a2
	sub	a4, a4, a2
	srli	a2, a4, 8
	andi	t2, a4, 255
	mul	a2, a2, a7
	mul	a7, t2, a7
	mul	t2, a4, a4
	srli	a7, a7, 8
	add	a7, a7, a2
	mulhu	a2, a4, a4
	slli	a2, a2, 1
	srli	t2, t2, 31
	or	t2, t2, a2
	srli	a2, a2, 9
	and	t0, t2, t0
	andi	t2, t2, 510
	mul	a2, a2, a6
	mul	a6, t2, a6
	mulhu	t2, t0, t0
	mulhu	a4, t0, a4
	srli	a6, a6, 9
	srli	t0, t2, 10
	slli	t2, a4, 2
	add	a2, a2, a6
	add	a5, t0, a5
	add	a4, t2, a4
	add	a2, a2, a5
	srli	a4, a4, 8
	add	a4, a7, a4
	bgez	t1, .LBB1_3
	neg	a4, a4
.LBB1_3:
	add	a5, a4, a2
	sub	a2, a2, a4
	srl	a2, a2, a3
	add	a3, a2, a5
	sub	a4, a5, a2
	li	a2, 127
.LBB1_4:
	mv	a5, a4
	bgeu	a4, a3, .LBB1_6
	slli	a4, a5, 1
	addi	a2, a2, -1
	bgez	a5, .LBB1_4
	j	.LBB1_7
.LBB1_6:
	mv	a4, a5
.LBB1_7:
	not	a5, a3
	lui	a6, %hi(mb_recip)
	addi	a6, a6, %lo(mb_recip)
	srli	a5, a5, 31
	sll	a7, a3, a5
	srli	t0, a7, 23
	slli	t0, t0, 2
	add	a6, t0, a6
	lw	a6, -1024(a6)
	sub	a4, a4, a3
	lui	a3, 524288
	sll	a4, a4, a5
	mulhu	a5, a6, a7
	sub	a5, a3, a5
	mul	t0, a5, a6
	mulhu	a5, a5, a6
	lui	a6, 786432
	slli	a5, a5, 2
	srli	t0, t0, 30
	or	a5, t0, a5
	addi	t0, a6, 40
	and	a5, a5, a1
	mulhu	a7, a5, a7
	sub	a3, a3, a7
	mul	a7, a5, a3
	mulhu	a3, a5, a3
	slli	a3, a3, 2
	srli	a5, a7, 30
	or	a3, a5, a3
	and	a1, a3, a1
	mulhu	a1, a1, a4
	add	t0, a1, t0
	addi	a3, a6, 80
	bltu	t0, a3, .LBB1_10
	addi	a3, a1, 24
	andi	a3, a3, 127
	li	a4, 49
	bgeu	a3, a4, .LBB1_10
	slli	a2, a2, 23
	lui	a3, 1046528
	add	a2, a2, a3
	lui	a3, 262144
	addi	a3, a3, 64
	add	a1, a1, a3
	lui	a3, 524288
	srli	a1, a1, 7
	add	a1, a2, a1
	and	a0, a0, a3
	or	a0, a1, a0
.LBB1_10:
	ret
.Lfunc_end1:
	.size	mb_tanh, .Lfunc_end1-mb_tanh

	.globl	mb_exp
	.p2align	2
	.type	mb_exp,@function
mb_exp:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 4
	bltu	a3, a2, .LBB2_13
	slli	a2, a0, 9
	lui	a3, 2048
	addi	a1, a1, -122
	lui	a4, 340696
	lui	a5, %hi(mb_cut)
	addi	a5, a5, %lo(mb_cut)
	srli	a2, a2, 9
	addi	a4, a4, -1220
	or	a2, a2, a3
	sll	a3, a2, a1
	sltu	a1, a4, a3
	slli	a2, a1, 5
	add	a2, a5, a2
	lw	a2, 16(a2)
	slli	a1, a1, 3
	sltu	a2, a2, a3
	slli	a2, a2, 2
	or	a2, a1, a2
	slli	a1, a2, 2
	add	a1, a5, a1
	lw	a4, 8(a1)
	li	a1, -4
	sltu	a4, a4, a3
	slli	a4, a4, 1
	or	a2, a2, a4
	slli	a4, a2, 2
	add	a4, a5, a4
	lw	a4, 4(a4)
	lui	a5, %hi(mb_log)
	addi	a5, a5, %lo(mb_log)
	li	a6, 45
	li	a7, 105
	sltu	a4, a4, a3
	or	a2, a2, a4
	slli	a4, a2, 2
	add	a4, a5, a4
	lw	a4, 0(a4)
	lui	a5, 430080
	addi	t0, a1, 2
	slli	a3, a3, 3
	sub	a3, a3, a4
	srai	a4, a3, 31
	xor	t1, a3, a4
	sub	a4, t1, a4
	srli	t1, a4, 8
	andi	t2, a4, 255
	mul	t1, t1, a7
	mul	a7, t2, a7
	mul	t2, a4, a4
	srli	a7, a7, 8
	add	a7, a7, t1
	mulhu	t1, a4, a4
	slli	t1, t1, 1
	srli	t2, t2, 31
	or	t2, t2, t1
	srli	t1, t1, 9
	and	t0, t2, t0
	andi	t2, t2, 510
	mul	t1, t1, a6
	mul	a6, t2, a6
	mulhu	t2, t0, t0
	mulhu	a4, t0, a4
	srli	a6, a6, 9
	srli	t0, t2, 10
	slli	t2, a4, 2
	add	a6, t1, a6
	add	a5, t0, a5
	add	t2, t2, a4
	add	a4, a6, a5
	srli	a5, t2, 8
	add	a5, a7, a5
	bgez	a3, .LBB2_3
	neg	a5, a5
.LBB2_3:
	add	a3, a5, a4
	sub	a5, a4, a5
	bltz	a0, .LBB2_5
	mv	a4, a3
	mv	a3, a5
	j	.LBB2_6
.LBB2_5:
	neg	a2, a2
	mv	a4, a5
.LBB2_6:
	addi	a2, a2, 127
.LBB2_7:
	mv	a5, a4
	bgeu	a4, a3, .LBB2_9
	slli	a4, a5, 1
	addi	a2, a2, -1
	bgez	a5, .LBB2_7
	j	.LBB2_10
.LBB2_9:
	mv	a4, a5
.LBB2_10:
	not	a5, a3
	lui	a6, %hi(mb_recip)
	addi	a6, a6, %lo(mb_recip)
	srli	a5, a5, 31
	sll	a7, a3, a5
	srli	t0, a7, 23
	slli	t0, t0, 2
	add	a6, t0, a6
	lw	a6, -1024(a6)
	sub	a4, a4, a3
	lui	a3, 524288
	sll	a4, a4, a5
	mulhu	a5, a6, a7
	sub	a5, a3, a5
	mul	t0, a5, a6
	mulhu	a5, a5, a6
	lui	a6, 786432
	slli	a5, a5, 2
	srli	t0, t0, 30
	or	a5, t0, a5
	addi	t0, a6, 24
	and	a5, a5, a1
	mulhu	a7, a5, a7
	sub	a3, a3, a7
	mul	a7, a5, a3
	mulhu	a3, a5, a3
	slli	a3, a3, 2
	srli	a5, a7, 30
	or	a3, a5, a3
	and	a1, a3, a1
	mulhu	a1, a1, a4
	add	t0, a1, t0
	addi	a3, a6, 48
	bltu	t0, a3, .LBB2_13
	addi	a3, a1, 40
	andi	a3, a3, 127
	li	a4, 81
	bgeu	a3, a4, .LBB2_13
	lui	a0, 262144
	slli	a2, a2, 23
	addi	a0, a0, 64
	add	a0, a1, a0
	lui	a1, 1046528
	srli	a0, a0, 7
	add	a1, a2, a1
	add	a0, a1, a0
.LBB2_13:
	ret
.Lfunc_end2:
	.size	mb_exp, .Lfunc_end2-mb_exp

	.type	mb_cut,@object
	.section	.rodata.mb_cut,"a",@progbits
	.p2align	2, 0x0
mb_cut:
	.word	0
	.word	93032639
	.word	279097919
	.word	465163198
	.word	651228478
	.word	837293757
	.word	1023359037
	.word	1209424316
	.word	1395489596
	.word	1581554875
	.word	1767620155
	.word	1953685434
	.word	2139750714
	.word	2325815993
	.word	2511881273
	.word	2697946552
	.word	2884011832
	.word	3070077111
	.word	3256142391
	.word	3442207670
	.word	3628272950
	.word	3814338229
	.word	4000403509
	.word	4186468788
	.word	4294967295
	.word	4294967295
	.word	4294967295
	.word	4294967295
	.word	4294967295
	.word	4294967295
	.word	4294967295
	.word	4294967295
	.size	mb_cut, 128

	.type	mb_log,@object
	.section	.rodata.mb_log,"a",@progbits
	.p2align	2, 0x0
mb_log:
	.word	0
	.word	1488522236
	.word	2977044472
	.word	170599412
	.word	1659121648
	.word	3147643884
	.word	341198823
	.word	1829721059
	.word	3318243295
	.word	511798235
	.word	2000320471
	.word	3488842707
	.word	682397647
	.word	2170919883
	.word	3659442119
	.word	852997059
	.word	2341519295
	.word	3830041530
	.word	1023596470
	.word	2512118706
	.word	4000640942
	.word	1194195882
	.word	2682718118
	.word	4171240354
	.size	mb_log, 96

	.type	mb_recip,@object
	.section	.rodata.mb_recip,"a",@progbits
	.p2align	2, 0x0
mb_recip:
	.word	2143297520
	.word	2134974035
	.word	2126714947
	.word	2118519514
	.word	2110387001
	.word	2102316688
	.word	2094307862
	.word	2086359825
	.word	2078471886
	.word	2070643367
	.word	2062873598
	.word	2055161921
	.word	2047507687
	.word	2039910256
	.word	2032368998
	.word	2024883292
	.word	2017452528
	.word	2010076102
	.word	2002753420
	.word	1995483898
	.word	1988266958
	.word	1981102032
	.word	1973988560
	.word	1966925989
	.word	1959913775
	.word	1952951381
	.word	1946038279
	.word	1939173947
	.word	1932357870
	.word	1925589541
	.word	1918868460
	.word	1912194135
	.word	1905566079
	.word	1898983813
	.word	1892446864
	.word	1885954765
	.word	1879507056
	.word	1873103284
	.word	1866743001
	.word	1860425766
	.word	1854151143
	.word	1847918702
	.word	1841728020
	.word	1835578677
	.word	1829470263
	.word	1823402368
	.word	1817374591
	.word	1811386537
	.word	1805437812
	.word	1799528032
	.word	1793656815
	.word	1787823785
	.word	1782028570
	.word	1776270804
	.word	1770550125
	.word	1764866176
	.word	1759218604
	.word	1753607062
	.word	1748031205
	.word	1742490694
	.word	1736985194
	.word	1731514374
	.word	1726077909
	.word	1720675474
	.word	1715306752
	.word	1709971427
	.word	1704669190
	.word	1699399734
	.word	1694162755
	.word	1688957954
	.word	1683785035
	.word	1678643707
	.word	1673533680
	.word	1668454670
	.word	1663406396
	.word	1658388579
	.word	1653400944
	.word	1648443220
	.word	1643515139
	.word	1638616435
	.word	1633746847
	.word	1628906115
	.word	1624093985
	.word	1619310203
	.word	1614554519
	.word	1609826688
	.word	1605126464
	.word	1600453607
	.word	1595807878
	.word	1591189042
	.word	1586596865
	.word	1582031119
	.word	1577491575
	.word	1572978008
	.word	1568490197
	.word	1564027920
	.word	1559590961
	.word	1555179106
	.word	1550792141
	.word	1546429856
	.word	1542092045
	.word	1537778500
	.word	1533489021
	.word	1529223404
	.word	1524981453
	.word	1520762971
	.word	1516567762
	.word	1512395637
	.word	1508246403
	.word	1504119874
	.word	1500015863
	.word	1495934187
	.word	1491874665
	.word	1487837115
	.word	1483821360
	.word	1479827224
	.word	1475854534
	.word	1471903116
	.word	1467972801
	.word	1464063419
	.word	1460174804
	.word	1456306792
	.word	1452459218
	.word	1448631921
	.word	1444824741
	.word	1441037520
	.word	1437270102
	.word	1433522331
	.word	1429794054
	.word	1426085120
	.word	1422395379
	.word	1418724681
	.word	1415072880
	.word	1411439830
	.word	1407825388
	.word	1404229410
	.word	1400651755
	.word	1397092284
	.word	1393550859
	.word	1390027342
	.word	1386521599
	.word	1383033494
	.word	1379562896
	.word	1376109672
	.word	1372673693
	.word	1369254829
	.word	1365852954
	.word	1362467940
	.word	1359099664
	.word	1355748000
	.word	1352412826
	.word	1349094022
	.word	1345791466
	.word	1342505040
	.word	1339234626
	.word	1335980107
	.word	1332741367
	.word	1329518292
	.word	1326310769
	.word	1323118686
	.word	1319941930
	.word	1316780393
	.word	1313633964
	.word	1310502536
	.word	1307386002
	.word	1304284256
	.word	1301197193
	.word	1298124708
	.word	1295066699
	.word	1292023064
	.word	1288993702
	.word	1285978512
	.word	1282977395
	.word	1279990254
	.word	1277016989
	.word	1274057506
	.word	1271111708
	.word	1268179501
	.word	1265260791
	.word	1262355485
	.word	1259463491
	.word	1256584717
	.word	1253719074
	.word	1250866471
	.word	1248026819
	.word	1245200031
	.word	1242386020
	.word	1239584699
	.word	1236795982
	.word	1234019784
	.word	1231256022
	.word	1228504612
	.word	1225765471
	.word	1223038518
	.word	1220323671
	.word	1217620850
	.word	1214929975
	.word	1212250968
	.word	1209583749
	.word	1206928241
	.word	1204284368
	.word	1201652052
	.word	1199031219
	.word	1196421793
	.word	1193823700
	.word	1191236866
	.word	1188661219
	.word	1186096686
	.word	1183543195
	.word	1181000674
	.word	1178469054
	.word	1175948265
	.word	1173438237
	.word	1170938901
	.word	1168450189
	.word	1165972034
	.word	1163504368
	.word	1161047125
	.word	1158600240
	.word	1156163646
	.word	1153737280
	.word	1151321076
	.word	1148914972
	.word	1146518903
	.word	1144132807
	.word	1141756623
	.word	1139390288
	.word	1137033741
	.word	1134686922
	.word	1132349771
	.word	1130022228
	.word	1127704234
	.word	1125395730
	.word	1123096658
	.word	1120806960
	.word	1118526580
	.word	1116255460
	.word	1113993544
	.word	1111740776
	.word	1109497102
	.word	1107262465
	.word	1105036812
	.word	1102820088
	.word	1100612240
	.word	1098413215
	.word	1096222959
	.word	1094041421
	.word	1091868548
	.word	1089704289
	.word	1087548593
	.word	1085401409
	.word	1083262687
	.word	1081132377
	.word	1079010430
	.word	1076896795
	.word	1074791425
	.size	mb_recip, 1024

	.section	".note.GNU-stack","",@progbits
