	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	wc_tanh_pair
	.p2align	2
	.type	wc_tanh_pair,@function
wc_tanh_pair:
	slli	a1, a0, 1
	lui	a2, 476407
	lui	a3, 472851
	addi	a2, a2, 1142
	addi	a3, a3, 1861
	sltu	a2, a1, a2
	sltu	a1, a3, a1
	sub	a0, a0, a1
	addi	a2, a2, -1
	or	a0, a2, a0
	ret
.Lfunc_end0:
	.size	wc_tanh_pair, .Lfunc_end0-wc_tanh_pair

	.globl	wc_tanh_tree
	.p2align	2
	.type	wc_tanh_tree,@function
wc_tanh_tree:
	slli	a1, a0, 1
	lui	a2, 476407
	addi	a2, a2, 1142
	bgeu	a1, a2, .LBB1_2
	lui	a2, 472851
	addi	a2, a2, 1861
	sltu	a1, a2, a1
	sub	a0, a0, a1
	ret
.LBB1_2:
	lui	a2, 478159
	addi	a2, a2, -397
	bltu	a2, a1, .LBB1_4
	lui	a2, 477404
	addi	a2, a2, -1587
	sltu	a1, a2, a1
	sub	a0, a0, a1
	addi	a0, a0, -2
	ret
.LBB1_4:
	srli	a2, a1, 24
	li	a3, 116
	bltu	a3, a2, .LBB1_6
	lui	a2, 478781
	addi	a2, a2, -181
	sltu	a1, a2, a1
	sub	a0, a0, a1
	addi	a0, a0, -4
	ret
.LBB1_6:
	li	a0, -1
	ret
.Lfunc_end1:
	.size	wc_tanh_tree, .Lfunc_end1-wc_tanh_tree

	.globl	wc_tanh_reassoc
	.p2align	2
	.type	wc_tanh_reassoc,@function
wc_tanh_reassoc:
	slli	a1, a0, 1
	lui	a2, 476407
	addi	a2, a2, 1142
	bgeu	a1, a2, .LBB2_2
	lui	a2, 472851
	addi	a2, a2, 1862
	sltu	a1, a1, a2
	add	a0, a0, a1
	addi	a0, a0, -1
	ret
.LBB2_2:
	lui	a2, 478159
	addi	a2, a2, -397
	bltu	a2, a1, .LBB2_4
	lui	a2, 477404
	addi	a2, a2, -1586
	sltu	a1, a1, a2
	add	a0, a0, a1
	addi	a0, a0, -3
	ret
.LBB2_4:
	srli	a2, a1, 24
	li	a3, 116
	bltu	a3, a2, .LBB2_6
	lui	a2, 478781
	addi	a2, a2, -180
	sltu	a1, a1, a2
	add	a0, a0, a1
	addi	a0, a0, -5
	ret
.LBB2_6:
	li	a0, -1
	ret
.Lfunc_end2:
	.size	wc_tanh_reassoc, .Lfunc_end2-wc_tanh_reassoc

	.globl	wc_sigmoid_mirror
	.p2align	2
	.type	wc_sigmoid_mirror,@function
wc_sigmoid_mirror:
	slli	a2, a0, 1
	srli	a2, a2, 24
	li	a3, 102
	lui	a1, 258048
	bgeu	a3, a2, .LBB3_3
	li	a1, 115
	bltu	a1, a2, .LBB3_4
	srai	a1, a0, 31
	lui	a3, 2048
	addi	a3, a3, -1
	and	a0, a0, a3
	add	a0, a0, a3
	lui	a3, 516096
	sub	a2, a1, a2
	addi	a2, a2, 127
	xor	a0, a0, a1
	sra	a0, a0, a2
	addi	a3, a3, 1
	add	a0, a0, a3
	srli	a1, a0, 1
.LBB3_3:
	mv	a0, a1
	ret
.LBB3_4:
	li	a0, -1
	ret
.Lfunc_end3:
	.size	wc_sigmoid_mirror, .Lfunc_end3-wc_sigmoid_mirror

	.globl	wc_sigmoid_unsigned
	.p2align	2
	.type	wc_sigmoid_unsigned,@function
wc_sigmoid_unsigned:
	slli	a2, a0, 1
	srli	a2, a2, 24
	li	a3, 102
	lui	a1, 258048
	bgeu	a3, a2, .LBB4_3
	li	a1, 115
	bltu	a1, a2, .LBB4_4
	srai	a1, a0, 31
	lui	a3, 2048
	addi	a3, a3, -1
	and	a0, a0, a3
	add	a0, a0, a3
	lui	a3, 4096
	sub	a2, a1, a2
	xor	a0, a0, a1
	lui	a1, 516096
	addi	a1, a1, 1
	addi	a2, a2, 127
	add	a0, a0, a3
	srl	a3, a3, a2
	srl	a0, a0, a2
	sub	a3, a3, a1
	sub	a0, a0, a3
	srli	a1, a0, 1
.LBB4_3:
	mv	a0, a1
	ret
.LBB4_4:
	li	a0, -1
	ret
.Lfunc_end4:
	.size	wc_sigmoid_unsigned, .Lfunc_end4-wc_sigmoid_unsigned

	.section	".note.GNU-stack","",@progbits
