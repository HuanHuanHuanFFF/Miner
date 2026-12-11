# v1 静态账（非编译实测）

原字在 `a0/r0`，两种符号各一个热体，每体 9 行 `{A,B,H,pad}`，每行 16 B。三函数同用 256 槽半字 T。每板表 `864+512=1,376 B`。各自后备另计，假定近转移。

## RV32IM

```text
blt  a0,zero,negative
positive:                       # negative 改 srai, +134
srli t0,a0,23
addi t0,t0,-122
addi t1,zero,9
bgeu t0,t1,slow
slli t0,t0,4
auipc t1,0
add  t0,t0,t1
lw   t1,D(t0)
lw   t2,D+4(t0)
mul  t1,t1,a0
add  t1,t1,t2
slli t2,a0,1
andi t2,t2,510
lui  t3,%hi(T)
add  t2,t2,t3
lhu  t2,%lo(T)(t2)
srli t3,t1,16
add  t2,t2,t3
mul  t2,t2,t3
add  t1,t2,t1
andi t2,t1,31
beq  t2,zero,slow
lw   t0,D+8(t0)
srli t1,t1,5
add  a0,t0,t1
jalr zero,0(ra)
negative:                       # 复制 26 条
slow: jal zero,old
```

相邻排正 bank、热体、负 bank，各 bank 到对应 `auipc` 的偏移 D 及 `D+8` 都适配 imm12。成功 27、域内拒绝 23+1、域外 5+1。三热体静态 `3×4×(1+2×26+1)=648 B`。

## Thumb-v6M

```text
lsls r1,r0,#1
bcs  negative
positive:                       # negative 换 BANK
lsrs r1,r1,#24
subs r1,#122
cmp  r1,#9
bhs  slow
lsls r1,r1,#4
ldr  r2,=BANK
adds r1,r1,r2
mov  ip,r0
lsls r2,r0,#24
lsrs r2,r2,#23
ldr  r3,=T
ldrh r2,[r3,r2]
ldr  r3,[r1,#0]
muls r0,r3
ldr  r3,[r1,#4]
adds r0,r0,r3
lsrs r3,r0,#16
adds r2,r2,r3
muls r2,r3
adds r0,r0,r2
lsls r2,r0,#27
beq  miss
ldr  r1,[r1,#8]
lsrs r0,r0,#5
adds r0,r0,r1
bx   lr
negative:                       # 复制 26 条
miss: mov r0,ip
slow: b old
```

`ip` 保留原字；每个入口三个地址字面量。成功 28、域内拒绝 24+2、域外 6+1。静态 `3×(2×(2+2×26+2)+3×4)=372 B`。总码表 **2,024／1,748 B**。假设 8 KiB 整包尚有 **6,168／6,444 B**；与 #50 原体积直接相加则为 **20,984／22,248 B**。不以手排为机器下界。
