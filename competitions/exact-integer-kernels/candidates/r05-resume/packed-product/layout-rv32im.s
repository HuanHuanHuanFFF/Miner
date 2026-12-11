eik_exp:
	lui	a1, 264192
	add	a1, a0, a1
	srli	a2, a1, 23
	bnez	a2, .LBB0_3
	srli	a2, a1, 13
.Lpcrel_hi0:
	auipc	a3, %pcrel_hi(.LCPI0_0)
	slli	a4, a0, 19
.Lpcrel_hi1:
	auipc	a5, %pcrel_hi(.LCPI0_1)
	srli	a1, a0, 1
	add	a1, a1, a0
	slli	a6, a0, 5
	lw	a0, %pcrel_lo(.Lpcrel_hi1)(a5)
	slli	a2, a2, 3
	lw	a3, %pcrel_lo(.Lpcrel_hi0)(a3)
	srli	a4, a4, 23
	add	a0, a0, a4
	lbu	a4, 0(a0)
	add	a0, a3, a2
	lw	a2, 0(a0)
	lui	a3, 901120
	sub	a4, a4, a6
	slli	a5, a1, 20
	add	a5, a2, a5
	slli	a2, a2, 16
	srli	a2, a2, 16
	mul	a2, a4, a2
	add	a2, a5, a2
	slli	a4, a2, 12
	add	a3, a4, a3
	srli	a3, a3, 27
	li	a4, 23
	bgeu	a3, a4, .LBB0_3
	lw	a0, 4(a0)
	srli	a2, a2, 20
	sub	a1, a1, a0
	sub	a0, a2, a1
	ret
.LBB0_3:
	li	a0, 0
	ret
