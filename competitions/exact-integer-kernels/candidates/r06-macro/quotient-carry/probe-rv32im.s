	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	qc_exp
	.p2align	2
	.type	qc_exp,@function
qc_exp:
	lui	a1, 510
	and	a2, a0, a1
	lui	a3, 128
	li	a1, 0
	bne	a2, a3, .LBB0_8
	slli	a2, a0, 1
	srli	a2, a2, 1
	lui	a3, 798720
	add	a2, a2, a3
	srli	a3, a2, 26
	bnez	a3, .LBB0_8
	srli	a1, a0, 31
	srli	a2, a2, 21
	slli	a3, a1, 5
	or	a2, a2, a3
	li	a3, 20
	mul	a2, a2, a3
	lui	a3, %hi(bank)
	addi	a3, a3, %lo(bank)
	add	a2, a3, a2
	lw	a3, 16(a2)
	beqz	a3, .LBB0_5
	lw	a5, 0(a2)
	lw	a7, 4(a2)
	lw	t0, 8(a2)
	lw	a2, 12(a2)
	slli	a4, a0, 19
	li	a6, 1
	srli	a4, a4, 19
	sll	a6, a6, a3
	addi	t1, a6, -1
	mul	a7, a7, a4
	mul	t0, t0, a4
	add	t2, a7, a5
	srli	a7, t0, 16
	srl	a5, t2, a3
	and	t0, t2, t1
	mul	t1, a5, a7
	bltz	a0, .LBB0_6
	add	t0, t1, t0
	sub	a6, a6, a7
	sltu	a6, t0, a6
	xori	a6, a6, 1
	j	.LBB0_7
.LBB0_5:
	li	a0, 0
	ret
.LBB0_6:
	sltu	a6, t0, t1
	neg	a6, a6
.LBB0_7:
	srli	a3, a3, 8
	srai	a0, a0, 31
	mul	a3, a3, a4
	add	a3, a5, a3
	add	a3, a3, a6
	xor	a0, a3, a0
	add	a1, a2, a1
	add	a1, a1, a0
.LBB0_8:
	mv	a0, a1
	ret
.Lfunc_end0:
	.size	qc_exp, .Lfunc_end0-qc_exp

	.globl	qc_sigmoid
	.p2align	2
	.type	qc_sigmoid,@function
qc_sigmoid:
	lui	a1, 510
	and	a2, a0, a1
	lui	a3, 128
	li	a1, 0
	bne	a2, a3, .LBB1_5
	slli	a2, a0, 1
	srli	a2, a2, 1
	lui	a3, 798720
	add	a2, a2, a3
	srli	a3, a2, 26
	bnez	a3, .LBB1_5
	srli	a1, a0, 31
	srli	a2, a2, 21
	slli	a3, a1, 5
	or	a2, a2, a3
	li	a3, 20
	addi	a2, a2, 64
	mul	a3, a2, a3
	lui	a2, %hi(bank)
	addi	a2, a2, %lo(bank)
	add	a3, a2, a3
	lw	a2, 16(a3)
	beqz	a2, .LBB1_4
	lw	a4, 0(a3)
	lw	a5, 4(a3)
	lw	a6, 8(a3)
	lw	a3, 12(a3)
	slli	a7, a0, 19
	srli	t0, a2, 8
	srli	a7, a7, 19
	mul	t0, t0, a7
	mul	a5, a5, a7
	mul	a6, a6, a7
	li	a7, -1
	srai	a0, a0, 31
	sll	a7, a7, a2
	not	a7, a7
	add	a4, a5, a4
	srli	a5, a6, 16
	srl	a2, a4, a2
	and	a4, a4, a7
	mul	a5, a2, a5
	add	a2, a2, t0
	sltu	a4, a4, a5
	sub	a2, a2, a4
	xor	a0, a2, a0
	add	a1, a3, a1
	add	a0, a1, a0
	ret
.LBB1_4:
	li	a1, 0
.LBB1_5:
	mv	a0, a1
	ret
.Lfunc_end1:
	.size	qc_sigmoid, .Lfunc_end1-qc_sigmoid

	.globl	qc_tanh
	.p2align	2
	.type	qc_tanh,@function
qc_tanh:
	lui	a1, 510
	and	a2, a0, a1
	lui	a3, 128
	li	a1, 0
	bne	a2, a3, .LBB2_4
	slli	a2, a0, 1
	srli	a2, a2, 1
	lui	a3, 798720
	add	a2, a2, a3
	srli	a3, a2, 26
	bnez	a3, .LBB2_4
	srli	a2, a2, 21
	li	a1, 20
	addi	a2, a2, 128
	mul	a2, a2, a1
	lui	a1, %hi(bank)
	addi	a1, a1, %lo(bank)
	add	a2, a1, a2
	lw	a1, 16(a2)
	beqz	a1, .LBB2_4
	lw	a3, 0(a2)
	lw	a4, 4(a2)
	lw	a5, 8(a2)
	lw	a2, 12(a2)
	slli	a6, a0, 19
	srli	a7, a1, 8
	srli	a6, a6, 19
	mul	a7, a7, a6
	mul	a4, a4, a6
	mul	a5, a5, a6
	li	a6, -1
	add	a2, a2, a7
	lui	a7, 524288
	sll	a6, a6, a1
	not	a6, a6
	add	a3, a4, a3
	srli	a5, a5, 16
	srl	a1, a3, a1
	and	a3, a3, a6
	mul	a4, a1, a5
	add	a1, a2, a1
	sltu	a2, a3, a4
	sub	a1, a1, a2
	and	a0, a0, a7
	or	a1, a1, a0
.LBB2_4:
	mv	a0, a1
	ret
.Lfunc_end2:
	.size	qc_tanh, .Lfunc_end2-qc_tanh

	.type	bank,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
bank:
	.word	878234
	.word	270994
	.word	1024
	.word	1065636420
	.word	23
	.word	8105254
	.word	273119
	.word	1024
	.word	1065704433
	.word	23
	.word	2236377
	.word	275262
	.word	1024
	.word	1065772981
	.word	23
	.word	1596801
	.word	277421
	.word	1024
	.word	1065842066
	.word	23
	.word	3375375
	.word	280143
	.word	1024
	.word	1065929184
	.word	22
	.word	1424619
	.word	284555
	.word	1024
	.word	1066070356
	.word	22
	.word	13128
	.word	289036
	.word	1024
	.word	1066213751
	.word	22
	.word	3376946
	.word	293585
	.word	1024
	.word	1066359403
	.word	22
	.word	1129084
	.word	299378
	.word	1024
	.word	1066544699
	.word	21
	.word	571372
	.word	308881
	.word	1024
	.word	1066848804
	.word	21
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.word	83708
	.word	507166
	.word	1024
	.word	1064805306
	.word	23
	.word	3985911
	.word	503219
	.word	1024
	.word	1064679009
	.word	23
	.word	718315
	.word	499303
	.word	1024
	.word	1064553694
	.word	23
	.word	4111881
	.word	495417
	.word	1024
	.word	1064429355
	.word	23
	.zero	20
	.word	3599360
	.word	482997
	.word	1024
	.word	1064031896
	.word	22
	.word	1303029
	.word	475508
	.word	1024
	.word	1063792274
	.word	22
	.word	3253020
	.word	468137
	.word	1024
	.word	1063556368
	.word	22
	.word	661254
	.word	459082
	.word	1024
	.word	1063266621
	.word	21
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.word	11862360
	.word	262072
	.word	34
	.word	1057103859
	.word	24
	.word	6489742
	.word	262033
	.word	42
	.word	1057136616
	.word	24
	.word	13748555
	.word	261988
	.word	50
	.word	1057169367
	.word	24
	.word	127464
	.word	261933
	.word	58
	.word	1057202113
	.word	24
	.word	1600769
	.word	261855
	.word	68
	.word	1057243034
	.word	23
	.word	5808927
	.word	261703
	.word	84
	.word	1057308479
	.word	23
	.word	2426280
	.word	261520
	.word	100
	.word	1057373883
	.word	23
	.word	392366
	.word	261305
	.word	116
	.word	1057439237
	.word	23
	.word	905464
	.word	521983
	.word	272
	.word	1057520847
	.word	23
	.word	1199846
	.word	520776
	.word	335
	.word	1057651197
	.word	23
	.word	1923358
	.word	519319
	.word	399
	.word	1057781214
	.word	23
	.word	3555482
	.word	517617
	.word	462
	.word	1057910836
	.word	23
	.zero	20
	.zero	20
	.word	939140
	.word	504786
	.word	790
	.word	1058582488
	.word	22
	.word	3876676
	.word	498271
	.word	912
	.word	1058833287
	.word	22
	.word	250419
	.word	488969
	.word	1063
	.word	1059141865
	.word	21
	.word	259931
	.word	471658
	.word	1298
	.word	1059622413
	.word	21
	.zero	20
	.word	1460941
	.word	429827
	.word	1739
	.word	1060525273
	.word	21
	.zero	20
	.zero	20
	.zero	20
	.word	1949457
	.word	506009
	.word	5893
	.word	1062998764
	.word	21
	.zero	20
	.zero	20
	.zero	20
	.word	1306336
	.word	424188
	.word	31067
	.word	1064917724
	.word	22
	.zero	20
	.word	2716861
	.word	348488
	.word	129704
	.word	1065265637
	.word	23
	.word	4302356
	.word	258104
	.word	261134
	.word	1065320891
	.word	24
	.zero	20
	.word	7669208
	.word	262072
	.word	17
	.word	1056686106
	.word	23
	.word	2294214
	.word	262034
	.word	21
	.word	1056620592
	.word	23
	.word	1165902
	.word	261988
	.word	25
	.word	1056555089
	.word	23
	.word	4313536
	.word	261934
	.word	29
	.word	1056489599
	.word	23
	.word	3699550
	.word	261855
	.word	34
	.word	1056407757
	.word	22
	.word	3710865
	.word	261703
	.word	42
	.word	1056276866
	.word	22
	.word	329472
	.word	261520
	.word	50
	.word	1056146058
	.word	22
	.word	2490021
	.word	261305
	.word	58
	.word	1056015351
	.word	22
	.zero	20
	.word	3297510
	.word	520776
	.word	168
	.word	1055591431
	.word	22
	.zero	20
	.word	1458738
	.word	517617
	.word	231
	.word	1055072152
	.word	22
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.word	936877
	.word	429827
	.word	869
	.word	1049843278
	.word	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.word	218228
	.word	516206
	.word	261134
	.word	1065288566
	.word	24
	.word	30622788
	.word	380739
	.word	523544
	.word	1065329403
	.word	25
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.size	bank, 3200

	.section	".note.GNU-stack","",@progbits
