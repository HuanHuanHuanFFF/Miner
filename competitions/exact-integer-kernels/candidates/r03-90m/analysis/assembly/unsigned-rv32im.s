fusedu:
        lui     a1, 264192
        add     a1, a0, a1
        srli    a2, a1, 24
        bnez    a2, .LBB0_4
        srli    a1, a1, 12
        slli    a1, a1, 2
        lui     a2, %hi(A)
        addi    a2, a2, %lo(A)
        add     a2, a2, a1
        lw      a2, 0(a2)
        beqz    a2, .LBB0_4
        lui     a3, %hi(P)
        addi    a3, a3, %lo(P)
        add     a1, a3, a1
        lw      a1, 0(a1)
        slli    a0, a0, 20
        srli    a0, a0, 20
        slli    a3, a1, 5
        slli    a4, a1, 7
        slli    a5, a1, 12
        srli    a3, a3, 30
        srli    a4, a4, 27
        srli    a5, a5, 12
        addi    a4, a4, 16
        add     a5, a5, a0
        mul     a4, a4, a0
        mul     a0, a5, a0
        sltiu   a5, a3, 2
        addi    a5, a5, 4
        sll     a4, a4, a5
        li      a5, 9
        addi    a3, a3, 13
        srl     a0, a0, a3
        li      a3, 18
        sub     a2, a2, a4
        srli    a4, a1, 30
        sll     a5, a5, a4
        add     a0, a2, a0
        xori    a2, a0, 128
        add     a2, a2, a5
        zext.b  a2, a2
        sll     a3, a3, a4
        bgeu    a3, a2, .LBB0_4
        srli    a1, a1, 4
        lui     a2, 14336
        and     a1, a1, a2
        srli    a2, a0, 8
        zext.b  a0, a0
        sltiu   a0, a0, 129
        add     a1, a2, a1
        xori    a0, a0, 1
        lui     a2, 245760
        add     a1, a1, a2
        add     a0, a1, a0
        ret
.LBB0_4:
        li      a0, 0
        ret