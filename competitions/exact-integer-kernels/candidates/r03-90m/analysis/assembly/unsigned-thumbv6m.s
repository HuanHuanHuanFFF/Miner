fusedu:
        push    {r4, r5, r6, lr}
        mov     r1, r0
        movs    r0, #129
        lsls    r0, r0, #23
        adds    r2, r1, r0
        movs    r0, #0
        lsrs    r3, r2, #24
        bne     .LBB0_10
        lsrs    r2, r2, #12
        lsls    r2, r2, #2
        ldr     r3, .LCPI0_0
        ldr     r3, [r3, r2]
        cmp     r3, #0
        beq     .LBB0_10
        ldr     r4, .LCPI0_1
        ands    r1, r4
        ldr     r4, .LCPI0_2
        ldr     r2, [r4, r2]
        ldr     r4, .LCPI0_3
        ands    r4, r2
        adds    r4, r4, r1
        muls    r4, r1, r4
        lsls    r5, r2, #5
        lsrs    r6, r5, #30
        mov     r5, r6
        adds    r5, #13
        lsrs    r4, r5
        lsls    r5, r2, #7
        lsrs    r5, r5, #27
        adds    r5, #16
        muls    r5, r1, r5
        cmp     r6, #2
        blo     .LBB0_4
        movs    r1, #4
        b       .LBB0_5
.LBB0_4:
        movs    r1, #5
.LBB0_5:
        lsls    r5, r1
        subs    r1, r3, r5
        adds    r1, r1, r4
        movs    r3, #128
        eors    r3, r1
        lsrs    r4, r2, #30
        movs    r5, #9
        lsls    r5, r4
        adds    r3, r3, r5
        uxtb    r3, r3
        movs    r5, #18
        lsls    r5, r4
        cmp     r3, r5
        bls     .LBB0_10
        movs    r0, #7
        lsls    r0, r0, #23
        lsrs    r2, r2, #4
        ands    r2, r0
        lsrs    r0, r1, #8
        adds    r0, r0, r2
        uxtb    r1, r1
        cmp     r1, #128
        bhi     .LBB0_8
        movs    r1, #15
        lsls    r1, r1, #26
        b       .LBB0_9
.LBB0_8:
        ldr     r1, .LCPI0_4
.LBB0_9:
        adds    r0, r0, r1
.LBB0_10:
        pop     {r4, r5, r6, pc}
.LCPI0_0:
        .long   A
.LCPI0_1:
        .long   4095
.LCPI0_2:
        .long   P
.LCPI0_3:
        .long   1048575
.LCPI0_4:
        .long   1006632961