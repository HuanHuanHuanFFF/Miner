	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	wc_tanh_max_hit_first
	.p2align	2
	.type	wc_tanh_max_hit_first,@function
wc_tanh_max_hit_first:
	slli	a1, a0, 1
	lui	a2, 478159
	addi	a2, a2, -397
	bltu	a2, a1, .LBB0_3
	lui	a2, 476407
	addi	a2, a2, 1142
	bgeu	a1, a2, .LBB0_6
	lui	a2, 472851
	addi	a2, a2, 1861
	sltu	a1, a2, a1
	sub	a0, a0, a1
	ret
.LBB0_3:
	srli	a2, a1, 24
	li	a3, 116
	bltu	a3, a2, .LBB0_8
	lui	a2, 478781
	addi	a2, a2, -181
	bltu	a2, a1, .LBB0_9
	addi	a0, a0, -4
	ret
.LBB0_6:
	lui	a2, 477404
	addi	a2, a2, -1587
	bltu	a2, a1, .LBB0_10
	addi	a0, a0, -2
	ret
.LBB0_8:
	li	a0, -1
	ret
.LBB0_9:
	addi	a0, a0, -5
	ret
.LBB0_10:
	addi	a0, a0, -3
	ret
.Lfunc_end0:
	.size	wc_tanh_max_hit_first, .Lfunc_end0-wc_tanh_max_hit_first

	.globl	wc_tanh_wide_proxy_first
	.p2align	2
	.type	wc_tanh_wide_proxy_first,@function
wc_tanh_wide_proxy_first:
	slli	a1, a0, 1
	lui	a2, 472851
	addi	a2, a2, 1861
	bltu	a2, a1, .LBB1_2
	ret
.LBB1_2:
	srli	a2, a1, 24
	li	a3, 116
	bltu	a3, a2, .LBB1_5
	lui	a2, 476407
	addi	a2, a2, 1141
	bltu	a2, a1, .LBB1_6
	addi	a0, a0, -1
	ret
.LBB1_5:
	li	a0, -1
	ret
.LBB1_6:
	lui	a2, 478159
	addi	a2, a2, -397
	bltu	a2, a1, .LBB1_9
	lui	a2, 477404
	addi	a2, a2, -1587
	bltu	a2, a1, .LBB1_11
	addi	a0, a0, -2
	ret
.LBB1_9:
	lui	a2, 478781
	addi	a2, a2, -181
	bltu	a2, a1, .LBB1_12
	addi	a0, a0, -4
	ret
.LBB1_11:
	addi	a0, a0, -3
	ret
.LBB1_12:
	addi	a0, a0, -5
	ret
.Lfunc_end1:
	.size	wc_tanh_wide_proxy_first, .Lfunc_end1-wc_tanh_wide_proxy_first

	.globl	wc_tanh_ten_instruction_prefix_first
	.p2align	2
	.type	wc_tanh_ten_instruction_prefix_first,@function
wc_tanh_ten_instruction_prefix_first:
	slli	a1, a0, 1
	lui	a2, 476407
	addi	a2, a2, 1142
	bgeu	a1, a2, .LBB2_2
	lui	a2, 472851
	addi	a2, a2, 1861
	sltu	a1, a2, a1
	sub	a0, a0, a1
	ret
.LBB2_2:
	lui	a2, 477404
	addi	a2, a2, -1587
	bltu	a2, a1, .LBB2_4
	addi	a0, a0, -2
	ret
.LBB2_4:
	lui	a2, 478781
	addi	a2, a2, -181
	bltu	a2, a1, .LBB2_7
	lui	a2, 478159
	addi	a2, a2, -397
	bltu	a2, a1, .LBB2_8
	addi	a0, a0, -3
	ret
.LBB2_7:
	srli	a1, a1, 24
	sltiu	a1, a1, 117
	addi	a0, a0, -5
	addi	a1, a1, -1
	or	a0, a1, a0
	ret
.LBB2_8:
	addi	a0, a0, -4
	ret
.Lfunc_end2:
	.size	wc_tanh_ten_instruction_prefix_first, .Lfunc_end2-wc_tanh_ten_instruction_prefix_first

	.section	".note.GNU-stack","",@progbits
