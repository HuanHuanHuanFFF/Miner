fused:
        push    {r4, r5, r6, r7, lr}
        sub     sp, #16
        mov     r1, r0
        movs    r0, #129
        lsls    r0, r0, #23
        adds    r2, r1, r0
        movs    r0, #0
        lsrs    r3, r2, #24
        bne     .LBB0_13
        lsrs    r6, r2, #12
        lsls    r3, r6, #2
        ldr     r4, .LCPI0_0
        ldr     r5, [r4, r3]
        cmp     r5, #0
        beq     .LBB0_13
        str     r6, [sp, #12]
        movs    r0, #0
        mvns    r4, r0
        lsrs    r6, r5, #30
        movs    r3, #1
        cmp     r6, #2
        bhi     .LBB0_4
        mov     r4, r0
.LBB0_4:
        bhi     .LBB0_6
        mov     r3, r0
.LBB0_6:
        str     r3, [sp, #8]
        lsrs    r2, r2, #23
        adds    r6, r2, r3
        adds    r6, r6, #7
        mov     r3, r5
        lsrs    r3, r6
        subs    r4, r4, r2
        adds    r4, #22
        lsrs    r6, r5, #29
        lsls    r7, r5, #3
        lsrs    r7, r7, #31
        adds    r7, r7, r6
        mov     r6, r7
        lsls    r6, r4
        subs    r3, r6, r3
        ldr     r4, .LCPI0_1
        ands    r1, r4
        ldr     r4, .LCPI0_2
        adds    r1, r1, r4
        adds    r3, r3, r1
        mov     r6, r1
        str     r3, [sp]
        muls    r6, r3, r6
        lsls    r3, r2, #1
        ldr     r4, [sp, #8]
        adds    r3, r3, r4
        movs    r4, #16
        str     r3, [sp, #8]
        str     r4, [sp, #4]
        subs    r3, r4, r3
        mov     r4, r6
        lsrs    r4, r3
        muls    r7, r1, r7
        movs    r3, #6
        orrs    r3, r2
        lsls    r7, r3
        subs    r2, r5, r7
        adds    r5, r4, r2
        movs    r3, #128
        eors    r3, r5
        ldr     r2, [sp, #12]
        lsls    r2, r2, #1
        ldr     r4, .LCPI0_3
        ldrh    r2, [r4, r2]
        lsrs    r4, r2, #8
        adds    r3, r4, r3
        uxtb    r3, r3
        lsls    r4, r4, #1
        cmp     r3, r4
        bls     .LBB0_13
        subs    r0, r6, #1
        sbcs    r6, r0
        ldr     r0, [sp]
        eors    r0, r1
        bmi     .LBB0_9
        movs    r0, #0
        b       .LBB0_10
.LBB0_9:
        movs    r0, #1
.LBB0_10:
        ands    r0, r6
        ldr     r1, [sp, #8]
        ldr     r3, [sp, #4]
        orrs    r1, r3
        lsls    r0, r1
        subs    r0, r5, r0
        lsrs    r0, r0, #8
        uxtb    r1, r5
        cmp     r1, #128
        bls     .LBB0_12
        adds    r0, r0, #1
.LBB0_12:
        lsls    r1, r2, #24
        lsrs    r1, r1, #1
        adds    r0, r0, r1
        ldr     r1, .LCPI0_4
        adds    r0, r0, r1
.LBB0_13:
        add     sp, #16
        pop     {r4, r5, r6, r7, pc}
.LCPI0_0:
        .long   data
.LCPI0_1:
        .long   4095
.LCPI0_2:
        .long   4294965248
.LCPI0_3:
        .long   metadata
.LCPI0_4:
        .long   4286578688