# A two-state composition law for ordered nearest-even sums inside a binade

**固定 binade 的 RN-even 两状态组合律与前缀证书**

**Status / 状态:** Mathematical derivation (not fully formalized).

Fixed-ULP nearest-even increments on an integer grid are periodic modulo two. Ordered block composition admits a compact parity-dependent summary; it does not justify summing independently rounded blocks.

## Result and scope / 结论与适用域

Set the accumulator to q·k on a fixed representable grid, with q one ULP. Each step adds q·r and rounds ties to even: f_r(k)=R(k+r). Because R(x+2)=R(x)+2, f_r(k)=k+d[k mod 2]. If A then B operate on the same grid, the composition has

    t = (p + d_A[p]) mod 2
    d_BA[p] = d_A[p] + d_B[t].

Composition is associative but not generally commutative. For each parity also keep the minimum and maximum prefix displacement; under composition translate B’s extrema by A’s displacement and combine with A’s extrema. This gives six integer fields and a prefix certificate, not a post-hoc terminal test. Near a binade boundary the adjacent gap can change; final return to the original binade is insufficient. The original note supplies bounds and counterexamples.

该推导与有限整数模型保留；原 Lean 未运行；真实 C 代理仍慢。不能以块部分和加法替代原始顺序。

## Source-level evidence / 精确声明与验收记录

The following claim–evidence pairs are extracted from the original result register and retain its validation distinctions. IDs are historical cross-reference keys, not research chronology. K denotes [the frozen full source](../../archive/competition/competitions/floatlib/candidates/f01-d5-stream-pack/Kernel.lean) (SHA-256 `8eb63a2fea39f8c483eb16857cb1dcc35ac4a30168ab91046a48aa1cb561e045`).

### T01

固定 ULP 的 RN-even 单步映射 `f_r(k)=R(k+r)` 的任意有序组合可表示为 `F(k)=k+d[k mod 2]`

**Evidence and limits / 证据与边界:** [R2-W01 数学审查](../../archive/competition/competitions/floatlib/research/materials/20261022/R2-W01/appendices/math_findings.md)：纸面推导＋有限整数模型，Lean 未运行；PARK. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L109).

### T02

前块 A 后块 B，令 `t=(p+dA[p]) mod 2`，则 `dBA[p]=dA[p]+dB[t]`；这是函数复合，结合但不可交换

**Evidence and limits / 证据与边界:** 同上；不允许把浮点部分和重新相加. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L110).

### T03

两个出口位移及两组前缀 min/max 共六个整数即可组合整块安全证书；内部 normal binade 的简单充分界为 `k+min≥L+1`、`k+max≤U`，其中 L=2^23、U=2^24

**Evidence and limits / 证据与边界:** 同上；普通内部 binade 为 −125≤e≤126，端部与符号另处理；只查最终值不足够. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L111).

### T04

同向非负块可用单调性把前缀检查缩为终点；奇尾数且指数差≥2 排除 midpoint，此时各项独立整数增量可结合

**Evidence and limits / 证据与边界:** 同上；累计的是 `ΣR(x_j/q)`，一般不是 `R(Σx_j/q)`. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L112).

### T05

在正 binade 下端 H、非负足够小输入及无中点条件下，`bits(RN32(H+x))−bits(H)` 可给出独立整数增量

**Evidence and limits / 证据与边界:** 同上；包含守卫、回退和重放的 C 代理仍慢，最佳所报比值 2.279×；保留数学，不继续该标量实现. [Original row](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md#L113).

## Evidence and further reading / 原始证据

- [competitions/floatlib/research/RESULTS.md](../../archive/competition/competitions/floatlib/research/RESULTS.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/RESULTS.md)
- [competitions/floatlib/research/materials/20261022/R2-W01/appendices/math_findings.md](../../archive/competition/competitions/floatlib/research/materials/20261022/R2-W01/appendices/math_findings.md) · [original revision](https://github.com/HuanHuanHuanFFF/Miner/blob/85eb57dc0bcb220bcd552bf6da82f1d6cb703345/competitions/floatlib/research/materials/20261022/R2-W01/appendices/math_findings.md)

The archive reorganizes existing findings; it does not claim priority or certify a new build. Preserve the original assumptions and exact source revision when citing. See [rights and source scope](../../RIGHTS.md).
