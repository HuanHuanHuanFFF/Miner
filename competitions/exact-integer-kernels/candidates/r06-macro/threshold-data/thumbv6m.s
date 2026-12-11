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
	.globl	try_exp
	.p2align	2
	.type	try_exp,%function
	.code	16
	.thumb_func
try_exp:
	.fnstart
	push	{r4, lr}
	movs	r2, #31
	ands	r2, r0
	lsls	r1, r0, #1
	lsrs	r3, r1, #17
	adds	r3, r3, r2
	ldr	r2, .LCPI0_0
	subs	r4, r2, r3
	ldr	r2, .LCPI0_1
	adds	r2, r3, r2
	muls	r2, r4, r2
	bmi	.LBB0_2
	lsrs	r1, r0, #31
	lsls	r1, r1, #6
	lsls	r3, r2, #10
	lsrs	r3, r3, #26
	adds	r1, r3, r1
	lsls	r1, r1, #4
	ldr	r3, .LCPI0_2
	ldr	r4, [r3, r1]
	muls	r4, r0, r4
	adds	r0, r3, r1
	ldr	r1, [r0, #4]
	ldr	r3, [r0, #8]
	ldr	r0, [r0, #12]
	adds	r1, r4, r1
	muls	r3, r2, r3
	adds	r1, r1, r3
	lsrs	r1, r1, #6
	adds	r0, r1, r0
	pop	{r4, pc}
.LBB0_2:
	lsrs	r2, r3, #8
	cmp	r2, #50
	bhi	.LBB0_4
	movs	r0, #127
	lsls	r0, r0, #23
	pop	{r4, pc}
.LBB0_4:
	movs	r2, #255
	cmp	r0, #0
	bmi	.LBB0_6
	lsls	r3, r2, #23
	b	.LBB0_7
.LBB0_6:
	movs	r3, #0
.LBB0_7:
	lsls	r2, r2, #24
	cmp	r1, r2
	bhi	.LBB0_9
	mov	r0, r3
	pop	{r4, pc}
.LBB0_9:
	movs	r1, #1
	lsls	r1, r1, #22
	orrs	r0, r1
	pop	{r4, pc}
	.p2align	2
.LCPI0_0:
	.long	17182
.LCPI0_1:
	.long	4294954240
.LCPI0_2:
	.long	table_exp
.Lfunc_end0:
	.size	try_exp, .Lfunc_end0-try_exp
	.cantunwind
	.fnend

	.globl	try_sigmoid
	.p2align	2
	.type	try_sigmoid,%function
	.code	16
	.thumb_func
try_sigmoid:
	.fnstart
	push	{r4, lr}
	movs	r2, #31
	ands	r2, r0
	lsls	r1, r0, #1
	lsrs	r3, r1, #17
	adds	r3, r3, r2
	ldr	r2, .LCPI1_0
	subs	r4, r2, r3
	ldr	r2, .LCPI1_1
	adds	r2, r3, r2
	muls	r2, r4, r2
	bmi	.LBB1_2
	lsrs	r1, r0, #31
	lsls	r1, r1, #6
	lsls	r3, r2, #10
	lsrs	r3, r3, #26
	adds	r1, r3, r1
	lsls	r1, r1, #4
	ldr	r3, .LCPI1_2
	ldr	r4, [r3, r1]
	muls	r4, r0, r4
	adds	r0, r3, r1
	ldr	r1, [r0, #4]
	ldr	r3, [r0, #8]
	ldr	r0, [r0, #12]
	adds	r1, r4, r1
	muls	r3, r2, r3
	adds	r1, r1, r3
	lsrs	r1, r1, #6
	adds	r0, r1, r0
	pop	{r4, pc}
.LBB1_2:
	lsrs	r2, r3, #7
	cmp	r2, #102
	bhi	.LBB1_4
	movs	r0, #63
	lsls	r0, r0, #24
	pop	{r4, pc}
.LBB1_4:
	cmp	r0, #0
	bmi	.LBB1_6
	movs	r2, #127
	lsls	r2, r2, #23
	b	.LBB1_7
.LBB1_6:
	movs	r2, #0
.LBB1_7:
	movs	r3, #255
	lsls	r3, r3, #24
	cmp	r1, r3
	bhi	.LBB1_9
	mov	r0, r2
	pop	{r4, pc}
.LBB1_9:
	movs	r1, #1
	lsls	r1, r1, #22
	orrs	r0, r1
	pop	{r4, pc}
	.p2align	2
.LCPI1_0:
	.long	17182
.LCPI1_1:
	.long	4294954112
.LCPI1_2:
	.long	table_sigmoid
.Lfunc_end1:
	.size	try_sigmoid, .Lfunc_end1-try_sigmoid
	.cantunwind
	.fnend

	.globl	try_tanh
	.p2align	2
	.type	try_tanh,%function
	.code	16
	.thumb_func
try_tanh:
	.fnstart
	push	{r4, lr}
	movs	r1, #31
	ands	r1, r0
	lsls	r2, r0, #1
	lsrs	r3, r2, #17
	adds	r3, r3, r1
	ldr	r1, .LCPI2_0
	subs	r4, r1, r3
	ldr	r1, .LCPI2_1
	adds	r1, r3, r1
	muls	r1, r4, r1
	bmi	.LBB2_2
	lsrs	r2, r0, #31
	lsls	r2, r2, #6
	lsls	r3, r1, #12
	lsrs	r3, r3, #26
	adds	r2, r3, r2
	lsls	r2, r2, #4
	ldr	r3, .LCPI2_2
	ldr	r4, [r3, r2]
	muls	r4, r0, r4
	adds	r0, r3, r2
	ldr	r2, [r0, #4]
	ldr	r3, [r0, #8]
	ldr	r0, [r0, #12]
	adds	r2, r4, r2
	muls	r3, r1, r3
	adds	r1, r2, r3
	lsrs	r1, r1, #6
	adds	r0, r1, r0
	pop	{r4, pc}
.LBB2_2:
	lsrs	r1, r3, #7
	cmp	r1, #114
	bhi	.LBB2_4
	pop	{r4, pc}
.LBB2_4:
	movs	r1, #1
	movs	r3, #255
	lsls	r3, r3, #24
	cmp	r2, r3
	bhi	.LBB2_6
	lsls	r1, r1, #31
	ands	r0, r1
	movs	r1, #127
	lsls	r1, r1, #23
	adds	r0, r0, r1
	pop	{r4, pc}
.LBB2_6:
	lsls	r1, r1, #22
	orrs	r0, r1
	pop	{r4, pc}
	.p2align	2
.LCPI2_0:
	.long	16798
.LCPI2_1:
	.long	4294952576
.LCPI2_2:
	.long	table_tanh
.Lfunc_end2:
	.size	try_tanh, .Lfunc_end2-try_tanh
	.cantunwind
	.fnend

	.type	table_exp,%object
	.section	.rodata.exp,"a",%progbits
	.p2align	2, 0x0
table_exp:
	.long	0
	.long	2147483680
	.long	0
	.long	2105540608
	.long	0
	.long	2147483680
	.long	0
	.long	2105540608
	.long	0
	.long	2147483680
	.long	0
	.long	2105540608
	.long	0
	.long	2147483680
	.long	0
	.long	2105540608
	.long	0
	.long	2147483680
	.long	0
	.long	2105540608
	.long	713930
	.long	1733500362
	.long	11803776
	.long	2087374230
	.long	4294059618
	.long	67491682
	.long	4279609952
	.long	1984147383
	.long	4294218832
	.long	190733168
	.long	4282168320
	.long	1881347607
	.long	4294141058
	.long	1951095682
	.long	4280774944
	.long	1792102577
	.long	4293512086
	.long	3396956598
	.long	4269790496
	.long	1740576269
	.long	4293650742
	.long	3629708790
	.long	4271983104
	.long	1689154003
	.long	1871168
	.long	1532831584
	.long	32858720
	.long	1635257668
	.long	4293661828
	.long	1337419620
	.long	4271730976
	.long	1580227549
	.long	4294092323
	.long	893350259
	.long	4279234720
	.long	1528889338
	.long	535441
	.long	968432257
	.long	9637536
	.long	1474621216
	.long	4294618668
	.long	3579839372
	.long	4288558016
	.long	1418129203
	.long	4294670069
	.long	3587594949
	.long	4289440864
	.long	1390644538
	.long	4294671272
	.long	1951211528
	.long	4289411648
	.long	1361662759
	.long	4294942838
	.long	2131414454
	.long	4294482816
	.long	1334756877
	.long	4294603695
	.long	77373663
	.long	4287995648
	.long	1305770738
	.long	292436
	.long	510304564
	.long	5622144
	.long	1275824147
	.long	4294620062
	.long	836527710
	.long	4288153984
	.long	1246734272
	.long	4294888331
	.long	3155683355
	.long	4293391456
	.long	1220562124
	.long	4294872078
	.long	3857363790
	.long	4293044864
	.long	1206556605
	.long	563819
	.long	3863472091
	.long	11402240
	.long	1190956834
	.long	4294910041
	.long	2403746153
	.long	4293781376
	.long	1175500803
	.long	4294906475
	.long	3080024027
	.long	4293690560
	.long	1159449945
	.long	4294902699
	.long	2064055355
	.long	4293592800
	.long	1143454716
	.long	4294657252
	.long	562514628
	.long	4288338848
	.long	1127705655
	.long	4294949667
	.long	228266291
	.long	4294577504
	.long	1119768865
	.long	4294949830
	.long	3874406086
	.long	4294575296
	.long	1111450891
	.long	4294949994
	.long	2653906314
	.long	4294573024
	.long	1103133317
	.long	4294950703
	.long	2578152543
	.long	4294583040
	.long	1094425848
	.long	4294951385
	.long	2794846089
	.long	4294592736
	.long	1085726438
	.long	4294963174
	.long	2493996966
	.long	4294866272
	.long	1078283598
	.long	4294964469
	.long	804376485
	.long	4294896800
	.long	1074380078
	.long	4294963482
	.long	4258934810
	.long	4294870400
	.long	1069372739
	.long	157178
	.long	1995265658
	.long	3870752
	.long	1065360369
	.long	4294963937
	.long	1390204849
	.long	4294878528
	.long	1059937712
	.long	4294890181
	.long	950558357
	.long	4292987840
	.long	1055622980
	.long	4294966451
	.long	3425317539
	.long	4294942688
	.long	1052785552
	.long	4294966623
	.long	255938191
	.long	4294947232
	.long	1050469711
	.long	4294966684
	.long	3547425788
	.long	4294948864
	.long	1049622978
	.long	4294966241
	.long	608069105
	.long	4294935008
	.long	1048322934
	.long	4294966471
	.long	3407619703
	.long	4294941376
	.long	1045076312
	.long	4294967151
	.long	600856735
	.long	4294961920
	.long	1042827751
	.long	4294967170
	.long	220348226
	.long	4294962496
	.long	1041646543
	.long	4294967188
	.long	1089811252
	.long	4294963008
	.long	1040557562
	.long	4294967113
	.long	649826009
	.long	4294959744
	.long	1038929871
	.long	4294967269
	.long	1769814485
	.long	4294965600
	.long	1037200199
	.long	4294967273
	.long	1480561785
	.long	4294965728
	.long	1036339427
	.long	4294967274
	.long	373469546
	.long	4294965760
	.long	1035508730
	.long	4294967279
	.long	3217302143
	.long	4294965920
	.long	1034709316
	.long	2
	.long	1052498722
	.long	4294967008
	.long	1034061076
	.long	2
	.long	1189700674
	.long	4294966976
	.long	1033673071
	.long	2
	.long	1100090882
	.long	4294967008
	.long	1033289549
	.long	3
	.long	3557307891
	.long	4294967232
	.long	1032904119
	.long	3
	.long	3570143219
	.long	4294967232
	.long	1032702323
	.long	3
	.long	3583579955
	.long	4294967232
	.long	1032491504
	.long	2
	.long	209819650
	.long	4294967264
	.long	1032303904
	.long	1
	.long	1371966481
	.long	4294967232
	.long	1032187422
	.long	1
	.long	1124302865
	.long	0
	.long	1032061370
	.long	1
	.long	998800913
	.long	32
	.long	1031988809
	.long	1
	.long	1134264337
	.long	0
	.long	1031916596
	.long	0
	.long	2147483680
	.long	0
	.long	4261412864
	.long	0
	.long	2147483680
	.long	0
	.long	4261412864
	.long	0
	.long	2147483680
	.long	0
	.long	4261412864
	.long	2
	.long	4192342018
	.long	32
	.long	4261412865
	.long	4294965779
	.long	1815050083
	.long	4294942240
	.long	4261415932
	.long	4290480573
	.long	2051901005
	.long	4220263104
	.long	4270558757
	.long	4294179546
	.long	3850427738
	.long	4281825792
	.long	78082973
	.long	4294031894
	.long	2591413878
	.long	4279198816
	.long	180939935
	.long	4294504295
	.long	2405112343
	.long	4287091424
	.long	270306417
	.long	4293655832
	.long	2736539544
	.long	4272373408
	.long	321616798
	.long	4293543562
	.long	2387742730
	.long	4270218016
	.long	373020547
	.long	2002525
	.long	2357075117
	.long	35273792
	.long	428087799
	.long	4293585908
	.long	1064899284
	.long	4270486592
	.long	481938833
	.long	4293780215
	.long	2132134119
	.long	4273745600
	.long	533432111
	.long	870067
	.long	3771285379
	.long	15803040
	.long	588194310
	.long	2150561
	.long	1148653233
	.long	39384128
	.long	645060622
	.long	4294814662
	.long	1488904582
	.long	4292168256
	.long	672137378
	.long	4294625863
	.long	36152471
	.long	4288617696
	.long	700548484
	.long	4294792617
	.long	2045094873
	.long	4291703648
	.long	728072858
	.long	4294700923
	.long	1358885867
	.long	4289907328
	.long	756692856
	.long	148350
	.long	1895160766
	.long	2897792
	.long	787142605
	.long	4294700896
	.long	2696646464
	.long	4289789760
	.long	815647948
	.long	4294895960
	.long	1962024984
	.long	4293570912
	.long	841639554
	.long	4294909486
	.long	1846262126
	.long	4293822688
	.long	856403501
	.long	580202
	.long	1038271754
	.long	11764832
	.long	872529519
	.long	4294875903
	.long	3692329775
	.long	4293111808
	.long	887254242
	.long	4294883509
	.long	4219128709
	.long	4293243808
	.long	902975851
	.long	4294890496
	.long	1809764224
	.long	4293366432
	.long	918772553
	.long	246257
	.long	1176427265
	.long	5266368
	.long	934454719
	.long	4294950658
	.long	3308333698
	.long	4294614656
	.long	942419213
	.long	4294950986
	.long	2700282794
	.long	4294616608
	.long	950744279
	.long	4294951314
	.long	2308207250
	.long	4294618624
	.long	959069704
	.long	4294951148
	.long	3755432524
	.long	4294609536
	.long	967747650
	.long	4294950990
	.long	1448027406
	.long	4294600320
	.long	976433101
	.long	4294963495
	.long	2975749335
	.long	4294882272
	.long	983962776
	.long	4294961935
	.long	707639967
	.long	4294845472
	.long	988669493
	.long	4294963460
	.long	3692278308
	.long	4294878656
	.long	992809496
	.long	156519
	.long	622312727
	.long	3863968
	.long	998230058
	.long	4294963255
	.long	1536621319
	.long	4294870496
	.long	1002242740
	.long	43292
	.long	3647799164
	.long	1111360
	.long	1007362080
	.long	4294966375
	.long	2344018199
	.long	4294945440
	.long	1009415625
	.long	4294966190
	.long	1054962926
	.long	4294940544
	.long	1011931682
	.long	4294966102
	.long	2892054486
	.long	4294938176
	.long	1013159959
	.long	4294966623
	.long	1381023631
	.long	4294950688
	.long	1015150039
	.long	4294966476
	.long	115280428
	.long	4294946624
	.long	1017232636
	.long	4294967030
	.long	3140560310
	.long	4294961056
	.long	1019393673
	.long	4294967003
	.long	1844868907
	.long	4294960288
	.long	1020924281
	.long	4294966975
	.long	3935490959
	.long	4294959456
	.long	1022701124
	.long	4294967118
	.long	2766420878
	.long	4294962848
	.long	1024089883
	.long	4294967237
	.long	2041304213
	.long	4294966016
	.long	1025227315
	.long	4294967236
	.long	1010761380
	.long	4294965984
	.long	1025906769
	.long	4294967233
	.long	2294747089
	.long	4294965888
	.long	1026654155
	.long	4294967230
	.long	3573020126
	.long	4294965792
	.long	1027477161
	.long	4294967273
	.long	3959290617
	.long	4294966912
	.long	1028235240
	.long	4294967273
	.long	3927256313
	.long	4294966912
	.long	1028734803
	.long	4294967271
	.long	1914512791
	.long	4294966848
	.long	1029267157
	.long	4294967286
	.long	132672694
	.long	4294967168
	.long	1029845492
	.long	4294967287
	.long	1102993575
	.long	4294967200
	.long	1030167421
	.long	4294967286
	.long	89796406
	.long	4294967168
	.long	1030519025
	.long	4294967292
	.long	2099157084
	.long	4294967264
	.long	1030845920
	.long	4294967291
	.long	1092586603
	.long	4294967232
	.long	1031055923
	.long	4294967294
	.long	4193845310
	.long	0
	.long	1031289552
	.long	4294967294
	.long	19857982
	.long	4294967264
	.long	1031427153
	.long	4294967295
	.long	1013219375
	.long	0
	.long	1031566424
	.size	table_exp, 2048

	.type	table_sigmoid,%object
	.section	.rodata.sigmoid,"a",%progbits
	.p2align	2, 0x0
table_sigmoid:
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798782
	.long	2
	.long	4199264354
	.long	32
	.long	1031798777
	.long	0
	.long	2147483680
	.long	0
	.long	1031798757
	.long	0
	.long	2147483680
	.long	0
	.long	1031798684
	.long	3
	.long	3053494451
	.long	64
	.long	1031798389
	.long	9
	.long	570810777
	.long	192
	.long	1031797316
	.long	4294967180
	.long	248865516
	.long	4294964704
	.long	1031793069
	.long	16
	.long	1235136976
	.long	352
	.long	1031787062
	.long	33
	.long	3469108785
	.long	736
	.long	1031774750
	.long	66
	.long	434566626
	.long	1504
	.long	1031749544
	.long	138
	.long	409513354
	.long	3200
	.long	1031694884
	.long	278
	.long	469318838
	.long	6560
	.long	1031580338
	.long	117
	.long	2656739717
	.long	2752
	.long	1031427731
	.long	161
	.long	4209272497
	.long	3840
	.long	1031256138
	.long	220
	.long	1503406684
	.long	5344
	.long	1031009013
	.long	296
	.long	898753608
	.long	7296
	.long	1030640524
	.long	377
	.long	3047821097
	.long	9440
	.long	1030118178
	.long	115
	.long	597965155
	.long	2752
	.long	1029590586
	.long	125
	.long	2130657997
	.long	3008
	.long	1029136325
	.long	128
	.long	2985836672
	.long	3104
	.long	1028747958
	.long	129
	.long	1840882769
	.long	3136
	.long	1028588843
	.long	129
	.long	1880610449
	.long	3136
	.long	1027959405
	.long	37
	.long	3610530037
	.long	736
	.long	1027254413
	.long	35
	.long	1652890099
	.long	672
	.long	1026842241
	.long	35
	.long	1680728595
	.long	672
	.long	1026409157
	.long	32
	.long	883232000
	.long	576
	.long	1025927149
	.long	11
	.long	3013793531
	.long	128
	.long	1025437730
	.long	11
	.long	3030130939
	.long	128
	.long	1025173450
	.long	11
	.long	3048246139
	.long	128
	.long	1024881649
	.long	9
	.long	1080780633
	.long	64
	.long	1024586127
	.long	5
	.long	1100290997
	.long	32
	.long	1024358427
	.long	4
	.long	2265317348
	.long	0
	.long	1024188222
	.long	5
	.long	1013069973
	.long	64
	.long	1024009220
	.long	3
	.long	3214046675
	.long	32
	.long	1023877660
	.long	2
	.long	77398018
	.long	0
	.long	1023773469
	.long	1
	.long	1116045329
	.long	0
	.long	1023666608
	.long	1
	.long	1239526321
	.long	4294967264
	.long	1023605213
	.long	1
	.long	1124499473
	.long	0
	.long	1023537910
	.long	1
	.long	1129873425
	.long	0
	.long	1023495933
	.long	0
	.long	2147483680
	.long	0
	.long	1023458432
	.zero	16
	.zero	16
	.zero	16
	.long	0
	.long	2147483680
	.long	0
	.long	4261412864
	.long	0
	.long	2147483680
	.long	0
	.long	4261412864
	.long	0
	.long	2147483680
	.long	0
	.long	4261412864
	.long	0
	.long	2147483680
	.long	0
	.long	4261412866
	.long	4294963310
	.long	3253212078
	.long	4294899200
	.long	4261421204
	.long	4294249903
	.long	3915670239
	.long	4282696192
	.long	4288437342
	.long	4294324638
	.long	3572354014
	.long	4283880768
	.long	102410726
	.long	4294132930
	.long	3211076674
	.long	4280403072
	.long	205100163
	.long	1536752
	.long	2121274992
	.long	27330080
	.long	285776417
	.long	4293551978
	.long	3200778922
	.long	4269652544
	.long	339747355
	.long	1651266
	.long	896522274
	.long	29947040
	.long	394731152
	.long	4293594850
	.long	268450114
	.long	4269927328
	.long	448662589
	.long	1758493
	.long	4104050733
	.long	32535616
	.long	503686942
	.long	1322633
	.long	3857173529
	.long	24751936
	.long	561078440
	.long	4294768844
	.long	3475342572
	.long	4291280704
	.long	618264296
	.long	4294601287
	.long	1729250295
	.long	4288014656
	.long	659810038
	.long	11588
	.long	695308516
	.long	247104
	.long	688808604
	.long	4294644069
	.long	889797429
	.long	4288689024
	.long	717183264
	.long	4294724106
	.long	2210442
	.long	4290186976
	.long	747745680
	.long	4294601406
	.long	851608318
	.long	4287687744
	.long	777903402
	.long	4294692090
	.long	2808538490
	.long	4289424640
	.long	807988658
	.long	1118826
	.long	2594093034
	.long	22949984
	.long	838424016
	.long	4294874971
	.long	1650139275
	.long	4293069376
	.long	854038812
	.long	4294882672
	.long	2505294736
	.long	4293204448
	.long	869736289
	.long	4294889743
	.long	2122115167
	.long	4293329888
	.long	885510535
	.long	4294891707
	.long	3202470379
	.long	4293348416
	.long	902140452
	.long	4294898063
	.long	3869028799
	.long	4293463904
	.long	917995812
	.long	235829
	.long	643273221
	.long	5263200
	.long	934450731
	.long	4294950390
	.long	2145827030
	.long	4294592992
	.long	943138559
	.long	4294950269
	.long	1722226125
	.long	4294584384
	.long	951829404
	.long	4294950205
	.long	4250141037
	.long	4294576800
	.long	960518136
	.long	4294949739
	.long	4089359547
	.long	4294559392
	.long	969600563
	.long	4294949520
	.long	2376652752
	.long	4294547296
	.long	978670466
	.long	4294963602
	.long	1667690770
	.long	4294880640
	.long	984952240
	.long	4294964723
	.long	2280512227
	.long	4294905920
	.long	990149472
	.long	4294963785
	.long	4144046745
	.long	4294882112
	.long	994103471
	.long	4294964942
	.long	666618222
	.long	4294909216
	.long	999121827
	.long	4294964278
	.long	1627723350
	.long	4294891680
	.long	1003300588
	.long	4294966833
	.long	908229441
	.long	4294956256
	.long	1007077143
	.long	4294966800
	.long	1974400560
	.long	4294955360
	.long	1008894190
	.long	4294966782
	.long	1018637022
	.long	4294954848
	.long	1010447654
	.long	4294966778
	.long	1303024538
	.long	4294954720
	.long	1011084116
	.long	4294966778
	.long	1142409082
	.long	4294954720
	.long	1013601867
	.long	4294967223
	.long	213484391
	.long	4294965856
	.long	1015721702
	.long	4294967224
	.long	1152664536
	.long	4294965888
	.long	1016546045
	.long	4294967228
	.long	769975324
	.long	4294966016
	.long	1017412215
	.long	4294967232
	.long	381019744
	.long	4294966144
	.long	1018376230
	.long	4294967273
	.long	3619082873
	.long	4294967040
	.long	1019355068
	.long	4294967274
	.long	382189162
	.long	4294967040
	.long	1019883628
	.long	4294967276
	.long	2228335180
	.long	4294967136
	.long	1020467231
	.long	4294967277
	.long	3183063485
	.long	4294967168
	.long	1021058275
	.long	4294967288
	.long	1933836440
	.long	0
	.long	1021513675
	.long	4294967287
	.long	917711943
	.long	4294967264
	.long	1021854083
	.long	4294967288
	.long	1888747672
	.long	0
	.long	1022212089
	.long	4294967292
	.long	2006057052
	.long	0
	.long	1022475209
	.long	4294967292
	.long	1992687708
	.long	0
	.long	1022683590
	.long	4294967294
	.long	4210360382
	.long	0
	.long	1022897311
	.long	4294967294
	.long	4202496062
	.long	0
	.long	1023020102
	.long	4294967295
	.long	901335599
	.long	32
	.long	1023154708
	.long	4294967295
	.long	1017610287
	.long	0
	.long	1023238662
	.long	0
	.long	2147483680
	.long	0
	.long	1023313665
	.zero	16
	.zero	16
	.zero	16
	.size	table_sigmoid, 2048

	.type	table_tanh,%object
	.section	.rodata.tanh,"a",%progbits
	.p2align	2, 0x0
table_tanh:
	.long	66
	.long	1270713410
	.long	704
	.long	1009634629
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798784
	.long	0
	.long	2147483680
	.long	0
	.long	1031798783
	.long	0
	.long	2147483680
	.long	0
	.long	1031798780
	.long	4294967295
	.long	3246804943
	.long	4294967264
	.long	1031798777
	.long	0
	.long	2147483680
	.long	0
	.long	1031798772
	.long	0
	.long	2147483680
	.long	0
	.long	1031798763
	.long	1
	.long	1048434801
	.long	32
	.long	1031798745
	.long	4294967295
	.long	3246423119
	.long	4294967264
	.long	1031798710
	.long	0
	.long	2147483680
	.long	0
	.long	1031798655
	.long	1
	.long	1048769809
	.long	32
	.long	1031798543
	.long	2
	.long	4245279234
	.long	64
	.long	1031798334
	.long	3
	.long	3133495283
	.long	128
	.long	1031797943
	.long	4
	.long	2035092452
	.long	160
	.long	1031797212
	.long	10
	.long	4006878186
	.long	416
	.long	1031795659
	.long	17
	.long	585574241
	.long	704
	.long	1031792945
	.long	4294967175
	.long	2483863351
	.long	4294962112
	.long	1031787354
	.long	12
	.long	1795764076
	.long	512
	.long	1031783164
	.long	17
	.long	586893153
	.long	704
	.long	1031776760
	.long	22
	.long	3656809174
	.long	928
	.long	1031767733
	.long	33
	.long	91376433
	.long	1440
	.long	1031753625
	.long	44
	.long	820752876
	.long	1952
	.long	1031735134
	.long	64
	.long	195906848
	.long	2880
	.long	1031706254
	.long	91
	.long	410284683
	.long	4160
	.long	1031664323
	.long	130
	.long	238766338
	.long	6016
	.long	1031603500
	.long	184
	.long	629291928
	.long	8640
	.long	1031515398
	.long	259
	.long	3494683283
	.long	12384
	.long	1031388038
	.long	4294964536
	.long	2953379288
	.long	4294825184
	.long	1031190621
	.long	114
	.long	677041362
	.long	5408
	.long	1031056677
	.long	135
	.long	3179072823
	.long	6496
	.long	1030894042
	.long	161
	.long	99463345
	.long	7904
	.long	1030680190
	.long	187
	.long	1293492907
	.long	9344
	.long	1030438467
	.long	210
	.long	1495883314
	.long	10656
	.long	1030219242
	.long	225
	.long	2019406225
	.long	11488
	.long	1030071986
	.long	261
	.long	639347669
	.long	13568
	.long	1029676456
	.long	301
	.long	3337422205
	.long	15968
	.long	1029159992
	.long	342
	.long	553695542
	.long	18528
	.long	1028530915
	.long	109
	.long	1993459517
	.long	5248
	.long	1027757534
	.long	114
	.long	732006258
	.long	5568
	.long	1027261155
	.long	118
	.long	535089462
	.long	5888
	.long	1026747923
	.long	121
	.long	1517499145
	.long	6080
	.long	1026114474
	.long	123
	.long	3593635563
	.long	6240
	.long	1025419363
	.long	124
	.long	2556142172
	.long	6272
	.long	1024617019
	.long	123
	.long	3702859275
	.long	6240
	.long	1023695756
	.long	85
	.long	4028042277
	.long	2976
	.long	1022009909
	.long	84
	.long	953798452
	.long	2880
	.long	1020848758
	.long	82
	.long	3362196306
	.long	2656
	.long	1019533043
	.long	80
	.long	1483331568
	.long	2432
	.long	1018111244
	.long	78
	.long	3878598030
	.long	2240
	.long	1016521631
	.long	68
	.long	2898979940
	.long	960
	.long	1014464783
	.long	67
	.long	4217401395
	.long	832
	.long	1012287889
	.long	66
	.long	1270713410
	.long	704
	.long	3157118277
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282432
	.long	0
	.long	2147483680
	.long	0
	.long	3179282431
	.long	0
	.long	2147483680
	.long	0
	.long	3179282428
	.long	4294967295
	.long	1099321295
	.long	4294967264
	.long	3179282425
	.long	0
	.long	2147483680
	.long	0
	.long	3179282420
	.long	0
	.long	2147483680
	.long	0
	.long	3179282411
	.long	1
	.long	3195918449
	.long	32
	.long	3179282393
	.long	4294967295
	.long	1098939471
	.long	4294967264
	.long	3179282358
	.long	0
	.long	2147483680
	.long	0
	.long	3179282303
	.long	1
	.long	3196253457
	.long	32
	.long	3179282191
	.long	2
	.long	4245279234
	.long	64
	.long	3179281982
	.long	3
	.long	986011635
	.long	128
	.long	3179281591
	.long	4
	.long	2035092452
	.long	160
	.long	3179280860
	.long	10
	.long	4006878186
	.long	416
	.long	3179279307
	.long	17
	.long	2733057889
	.long	704
	.long	3179276593
	.long	4294967175
	.long	336379703
	.long	4294962112
	.long	3179271002
	.long	12
	.long	1795764076
	.long	512
	.long	3179266812
	.long	17
	.long	2734376801
	.long	704
	.long	3179260408
	.long	22
	.long	3656809174
	.long	928
	.long	3179251381
	.long	33
	.long	2238860081
	.long	1440
	.long	3179237273
	.long	44
	.long	820752876
	.long	1952
	.long	3179218782
	.long	64
	.long	195906848
	.long	2880
	.long	3179189902
	.long	91
	.long	2557768331
	.long	4160
	.long	3179147971
	.long	130
	.long	238766338
	.long	6016
	.long	3179087148
	.long	184
	.long	629291928
	.long	8640
	.long	3178999046
	.long	259
	.long	1347199635
	.long	12384
	.long	3178871686
	.long	4294964536
	.long	2953379288
	.long	4294825184
	.long	3178674269
	.long	114
	.long	677041362
	.long	5408
	.long	3178540325
	.long	135
	.long	1031589175
	.long	6496
	.long	3178377690
	.long	161
	.long	2246946993
	.long	7904
	.long	3178163838
	.long	187
	.long	3440976555
	.long	9344
	.long	3177922115
	.long	210
	.long	1495883314
	.long	10656
	.long	3177702890
	.long	225
	.long	4166889873
	.long	11488
	.long	3177555634
	.long	261
	.long	2786831317
	.long	13568
	.long	3177160104
	.long	301
	.long	1189938557
	.long	15968
	.long	3176643640
	.long	342
	.long	553695542
	.long	18528
	.long	3176014563
	.long	109
	.long	4140943165
	.long	5248
	.long	3175241182
	.long	114
	.long	732006258
	.long	5568
	.long	3174744803
	.long	118
	.long	535089462
	.long	5888
	.long	3174231571
	.long	121
	.long	3664982793
	.long	6080
	.long	3173598122
	.long	123
	.long	1446151915
	.long	6240
	.long	3172903011
	.long	124
	.long	2556142172
	.long	6272
	.long	3172100667
	.long	123
	.long	1555375627
	.long	6240
	.long	3171179404
	.long	85
	.long	1880558629
	.long	2976
	.long	3169493557
	.long	84
	.long	953798452
	.long	2880
	.long	3168332406
	.long	82
	.long	3362196306
	.long	2656
	.long	3167016691
	.long	80
	.long	1483331568
	.long	2432
	.long	3165594892
	.long	78
	.long	3878598030
	.long	2240
	.long	3164005279
	.long	68
	.long	2898979940
	.long	960
	.long	3161948431
	.long	67
	.long	2069917747
	.long	832
	.long	3159771537
	.size	table_tanh, 2048

	.section	".note.GNU-stack","",%progbits
