wide:
        slli    a1, a0, 1
        lui     a2, 782336
        srli    a1, a1, 1
        add     a2, a1, a2
        srli    a2, a2, 23
        li      a3, 505
        bgeu    a2, a3, .LBB0_2
        li      a0, 0
        ret
.LBB0_2:
        slli    a2, a0, 9
        lui     a3, 2048
        srli    a1, a1, 23
        srli    a2, a2, 9
        or      a2, a2, a3
        addi    a1, a1, -123
        sll     a1, a2, a1
        bgez    a0, .LBB0_4
        neg     a1, a1
.LBB0_4:
        srai    a0, a1, 20
        slli    a2, a1, 20
        lui     a3, %hi(A)
        addi    a3, a3, %lo(A)
        srli    a1, a1, 10
        lui     a4, %hi(B)
        addi    a4, a4, %lo(B)
        addi    a0, a0, 1024
        srli    a5, a2, 20
        andi    a1, a1, 1020
        slli    a2, a0, 2
        add     a1, a4, a1
        lw      a1, 0(a1)
        slli    a4, a5, 4
        add     a2, a3, a2
        lw      a2, 0(a2)
        add     a4, a1, a4
        srli    a1, a1, 12
        lui     a3, 128
        xor     a1, a1, a3
        mul     a1, a1, a5
        srli    a1, a1, 15
        add     a4, a4, a1
        mulhu   a3, a4, a2
        srli    a1, a3, 31
        addi    a5, a1, -1
        bltz    a5, .LBB0_6
        srl     a2, a3, a5
        j       .LBB0_7
.LBB0_6:
        mul     a2, a4, a2
        addi    a4, a1, 31
        srai    a5, a3, 31
        slli    a3, a3, 1
        sll     a3, a3, a5
        srl     a2, a2, a4
        or      a2, a2, a3
.LBB0_7:
        addi    a3, a2, 136
        zext.b  a3, a3
        li      a4, 17
        bgeu    a3, a4, .LBB0_9
        li      a0, 0
        ret
.LBB0_9:
        lui     a3, %hi(E)
        addi    a3, a3, %lo(E)
        add     a0, a3, a0
        srli    a3, a2, 8
        lbu     a0, 0(a0)
        zext.b  a2, a2
        sltiu   a2, a2, 129
        xori    a2, a2, 1
        add     a0, a0, a1
        slli    a0, a0, 23
        add     a0, a3, a0
        lui     a1, 1046528
        add     a0, a0, a1
        add     a0, a0, a2
        ret

split32:
        slli    a1, a0, 1
        lui     a2, 782336
        srli    a1, a1, 1
        add     a2, a1, a2
        srli    a2, a2, 23
        li      a3, 505
        bgeu    a2, a3, .LBB1_2
        li      a0, 0
        ret
.LBB1_2:
        slli    a2, a0, 9
        lui     a3, 2048
        srli    a1, a1, 23
        srli    a2, a2, 9
        or      a2, a2, a3
        addi    a1, a1, -123
        sll     a1, a2, a1
        bgez    a0, .LBB1_4
        neg     a1, a1
.LBB1_4:
        srai    a0, a1, 20
        slli    a2, a1, 20
        lui     a3, %hi(A)
        addi    a3, a3, %lo(A)
        srli    a1, a1, 10
        lui     a4, %hi(B)
        addi    a4, a4, %lo(B)
        lui     a5, 128
        lui     a6, 16
        lui     a7, 8
        addi    a0, a0, 1024
        srli    a2, a2, 20
        andi    a1, a1, 1020
        addi    a6, a6, -1
        add     a1, a4, a1
        slli    a4, a0, 2
        lw      t0, 0(a1)
        add     a3, a3, a4
        slli    a4, a2, 4
        lw      a1, 0(a3)
        add     a4, t0, a4
        srli    a3, t0, 12
        xor     a3, a3, a5
        addi    a5, a7, -1
        mul     a2, a3, a2
        srli    a3, a1, 16
        srli    a2, a2, 15
        add     a2, a4, a2
        and     a4, a1, a6
        and     a6, a2, a6
        srli    a2, a2, 16
        xor     a2, a2, a7
        mul     a6, a6, a3
        mul     a4, a2, a4
        mul     a2, a3, a2
        srli    a3, a6, 15
        and     a6, a6, a5
        slli    a2, a2, 1
        add     a3, a1, a3
        srli    a7, a4, 15
        and     a4, a4, a5
        add     a2, a2, a3
        add     a4, a4, a6
        add     a2, a2, a7
        srli    a3, a4, 15
        add     a3, a2, a3
        bltu    a3, a1, .LBB1_6
        mv      a2, a3
        j       .LBB1_7
.LBB1_6:
        srli    a2, a3, 1
        lui     a4, 524288
        or      a2, a2, a4
.LBB1_7:
        addi    a4, a2, 138
        zext.b  a4, a4
        li      a5, 21
        bgeu    a4, a5, .LBB1_9
        li      a0, 0
        ret
.LBB1_9:
        sltu    a1, a3, a1
        lui     a3, %hi(E)
        addi    a3, a3, %lo(E)
        add     a0, a3, a0
        srli    a3, a2, 8
        lbu     a0, 0(a0)
        zext.b  a2, a2
        sltiu   a2, a2, 129
        xori    a2, a2, 1
        add     a0, a0, a1
        slli    a0, a0, 23
        add     a0, a3, a0
        lui     a1, 1046528
        add     a0, a0, a1
        add     a0, a0, a2
        ret