# v1 手排：完整入口至 raw 返回／至后备入口

`w` 在 `a0/r0`，静态布局允许近转移。每函数一对符号体，bank 每行 `A,H`。T 全包共享一份。这里是可编码的手排**费用假设**，未由 C 发射、未链接、未计编译器额外访存。

## RV32IM

```text
blt  a0,zero,negative
positive:                       # negative 将 srli, -976 换成 srai, +1072
srli t0,a0,20
addi t0,t0,-976
addi t1,zero,72
bgeu t0,t1,slow
slli t0,t0,3
auipc t2,0
add  t0,t0,t2
lw   t1,D(t0)
lw   t0,D+4(t0)
srli t2,a0,9
slli t3,a0,1
add  t3,t3,t2
andi t2,t2,2046
andi t3,t3,2046
lui  t4,%hi(T)
add  t2,t2,t4
add  t3,t3,t4
lhu  t2,%lo(T)(t2)
lhu  t3,%lo(T)(t3)
add  t2,t2,a0
mul  t2,t2,t1
add  t2,t2,t3
andi t3,t2,255
beq  t3,zero,slow
srli t2,t2,8
add  a0,t2,t0
jalr zero,0(ra)
negative:                       # 上面 27 条的负 bank 版
slow: jal zero,old
```

表址 `2m,2j` 的最低位最后统一清，`t3` 相加时 `2w` 的低位为 0。`D` 为各自 `auipc` 到 bank 首的相对偏移，正 bank、热体、负 bank 按此序相邻排布，两偏移及 `+4` 皆可用 imm12。命中 28，域外 5+1，域内未决 25+1，三入口静态 `3×4×(1+2×27+1)=672 B`。

## Cortex-M0+

```text
lsls r1,r0,#1
bcs negative
positive:                       # negative 同形，仅 BANK 不同
lsrs r1,r1,#21
ldr  r2,=976
subs r1,r1,r2
cmp  r1,#72
bhs  slow
lsls r1,r1,#3
ldr  r2,=BANK
adds r1,r1,r2
lsls r2,r0,#12
lsrs r2,r2,#22
adds r3,r2,r0
mov  ip,r0
lsls r3,r3,#22
lsrs r3,r3,#21
lsls r2,r2,#1
ldr  r0,=T
ldrh r2,[r0,r2]
ldrh r3,[r0,r3]
mov  r0,ip
adds r2,r0,r2
ldm  r1,{r0,r1}
muls r2,r0
adds r2,r2,r3
lsls r3,r2,#24
beq  miss
lsrs r2,r2,#8
adds r0,r1,r2
bx   lr
negative:                       # 上面 28 条的负 bank 版
miss: mov r0,ip
slow: b old
```

`ldm` 基址在列表，不写回；`ip` 保留原字。命中 30，域外 7+1，域内未决 27+2，三个入口和字面量 `3×(2×(2+2×28+2)+4×4)=408 B`。`b old` 假定各自后备入口在直接跳转范围内。

两目标均另计名义表 5,504 B。按此体积 8 KiB 全包只余 **2,016／2,280 B** 给全域精确后备等；真正的 `old` 未链接。失败后在开发模型再收同目标／函数／字 #50 的**整次**指令。若保留 #50 的完整旧代码和表，两板按 **25,136／26,412 B**。另赠 `K` 及任意新表/掩码的几何筛选不为这些免费项另收成本。
