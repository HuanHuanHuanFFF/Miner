# 从原字到原字：指令与字节静态账

这是**手排的完整路径账**，不是候选、编译器输出、退休实测或 gate。命中后没有守卫、求商或中间数值调用。未获整行保证时只在行记录处失败，`A=0` 是禁用标记。`w` 到退回点都保持原样。`slow_f` 是应有的同函数全域精确后备；这里只算转移和后备模型，不实现或链接它。

每函数按原字符号选择独立 bank；两个热体分开排、避免多一跳。每 bank 起始是 72 行 `(uint32_t H, uint32_t A)`，接 256 个 `int8_t D`；H 已含返回 binade、基秩及 tanh 符号。行覆盖连续 `2^20` raw 字，`w` 本身作低乘操作数，不另外提尾数或生产相位。本体不储存 `B`，否决时仍赠每行任意 `B`。六 bank 共 **4,992 B**，每个 bank 已 4 字节对齐。

## RV32IM：23／12／6 条（命中／禁用行／域外）

`blt a0,zero,...`（1）后，一个符号体如下。正侧 `srli 20` 得 `976..1047`、负侧 `srai 20` 得 `−1072..−1001`；一次立即数平移使两域均为 `[0,72)`。

```text
srli/srai t0,a0,20
addi      t0,t0,-976/+1072
addi      t1,zero,72
bgeu      t0,t1,fall
slli      t0,t0,3
auipc     t2,BANK_hi
addi      t2,t2,BANK_lo
add       t0,t2,t0
lw        t1,4(t0)          # A
beq       t1,zero,fall
lw        t4,0(t0)          # H
mul       t1,t1,a0         # p
srli      t3,t1,10         # c
srli      t5,a0,18
xor       t1,t1,t3
xor       t1,t1,t5
andi      t1,t1,255
add       t1,t2,t1
lb        t1,576(t1)
add       t3,t3,t4
add       a0,t3,t1
jalr      zero,0(ra)
fall: jal zero,slow_f
```

`fall` 同函数两号共享，距 `slow_f` 不超过 `jal` 的范围。为两个目标都保守收费，RV 计每函数 \(1+2\cdot22+1\) 指令，共 **552 B** 静态码；不计后备代码或更远布局。

## Cortex-M0+：23／15／9 条

`lsls r1,r0,#1; bcs negative`（2）同时选符号和生成两倍幅值的原字。`lsrs ...,#21` 先得无符号候选行号；`subs #72` 同时检测上界和生成以 patch 基址为零的负行索引。幅值低于下端时，模减后行号也 ≥72。`BP` 指 bank 的 patch 区首地址（记录在前方 576 B）。以 r1 为基、读到自身但不回写的 `LDM` 一次取 H 和 A。

```text
ldr     r2,=0x7a000000
subs    r1,r1,r2
lsrs    r1,r1,#21
subs    r1,#72
bhs     fall
lsls    r1,r1,#3
ldr     r2,=BP
adds    r1,r1,r2
ldm     r1,{r1,r3}        # r1=H,r3=A；无 writeback
cmp     r3,#0
beq     fall
muls    r3,r0,r3         # p
lsrs    r0,r0,#18
eors    r0,r3
lsrs    r3,r3,#10        # c
eors    r0,r3
uxtb    r0,r0
ldrsb   r0,[r2,r0]
adds    r0,r0,r3
adds    r0,r0,r1
bx      lr
fall: ldr r1,=slow_f_thumb
      bx  r1
```

静态 **276 B** 指令（每函数 \(2+2\cdot21+2\) 个半字），计 48 B 字面量（三份域起点、六个 bank patch 指针、三个后备入口），另留 12 B 对齐余量，账面 **336 B**。`fall` 的两条是已知后备标签的机器转移，不是源代码中的函数指针。保留 #50 同字后备费用是乐观开发情景，不把它误当上述转移成本、不叠接旧前端；真正新整包的后备主体和冷尾代码没有实物或实测。
