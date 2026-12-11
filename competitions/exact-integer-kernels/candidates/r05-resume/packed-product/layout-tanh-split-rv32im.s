.LCPI0_0:
	.word	tanh_atlas
eik_tanh:
	lui	a2, 790528
	add	a2, a0, a2
	srli	a1, a2, 23
	bnez	a1, .LBB0_8
	srli	a1, a2, 20
	bnez	a1, .LBB0_3
.Lpcrel_hi0:
	auipc	a1, %pcrel_hi(.LCPI0_0)
	lw	a3, %pcrel_lo(.Lpcrel_hi0)(a1)
	srli	a2, a2, 11
	slli	a1, a2, 3
	add	a1, a3, a1
	lw	a2, 0(a1)
	slli	a4, a0, 21
	srli	a4, a4, 25
	srli	a5, a2, 7
	andi	a5, a5, 128
	or	a4, a5, a4
	slli	a5, a0, 5
	slli	a4, a4, 3
	add	a3, a3, a4
	lbu	a3, 7(a3)
	lui	a4, 999424
	add	a5, a2, a5
	srai	a2, a2, 16
	sub	a5, a5, a3
	mul	a2, a5, a2
	slli	a3, a2, 12
	add	a3, a3, a4
	srli	a3, a3, 27
	li	a4, 29
	bltu	a3, a4, .LBB0_5
	j	.LBB0_8
.LBB0_3:
	srli	a4, a2, 21
	li	a1, 2
	srli	a3, a0, 4
	bltu	a1, a4, .LBB0_6
.Lpcrel_hi1:
	auipc	a1, %pcrel_hi(.LCPI0_0)
	lw	a4, %pcrel_lo(.Lpcrel_hi1)(a1)
	srli	a2, a2, 12
	addi	a1, a2, 256
	slli	a1, a1, 3
	add	a1, a4, a1
	lw	a2, 0(a1)
	andi	a3, a3, 255
	srli	a5, a2, 6
	andi	a5, a5, 768
	or	a3, a5, a3
	slli	a5, a0, 5
	slli	a3, a3, 3
	add	a3, a4, a3
	lbu	a3, 7(a3)
	lui	a4, 966656
	add	a5, a2, a5
	srai	a2, a2, 16
	sub	a5, a5, a3
	mul	a2, a5, a2
	slli	a3, a2, 12
	add	a3, a3, a4
	srli	a3, a3, 27
	li	a4, 26
	bltu	a4, a3, .LBB0_8
.LBB0_5:
	lw	a1, 4(a1)
	lui	a3, 1044480
	or	a1, a1, a3
	srli	a2, a2, 20
	add	a0, a0, a1
	add	a0, a2, a0
	ret
.LBB0_6:
.Lpcrel_hi2:
	auipc	a4, %pcrel_hi(.LCPI0_0)
	lw	a4, %pcrel_lo(.Lpcrel_hi2)(a4)
	srli	a2, a2, 13
	addi	a2, a2, 1024
	slli	a2, a2, 3
	add	a2, a4, a2
	lw	a5, 0(a2)
	andi	a3, a3, 511
	srli	a6, a5, 5
	andi	a6, a6, 512
	or	a3, a3, a6
	addi	a3, a3, 1024
	slli	a3, a3, 3
	add	a3, a4, a3
	lbu	a3, 7(a3)
	slli	a4, a0, 4
	srai	a6, a5, 16
	add	a4, a5, a4
	sub	a4, a4, a3
	mul	a3, a4, a6
	slli	a4, a3, 13
	lui	a5, 917504
	add	a4, a4, a5
	srli	a4, a4, 30
	bltu	a1, a4, .LBB0_8
	lw	a1, 4(a2)
	lui	a2, 1044480
	or	a1, a1, a2
	srli	a3, a3, 19
	add	a0, a0, a1
	add	a0, a3, a0
	ret
.LBB0_8:
	li	a0, 0
	ret
