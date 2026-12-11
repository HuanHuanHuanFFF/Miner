	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	rp_sigmoid
	.p2align	2
	.type	rp_sigmoid,@function
rp_sigmoid:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 2
	li	a1, 0
	bltu	a3, a2, .LBB0_4
	andi	a3, a2, 1
	bnez	a3, .LBB0_4
	slli	a1, a0, 9
	srli	a1, a1, 9
	lui	a3, 1048240
	add	a1, a1, a3
	srli	a3, a1, 15
	beqz	a3, .LBB0_5
	li	a1, 0
.LBB0_4:
	mv	a0, a1
	ret
.LBB0_5:
	slli	a2, a2, 1
	srli	a1, a1, 13
	lui	a3, 2
	srli	a4, a0, 28
	li	a5, 20
	lui	a6, %hi(rows)
	addi	a6, a6, %lo(rows)
	li	a7, 1
	or	a1, a2, a1
	addi	a3, a3, -1
	andi	a4, a4, 8
	and	a2, a0, a3
	or	a1, a1, a4
	mul	a1, a1, a5
	add	a1, a6, a1
	lw	a4, 0(a1)
	lw	a5, 4(a1)
	lw	a6, 16(a1)
	lw	t0, 8(a1)
	lw	a1, 12(a1)
	srli	t1, a5, 16
	srai	t2, a6, 13
	mul	t2, t2, a2
	add	a1, t2, a1
	addi	t2, t1, -1
	sll	a7, a7, t2
	srli	t2, a0, 31
	srai	a0, a0, 31
	slli	a5, a5, 16
	and	a6, a6, a3
	srli	a5, a5, 16
	mul	a6, a6, a2
	srli	a6, a6, 13
	add	a1, a1, a6
	addi	a6, t1, -8
	mul	a5, a5, a2
	add	a7, a7, t0
	andi	t0, a5, 255
	srli	a5, a5, 8
	and	a3, a1, a3
	srai	a1, a1, 13
	sll	a6, t0, a6
	mul	a1, a1, a2
	mul	a2, a3, a2
	add	a6, a7, a6
	srli	a2, a2, 13
	add	a1, a6, a1
	add	a1, a1, a2
	sra	a1, a1, t1
	add	a1, a1, a5
	xor	a0, a1, a0
	add	a1, a4, t2
	add	a0, a1, a0
	ret
.Lfunc_end0:
	.size	rp_sigmoid, .Lfunc_end0-rp_sigmoid

	.globl	rp_tanh
	.p2align	2
	.type	rp_tanh,@function
rp_tanh:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 2
	li	a1, 0
	bltu	a3, a2, .LBB1_4
	andi	a3, a2, 1
	bnez	a3, .LBB1_4
	slli	a1, a0, 9
	srli	a1, a1, 9
	lui	a3, 1048240
	add	a1, a1, a3
	srli	a3, a1, 15
	beqz	a3, .LBB1_5
	li	a1, 0
.LBB1_4:
	mv	a0, a1
	ret
.LBB1_5:
	slli	a2, a2, 1
	srli	a1, a1, 13
	lui	a3, 2
	li	a4, 20
	lui	a5, %hi(rows)
	addi	a5, a5, %lo(rows)
	li	a6, 1
	or	a1, a2, a1
	addi	a3, a3, -1
	and	a2, a0, a3
	addi	a1, a1, 16
	mul	a1, a1, a4
	add	a1, a5, a1
	lw	a4, 0(a1)
	lw	a5, 4(a1)
	lw	a7, 16(a1)
	lw	t0, 8(a1)
	lw	a1, 12(a1)
	srli	t1, a5, 16
	srai	t2, a7, 13
	mul	t2, t2, a2
	add	a1, t2, a1
	addi	t2, t1, -1
	sll	a6, a6, t2
	slli	a5, a5, 16
	and	a7, a7, a3
	srli	a5, a5, 16
	mul	a7, a7, a2
	srli	a7, a7, 13
	add	a1, a1, a7
	addi	a7, t1, -8
	mul	a5, a5, a2
	add	a6, a6, t0
	andi	t0, a5, 255
	sll	a7, t0, a7
	lui	t0, 524288
	srli	a5, a5, 8
	and	a3, a1, a3
	srai	a1, a1, 13
	add	a4, a5, a4
	mul	a1, a1, a2
	mul	a2, a3, a2
	add	a6, a6, a7
	srli	a2, a2, 13
	add	a1, a6, a1
	add	a1, a1, a2
	sra	a1, a1, t1
	add	a1, a4, a1
	and	a0, a0, t0
	or	a0, a1, a0
	ret
.Lfunc_end1:
	.size	rp_tanh, .Lfunc_end1-rp_tanh

	.globl	rp_exp
	.p2align	2
	.type	rp_exp,@function
rp_exp:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 2
	li	a1, 0
	bltu	a3, a2, .LBB2_4
	andi	a3, a2, 1
	bnez	a3, .LBB2_4
	slli	a1, a0, 9
	srli	a1, a1, 9
	lui	a3, 1048240
	add	a1, a1, a3
	srli	a3, a1, 15
	beqz	a3, .LBB2_5
	li	a1, 0
.LBB2_4:
	mv	a0, a1
	ret
.LBB2_5:
	slli	a2, a2, 1
	srli	a1, a1, 13
	lui	a3, 2
	srli	a4, a0, 28
	li	a5, 20
	lui	a6, %hi(rows)
	addi	a6, a6, %lo(rows)
	li	a7, 1
	addi	a3, a3, -1
	andi	a4, a4, 8
	and	t0, a0, a3
	add	a1, a4, a1
	add	a1, a1, a2
	mul	a1, a1, a5
	add	a1, a1, a6
	lw	a2, 480(a1)
	lw	a4, 484(a1)
	lw	a5, 496(a1)
	lw	a6, 488(a1)
	lw	a1, 492(a1)
	srli	t1, a4, 16
	srai	t2, a5, 13
	mul	t2, t2, t0
	add	a1, t2, a1
	addi	t2, t1, -1
	sll	a7, a7, t2
	srli	t2, a0, 31
	srai	a0, a0, 31
	slli	a4, a4, 16
	and	a5, a5, a3
	srli	a4, a4, 16
	mul	a5, a5, t0
	srli	a5, a5, 13
	add	a1, a1, a5
	addi	a5, t1, -8
	mul	a4, a4, t0
	add	a6, a7, a6
	andi	a7, a4, 255
	srli	a4, a4, 8
	and	a3, a1, a3
	srai	a1, a1, 13
	sll	a5, a7, a5
	mul	a1, a1, t0
	mul	a3, a3, t0
	add	a5, a6, a5
	srli	a3, a3, 13
	add	a1, a5, a1
	add	a1, a1, a3
	sra	a1, a1, t1
	add	a1, a1, a4
	xor	a0, a1, a0
	add	a1, a2, t2
	add	a0, a1, a0
	ret
.Lfunc_end2:
	.size	rp_exp, .Lfunc_end2-rp_exp

	.type	rows,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
rows:
	.word	1058176674
	.word	917535
	.word	4294965405
	.word	174092
	.word	4294966946
	.word	1058177676
	.word	917535
	.word	8021
	.word	173413
	.word	4294967044
	.word	1058178679
	.word	983071
	.word	1930
	.word	345626
	.word	4294966808
	.word	1058179682
	.word	983071
	.word	4294953909
	.word	344512
	.word	4294966782
	.word	1061361415
	.word	983133
	.word	4294961227
	.word	4294794890
	.word	4294942263
	.word	1061364385
	.word	917597
	.word	4294963844
	.word	4294856136
	.word	4294954835
	.word	1061367353
	.word	917597
	.word	3989
	.word	4294831181
	.word	4294954850
	.word	1061370320
	.word	983133
	.word	5721
	.word	4294645425
	.word	4294942216
	.word	1054540476
	.word	1048639
	.word	4294952280
	.word	4294262323
	.word	4294965022
	.word	1054538471
	.word	1114175
	.word	4294964541
	.word	4293548126
	.word	4294962670
	.word	1054536466
	.word	983103
	.word	3799
	.word	4294610265
	.word	4294966013
	.word	1054534461
	.word	983103
	.word	5973
	.word	4294607894
	.word	4294966121
	.word	1047765989
	.word	983411
	.word	8609
	.word	358425
	.word	4294867646
	.word	1047754109
	.word	983411
	.word	5257
	.word	159065
	.word	4294867673
	.word	1047742235
	.word	852339
	.word	4294967085
	.word	4294957227
	.word	4294942378
	.word	1047730367
	.word	1048947
	.word	4294947899
	.word	4294488028
	.word	4294767929
	.word	1049685622
	.word	1048811
	.word	29009
	.word	1021702
	.word	4294933140
	.word	1049693158
	.word	917739
	.word	4294959291
	.word	238305
	.word	4294958816
	.word	1049700692
	.word	983275
	.word	4294952096
	.word	442720
	.word	4294950047
	.word	1049708225
	.word	917739
	.word	4294959445
	.word	204175
	.word	4294958758
	.word	1062372902
	.word	1048742
	.word	4294937124
	.word	4294436914
	.word	4294688374
	.word	1062378201
	.word	983205
	.word	6266
	.word	504480
	.word	4294827962
	.word	1062383492
	.word	917669
	.word	5484
	.word	112919
	.word	4294897729
	.word	1062388775
	.word	983205
	.word	4294966651
	.word	4294914907
	.word	4294828250
	.word	1068186766
	.word	917590
	.word	605
	.word	4294767135
	.word	5494
	.word	1068189506
	.word	1048662
	.word	10146
	.word	4294210698
	.word	21841
	.word	1068192247
	.word	983126
	.word	4294965452
	.word	4294610834
	.word	10994
	.word	1068194988
	.word	983126
	.word	13067
	.word	4294632949
	.word	10886
	.word	1078787231
	.word	983450
	.word	4294963301
	.word	4294939593
	.word	209997
	.word	1078800356
	.word	917914
	.word	7232
	.word	196166
	.word	105086
	.word	1078813495
	.word	1114523
	.word	4294944859
	.word	4294023875
	.word	841651
	.word	1078826646
	.word	1048987
	.word	3444
	.word	370074
	.word	421115
	.word	1061117036
	.word	983136
	.word	4294966056
	.word	4294632219
	.word	4294955101
	.word	1061113975
	.word	917600
	.word	5965
	.word	4294787596
	.word	4294961112
	.word	1061110914
	.word	983136
	.word	662
	.word	4294583260
	.word	4294955091
	.word	1061107854
	.word	917600
	.word	4294966097
	.word	4294763141
	.word	4294961106
	.word	1050663597
	.word	983360
	.word	13376
	.word	4294661504
	.word	4294803670
	.word	1050653371
	.word	983359
	.word	2687
	.word	415720
	.word	4294803676
	.word	1050643155
	.word	917823
	.word	4294963640
	.word	44292
	.word	4294885684
	.word	1050632950
	.word	983359
	.word	16315
	.word	4294729454
	.word	4294804093
	.size	rows, 800

	.section	".note.GNU-stack","",@progbits
