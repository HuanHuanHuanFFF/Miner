.LCPI0_0:
	.word	tanh_atlas
eik_tanh:
	lui	a1, 790528
	add	a1, a0, a1
	srli	a2, a1, 23
	bnez	a2, .LBB0_3
.Lpcrel_hi0:
	auipc	a2, %pcrel_hi(.LCPI0_0)
	lw	a2, %pcrel_lo(.Lpcrel_hi0)(a2)
	srli	a1, a1, 12
	slli	a1, a1, 3
	add	a1, a2, a1
	lw	a3, 0(a1)
	slli	a4, a0, 20
	srli	a4, a4, 24
	srli	a5, a3, 6
	andi	a5, a5, 768
	or	a4, a5, a4
	slli	a5, a0, 5
	slli	a4, a4, 3
	add	a2, a2, a4
	lbu	a2, 7(a2)
	lui	a4, 966656
	add	a5, a3, a5
	srai	a3, a3, 16
	sub	a5, a5, a2
	mul	a2, a5, a3
	slli	a3, a2, 12
	add	a3, a3, a4
	srli	a3, a3, 27
	li	a4, 27
	bgeu	a3, a4, .LBB0_3
	lw	a1, 4(a1)
	lui	a3, 1044480
	or	a1, a1, a3
	srli	a2, a2, 20
	add	a0, a0, a1
	add	a0, a2, a0
	ret
.LBB0_3:
	li	a0, 0
	ret
