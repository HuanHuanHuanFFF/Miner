eik_exp:
	lui	a1, 264192
	add	a1, a0, a1
	srli	a2, a1, 23
	bnez	a2, .LBB0_3
	srli	a1, a1, 11
.Lpcrel_hi0:
	auipc	a2, %pcrel_hi(.LCPI0_0)
	slli	a3, a0, 21
.Lpcrel_hi1:
	auipc	a4, %pcrel_hi(.LCPI0_1)
	slli	a5, a0, 5
	lw	a0, %pcrel_lo(.Lpcrel_hi0)(a2)
	slli	a1, a1, 3
	lw	a2, %pcrel_lo(.Lpcrel_hi1)(a4)
	srli	a3, a3, 25
	add	a0, a0, a1
	lw	a1, 0(a0)
	add	a2, a2, a3
	lbu	a2, 0(a2)
	lui	a3, 966656
	sub	a4, a1, a5
	srli	a1, a1, 16
	add	a2, a4, a2
	mul	a1, a2, a1
	slli	a2, a1, 12
	add	a2, a2, a3
	srli	a2, a2, 27
	li	a3, 27
	bgeu	a2, a3, .LBB0_3
	lw	a0, 4(a0)
	srli	a1, a1, 20
	add	a0, a0, a1
	ret
.LBB0_3:
	li	a0, 0
	ret
