fused:
        lui     a2, 264192
        add     a2, a0, a2
        srli    a1, a2, 24
        bnez    a1, .LBB0_4
        srli    a3, a2, 12
        slli    a1, a3, 2
        lui     a4, %hi(data)
        addi    a4, a4, %lo(data)
        add     a1, a4, a1
        lw      a1, 0(a1)
        beqz    a1, .LBB0_4
        slli    a3, a3, 1
        lui     a4, %hi(metadata)
        addi    a4, a4, %lo(metadata)
        srli    a5, a2, 23
        slli    a0, a0, 20
        srli    a2, a1, 30
        li      a6, 16
        srli    a7, a1, 29
        slli    t0, a1, 3
        add     a3, a4, a3
        srli    a4, a0, 20
        sltiu   a2, a2, 3
        slli    t1, a5, 1
        srli    a0, t0, 31
        not     t0, a5
        add     a7, a0, a7
        addi    t2, a5, 6
        lhu     a0, 0(a3)
        addi    a3, a4, -2048
        add     t0, t0, a2
        xori    a4, a2, 1
        or      a2, t1, a4
        add     a4, a5, a4
        addi    t0, t0, 22
        mul     a5, a7, a3
        sub     a6, a6, a2
        addi    a4, a4, 7
        sll     a7, a7, t0
        sll     a5, a5, t2
        srl     a4, a1, a4
        add     a7, a7, a3
        sub     a1, a1, a5
        sub     a4, a7, a4
        srli    a7, a0, 8
        mul     a5, a4, a3
        srl     a6, a5, a6
        add     a1, a6, a1
        xori    a6, a1, 128
        add     a6, a7, a6
        zext.b  a6, a6
        slli    a7, a7, 1
        bgeu    a7, a6, .LBB0_4
        xor     a3, a4, a3
        snez    a4, a5
        addi    a2, a2, 16
        slli    a0, a0, 24
        zext.b  a5, a1
        srli    a3, a3, 31
        and     a3, a3, a4
        lui     a4, 1046528
        srli    a0, a0, 1
        sltiu   a5, a5, 129
        xori    a5, a5, 1
        sll     a2, a3, a2
        sub     a1, a1, a2
        srli    a1, a1, 8
        add     a1, a1, a5
        add     a0, a0, a4
        add     a0, a1, a0
        ret
.LBB0_4:
        li      a0, 0
        ret