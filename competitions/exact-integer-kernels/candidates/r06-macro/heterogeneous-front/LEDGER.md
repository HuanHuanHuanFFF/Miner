# 三入口 raw 短路、失败与闭包账

这是对 [冻结式](FREEZE.md) 的显式 RV32IM／Thumb-1 排程。不是编译器实生成、退休实测或候选。记 `Q=signed32(A*t+C*v²+B)`。`ASR(Q,8) = ((Q mod 2^32) XOR 0x80000000)>>8 − 2^23`；表项允许离线用 `H*=H+2^23 (mod 2^32)` 取代 `H`，所以运行 `H*+ASR(Q,8)`，与冻结式相同，不新增参数或图。负输入 `exp/σ` 的斜率可为负，tanh 的符号已装在 `H*`，无需符号后处理。三张表总 **6,912 B**。

## RV32IM：30／15／6 条（命中／禁用／域外）

`(w<<1)>>20` 比预减 `0x3d000000` 后再提字段等价；常量 `0x3d000000>>19=1952`、片号上界 144；保留原 `a0` 直到保证命中。软件调度不假定 Zbb、压缩指令或宽乘。

```text
slli  a1,a0,1
srli  a2,a1,20
addi  a2,a2,-1952
addi  a3,zero,144
bgeu  a2,a3,slow
slli  a2,a2,4
srli  a3,a0,28
andi  a3,a3,8
add   a2,a2,a3
auipc a3,bank_hi
addi  a3,a3,bank_lo
add   a2,a2,a3
lw    a3,4(a2)
beq   a3,zero,slow
lw    a2,0(a2)       # H*
slli  a1,a0,13
srli  a1,a1,13       # t
srli  a4,a1,10
mul   a4,a4,a4       # v*v
srai  a5,a3,16
mul   a5,a5,a1
slli  a1,a3,16
srai  a1,a1,24
mul   a1,a1,a4
andi  a3,a3,255
add   a5,a5,a1
add   a5,a5,a3
srai  a5,a5,8
add   a0,a2,a5
jalr  zero,0(ra)
slow: jal zero,slow_f
```

`slow_f` 已知同函数静态后备标签，在 `jal` 可达范围内。含三份入口及尾跳的静态 `.text` **372 B**，不含后备体；与表合计 **7,284 B**。

## Cortex-M0+：29／15／9 条

`lsls; bcs` 同时得两倍幅值和符号。符号体在相同交织表上用固定 `bank+0` 或 `bank+8`，无数据重复；代价是两个符号体都占代码。`LDM` 不回写（基寄存器也是目标）。`ip` 是调用者保存的 `r12`，不使用栈，不损坏慢路原字。

```text
lsls r1,r0,#1
bcs  negative
positive:                    # negative uses the same body with BANK+8
lsrs r1,r1,#20
ldr  r2,=1952
subs r1,r1,r2
cmp  r1,#144
bhs  slow
lsls r1,r1,#4
ldr  r2,=BANK                # BANK+0 or BANK+8
adds r1,r1,r2
ldm  r1,{r1,r2}              # H*,packed; no writeback
cmp  r2,#0
beq  slow
mov  ip,r1
lsls r0,r0,#13
lsrs r0,r0,#13
asrs r1,r2,#16
muls r1,r0,r1
lsrs r0,r0,#10
muls r0,r0,r0
lsls r3,r2,#16
asrs r3,r3,#24
muls r0,r3,r0
uxtb r2,r2
adds r0,r0,r1
adds r0,r0,r2
asrs r0,r0,#8
add  r0,ip
bx   lr
slow: ldr r1,=slow_f_thumb
      bx  r1
```

静态 **348 B** 指令，48 B 字面池，留 12 B 对齐／池布局余量，共收 **408 B**；与表合计 **7,320 B**。这是一个可排程的廉价前缀，不等于存在正确记录。

## 闭包如何收费

每个禁用片或域外输入以**原始字**到同名精确后备（没有从错误候选猜结果、没有把 `0` 当输出）。形状上可以用 SHA 钉住的原始 **exact-c** 完成所有输入语义，但它的真正目标指令和字节不可能免费。开发预算用比它乐观的**同字 #50 已存完整退休数**付每次后备体，再加上面尾跳和分派；没有把 #50 链入试验或改其字节。Hard／尾因子持平，只读公开无种子的开发轨迹。超乐观栏另赠不检查禁用、域外免费，以及给所有未否决记录自动认证；这些栏仅用于证明不值得造后备。

体积同时对比只收本块（免费后备字节）、各 8 KiB **整个**新链接体积、实际按旧包大小再加本块的叠加账。在 8 KiB 情景，后备含其冷表仅余 RV32IM **908 B**／M0+ **872 B**（不含链接其它损耗）；这不是已实现的后备。退回语义与结果、是否有目标级可竞争快后备、是否过全域 gate 分开。
