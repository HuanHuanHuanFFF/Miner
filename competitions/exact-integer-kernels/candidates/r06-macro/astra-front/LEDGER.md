# 账面指令，不是目标退休数

每函数两 bank 独立热体。每 bank 72 行 `H,A,B,M`，行 16 B，`M` 重复掩码。表共 6,912 B。成功只交一个 `H+(p>>8)`，必须已经是正确 RNE 原字，不能另借真值；`C` 只在反证时放宽。保留 `w` 到所有失败出口。后备同函数本体另付。以下静态布局假定可达的本地退回标签。

## RV32IM

```text
blt  a0,zero,negative
positive:                       # negative 相同，首两条替换为 srai、+1072
srli t0,a0,20
addi t0,t0,-976
addi t1,zero,72
bgeu t0,t1,slow
slli t0,t0,4
auipc t2,0
add  t0,t0,t2
lw   t1,D+12(t0)
mul  t2,a0,a0
srli t3,a0,16
xor  t3,t3,t2
srl  t1,t1,t3                  # RV32 只取低五位
andi t1,t1,1
beq  t1,zero,slow
lw   t3,D+4(t0)
lw   t4,D+8(t0)
lw   t0,D+0(t0)
mul  t3,t3,a0
srli t2,t2,16
mul  t2,t2,t4
add  t3,t3,t2
srli t3,t3,8
add  a0,t3,t0
jalr zero,0(ra)
negative:                      # 重复上方 24 条
slow: jal zero,slow_fn
```

每函数 `正 bank | 热体 | 负 bank`，相对热体首地址 bank 为 `-1152 / +200`，`D` 为相对本侧 `auipc` 地址的偏移，四个 `lw` 的 imm12 足够。命中 25 条；掩码拒绝 15+1，域外 5+1。静态码 `3×4×(1+2×24+1)=600 B`。

## Cortex-M0+

```text
lsls r1,r0,#1
bcs  negative
positive:                      # negative 只改 BANK
lsrs r1,r1,#21
ldr  r2,=976
subs r1,r1,r2
cmp  r1,#72
bhs  slow
lsls r1,r1,#4
ldr  r2,=BANK
adds r1,r1,r2
mov  r2,r0
muls r2,r2
lsrs r3,r0,#16
eors r3,r2
lsls r3,r3,#27
lsrs r3,r3,#27
mov  ip,r0
ldr  r0,[r1,#12]
lsrs r0,r3
lsrs r0,r0,#1
bcc  miss
ldm  r1,{r0,r1,r3}              # Rn 在列表内，不写回
lsrs r2,r2,#16
muls r2,r3
mov  r3,ip
muls r1,r3
adds r1,r1,r2
lsrs r1,r1,#8
adds r0,r0,r1
bx   lr
negative:                      # 重复上方 28 条
miss: mov r0,ip
slow: b slow_fn
```

命中 30 条，掩码拒绝 21+2，域外 7+1。静态码与字面池 `3×(2×(2+2×28+2)+3×4)=396 B`；`ip` 作临时寄存器，未动 `lr`，无栈。若需远跳、编译器重排或独立目标闭包，价格可能不同。
