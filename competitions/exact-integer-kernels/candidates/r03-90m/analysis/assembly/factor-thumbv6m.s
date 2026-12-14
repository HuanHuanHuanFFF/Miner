wide:
        push    {r4, r5, r6, lr}
        movs    r1, #1
        lsls    r2, r1, #31
        mov     r3, r0
        bics    r3, r2
        movs    r2, #191
        lsls    r2, r2, #24
        adds    r2, r3, r2
        ldr     r4, .LCPI0_0
        cmp     r2, r4
        bhs     .LBB0_2
        movs    r0, #0
        pop     {r4, r5, r6, pc}
.LBB0_2:
        ldr     r2, .LCPI0_1
        mov     r4, r0
        ands    r4, r2
        adds    r2, r4, r2
        adds    r2, r2, #1
        lsrs    r3, r3, #23
        subs    r3, #123
        lsls    r2, r3
        cmp     r0, #0
        bpl     .LBB0_4
        rsbs    r2, r2, #0
.LBB0_4:
        lsrs    r0, r2, #10
        movs    r3, #255
        lsls    r3, r3, #2
        ands    r3, r0
        ldr     r0, .LCPI0_2
        ldr     r0, [r0, r3]
        ldr     r3, .LCPI0_3
        ands    r3, r2
        lsls    r4, r3, #4
        adds    r4, r0, r4
        lsrs    r0, r0, #12
        lsls    r5, r1, #19
        eors    r5, r0
        muls    r5, r3, r5
        lsrs    r0, r5, #15
        adds    r0, r4, r0
        asrs    r2, r2, #20
        lsls    r1, r1, #10
        adds    r5, r2, r1
        lsls    r1, r5, #2
        ldr     r2, .LCPI0_4
        ldr     r2, [r2, r1]
        movs    r4, #0
        mov     r1, r4
        mov     r3, r4
        bl      __aeabi_lmul
        lsrs    r6, r1, #31
        mov     r2, r6
        adds    r2, #31
        bl      __aeabi_llsr
        mov     r1, r0
        adds    r1, #136
        uxtb    r1, r1
        cmp     r1, #17
        blo     .LBB0_8
        lsrs    r1, r0, #8
        uxtb    r0, r0
        cmp     r0, #128
        bls     .LBB0_7
        adds    r1, r1, #1
.LBB0_7:
        ldr     r0, .LCPI0_5
        ldrb    r0, [r0, r5]
        adds    r0, r0, r6
        lsls    r0, r0, #23
        adds    r0, r1, r0
        ldr     r1, .LCPI0_6
        adds    r4, r0, r1
.LBB0_8:
        mov     r0, r4
        pop     {r4, r5, r6, pc}
.LCPI0_0:
        .long   4236247040
.LCPI0_1:
        .long   8388607
.LCPI0_2:
        .long   B
.LCPI0_3:
        .long   4095
.LCPI0_4:
        .long   A
.LCPI0_5:
        .long   E
.LCPI0_6:
        .long   4286578688

split32:
        push    {r4, r5, r6, r7, lr}
        mov     r1, r0
        ldr     r0, .LCPI1_0
        mov     r4, r1
        ands    r4, r0
        movs    r0, #191
        lsls    r0, r0, #24
        adds    r3, r4, r0
        movs    r0, #0
        ldr     r5, .LCPI1_1
        cmp     r3, r5
        blo     .LBB1_12
        ldr     r3, .LCPI1_2
        mov     r5, r1
        ands    r5, r3
        adds    r3, r5, r3
        adds    r3, r3, #1
        lsrs    r4, r4, #23
        subs    r4, #123
        lsls    r3, r4
        cmp     r1, #0
        bpl     .LBB1_3
        rsbs    r3, r3, #0
.LBB1_3:
        lsrs    r1, r3, #10
        movs    r4, #255
        lsls    r4, r4, #2
        ands    r4, r1
        ldr     r1, .LCPI1_3
        ldr     r1, [r1, r4]
        ldr     r4, .LCPI1_4
        ands    r4, r3
        lsls    r5, r4, #4
        adds    r5, r1, r5
        lsrs    r1, r1, #12
        movs    r7, #1
        lsls    r6, r7, #19
        eors    r6, r1
        muls    r6, r4, r6
        lsrs    r1, r6, #15
        adds    r6, r5, r1
        lsrs    r1, r6, #16
        ldr     r4, .LCPI1_5
        adds    r2, r4, #1
        eors    r2, r1
        asrs    r1, r3, #20
        lsls    r3, r7, #10
        adds    r1, r1, r3
        lsls    r3, r1, #2
        ldr     r7, .LCPI1_6
        ldr     r3, [r7, r3]
        lsrs    r7, r3, #16
        mov     r5, r2
        muls    r5, r7, r5
        lsls    r5, r5, #1
        adds    r5, r5, r3
        uxth    r6, r6
        muls    r6, r7, r6
        lsrs    r7, r6, #15
        adds    r5, r5, r7
        uxth    r7, r3
        muls    r7, r2, r7
        lsrs    r2, r7, #15
        adds    r2, r5, r2
        ands    r6, r4
        ands    r7, r4
        adds    r4, r7, r6
        lsrs    r4, r4, #15
        adds    r4, r2, r4
        cmp     r4, r3
        blo     .LBB1_5
        mov     r2, r4
        b       .LBB1_6
.LBB1_5:
        lsrs    r2, r4, #1
        ldr     r5, .LCPI1_0
        adds    r2, r5, r2
        adds    r2, r2, #1
.LBB1_6:
        mov     r5, r2
        adds    r5, #138
        uxtb    r5, r5
        cmp     r5, #21
        blo     .LBB1_12
        ldr     r0, .LCPI1_7
        ldrb    r0, [r0, r1]
        cmp     r4, r3
        bhs     .LBB1_9
        adds    r0, r0, #1
.LBB1_9:
        lsls    r0, r0, #23
        lsrs    r1, r2, #8
        uxtb    r2, r2
        cmp     r2, #128
        bls     .LBB1_11
        adds    r1, r1, #1
.LBB1_11:
        adds    r0, r1, r0
        ldr     r1, .LCPI1_8
        adds    r0, r0, r1
.LBB1_12:
        pop     {r4, r5, r6, r7, pc}
.LCPI1_0:
        .long   2147483647
.LCPI1_1:
        .long   4236247040
.LCPI1_2:
        .long   8388607
.LCPI1_3:
        .long   B
.LCPI1_4:
        .long   4095
.LCPI1_5:
        .long   32767
.LCPI1_6:
        .long   A
.LCPI1_7:
        .long   E
.LCPI1_8:
        .long   4286578688