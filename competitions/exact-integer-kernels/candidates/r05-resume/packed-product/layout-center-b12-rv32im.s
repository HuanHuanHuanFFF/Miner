eik_exp:
	lui	a1, 264192
	add	a1, a0, a1
	srli	a2, a1, 23
	bnez	a2, .LBB0_3
.Lpcrel_hi0:
	auipc	a2, %pcrel_hi(.LCPI0_0)
	srli	a1, a1, 10
	not	a0, a0
.Lpcrel_hi1:
	auipc	a3, %pcrel_hi(.LCPI0_1)
	lw	a2, %pcrel_lo(.Lpcrel_hi0)(a2)
	andi	a1, a1, -4
	slli	a0, a0, 20
	lw	a3, %pcrel_lo(.Lpcrel_hi1)(a3)
	srli	a4, a0, 20
	add	a1, a2, a1
	srli	a0, a4, 4
	add	a0, a3, a0
	lbu	a2, 0(a0)
	lui	a3, 8
	lw	a0, 0(a1)
	slli	a4, a4, 4
	add	a2, a4, a2
	lui	a4, 901120
	add	a3, a0, a3
	srli	a3, a3, 16
	mul	a1, a2, a3
	slli	a2, a0, 24
	srli	a2, a2, 13
	add	a1, a1, a2
	slli	a2, a1, 13
	add	a2, a2, a4
	srli	a2, a2, 27
	li	a3, 23
	bgeu	a2, a3, .LBB0_3
	slli	a2, a0, 31
	srli	a1, a1, 19
	xor	a0, a2, a0
	srli	a0, a0, 8
	add	a0, a1, a0
	lui	a1, 253952
	or	a0, a0, a1
	ret
.LBB0_3:
	li	a0, 0
	ret
