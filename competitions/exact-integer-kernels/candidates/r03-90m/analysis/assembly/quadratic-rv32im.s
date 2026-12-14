exp_cell_quadratic:
        lui     a1, 264192
        add     a1, a0, a1
        srli    a2, a1, 24
        bnez    a2, .LBB0_3
        srli    a1, a1, 15
        slli    a2, a1, 2
        slli    a1, a1, 3
        add     a1, a1, a2
        lui     a2, %hi(rows)
        addi    a2, a2, %lo(rows)
        add     a2, a2, a1
        lw      a1, 4(a2)
        beqz    a1, .LBB0_3
        lui     a3, 8
        slli    a4, a1, 7
        lw      a5, 0(a2)
        lw      a2, 8(a2)
        addi    a3, a3, -1
        srli    a4, a4, 7
        and     a0, a0, a3
        mul     a2, a2, a0
        srli    a2, a2, 15
        sub     a4, a4, a2
        srli    a2, a4, 15
        and     a3, a4, a3
        mul     a2, a2, a0
        mul     a0, a3, a0
        srli    a0, a0, 15
        sub     a5, a5, a2
        sub     a0, a5, a0
        addi    a2, a0, 142
        zext.b  a2, a2
        li      a3, 29
        bgeu    a2, a3, .LBB0_4
.LBB0_3:
        li      a0, 0
        ret
.LBB0_4:
        addi    a0, a0, 128
        srli    a1, a1, 25
        slli    a1, a1, 23
        srli    a0, a0, 8
        add     a0, a0, a1
        ret