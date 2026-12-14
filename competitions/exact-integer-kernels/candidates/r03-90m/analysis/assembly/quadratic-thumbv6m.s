exp_cell_quadratic:
        push    {r4, r5, r6, lr}
        mov     r1, r0
        movs    r0, #129
        lsls    r0, r0, #23
        adds    r2, r1, r0
        movs    r0, #0
        lsrs    r3, r2, #24
        bne     .LBB0_4
        lsrs    r2, r2, #15
        movs    r3, #12
        muls    r3, r2, r3
        ldr     r2, .LCPI0_0
        adds    r3, r2, r3
        ldr     r2, [r3, #4]
        cmp     r2, #0
        beq     .LBB0_4
        movs    r4, #127
        lsls    r4, r4, #25
        mov     r5, r2
        bics    r5, r4
        ldr     r4, .LCPI0_1
        ands    r1, r4
        ldr     r6, [r3, #8]
        muls    r6, r1, r6
        lsrs    r6, r6, #15
        subs    r5, r5, r6
        lsrs    r6, r5, #15
        muls    r6, r1, r6
        ands    r5, r4
        muls    r5, r1, r5
        lsrs    r1, r5, #15
        adds    r1, r6, r1
        ldr     r3, [r3]
        subs    r1, r3, r1
        mov     r3, r1
        adds    r3, #142
        uxtb    r3, r3
        cmp     r3, #29
        blo     .LBB0_4
        lsrs    r0, r2, #25
        lsls    r0, r0, #23
        adds    r1, #128
        lsrs    r1, r1, #8
        adds    r0, r1, r0
.LBB0_4:
        pop     {r4, r5, r6, pc}
.LCPI0_0:
        .long   rows
.LCPI0_1:
        .long   32767