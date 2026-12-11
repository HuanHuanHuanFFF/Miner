	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	pair_tanh
	.p2align	2
	.type	pair_tanh,@function
pair_tanh:
	slli	a1, a0, 1
	srli	a1, a1, 1
	lui	a2, 800768
	add	a1, a1, a2
	srli	a2, a1, 26
	beqz	a2, .LBB0_2
	li	a0, 0
	li	a1, 0
	ret
.LBB0_2:
	srli	a1, a1, 23
	slli	a0, a0, 9
	lui	a2, 2048
	lui	a3, 2
	lui	a4, 482
	lui	a5, 16448
	srli	a0, a0, 9
	or	a0, a0, a2
	lui	a2, 88
	addi	a1, a1, 1
	addi	a3, a3, -215
	sll	a0, a0, a1
	mulhu	a1, a0, a0
	mulhu	a3, a1, a3
	or	a3, a3, a4
	lui	a4, 6748
	addi	a2, a2, -1489
	addi	a4, a4, 2
	mulhu	a2, a1, a2
	add	a2, a2, a4
	lui	a4, 143922
	addi	a5, a5, 1028
	mulhu	a3, a1, a3
	add	a3, a3, a5
	lui	a5, 115138
	addi	a5, a5, -996
	mulhu	a2, a1, a2
	add	a2, a2, a5
	lui	a5, 262144
	addi	a4, a4, 803
	mulhu	a3, a1, a3
	add	a3, a3, a4
	lui	a4, 493448
	addi	a4, a4, -1928
	mulhu	a2, a1, a2
	add	a2, a2, a4
	mulhu	a3, a1, a3
	mulhu	a1, a1, a2
	add	a3, a3, a5
	add	a1, a1, a5
	mulhu	a0, a3, a0
	slli	a0, a0, 1
	ret
.Lfunc_end0:
	.size	pair_tanh, .Lfunc_end0-pair_tanh

	.globl	pair_sigmoid
	.p2align	2
	.type	pair_sigmoid,@function
pair_sigmoid:
	slli	a1, a0, 1
	srli	a1, a1, 1
	lui	a2, 798720
	add	a1, a1, a2
	srli	a2, a1, 26
	beqz	a2, .LBB1_2
	li	a0, 0
	li	a1, 0
	ret
.LBB1_2:
	srli	a1, a1, 23
	slli	a0, a0, 9
	lui	a2, 2048
	lui	a3, 2
	lui	a4, 482
	lui	a5, 16448
	srli	a0, a0, 9
	or	a0, a0, a2
	lui	a2, 88
	addi	a1, a1, 1
	addi	a3, a3, -215
	sll	a0, a0, a1
	mulhu	a1, a0, a0
	mulhu	a3, a1, a3
	or	a3, a3, a4
	lui	a4, 6748
	addi	a2, a2, -1489
	addi	a4, a4, 2
	mulhu	a2, a1, a2
	add	a2, a2, a4
	lui	a4, 143922
	addi	a5, a5, 1028
	mulhu	a3, a1, a3
	add	a3, a3, a5
	lui	a5, 115138
	addi	a5, a5, -996
	mulhu	a2, a1, a2
	add	a2, a2, a5
	lui	a5, 262144
	addi	a4, a4, 803
	mulhu	a3, a1, a3
	add	a3, a3, a4
	lui	a4, 493448
	addi	a4, a4, -1928
	mulhu	a2, a1, a2
	add	a2, a2, a4
	mulhu	a3, a1, a3
	mulhu	a1, a1, a2
	add	a3, a3, a5
	add	a1, a1, a5
	mulhu	a0, a3, a0
	slli	a0, a0, 1
	ret
.Lfunc_end1:
	.size	pair_sigmoid, .Lfunc_end1-pair_sigmoid

	.section	".note.GNU-stack","",@progbits
