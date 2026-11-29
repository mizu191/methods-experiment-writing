# 非 ML 完整合成示例：计算模拟的方法与实验

> 本页为**合成示例（synthetic example）**，演示计算材料/物理类任务如何覆盖六类要素；不是正式测试案例输入或答案。示例只演示方法写作，不报告或虚构科研结果。

## 1. 合成材料

```text
# inputs/run.conf
solver = PWsim
solver_version = 2.1
functional = PBE
encut_eV = 520
kpoints = 6x6x6
energy_tolerance_eV = 1e-5
max_ionic_steps = 100
cores = 32
```

```bash
# run.sh
mpirun -np 32 pwsim --input inputs/run.conf --structure structures/case_A.cif
mpirun -np 32 pwsim --input inputs/run.conf --structure structures/case_B.cif
```

```text
# logs/case_A.log
ionic_converged = true
# logs/case_B.log
ionic_converged = false
ionic_steps = 100
```

```markdown
# structures/README.md
case_A.cif 与 case_B.cif 为两种合成晶体结构输入。
# 未提供：结构来源版本、PWsim 的构建哈希、独立重复运行。
```

## 2. 证据与作用域判断

- 两个结构共用 `run.conf`，因此求解器、泛函、截断能、k 点、收敛阈值和核数属于共享条件。
- `case_A` 与 `case_B` 的收敛状态是**不同样本作用域**，不得合并成“全部收敛”。
- `max_ionic_steps=100` 是上限；`case_B` 日志中的 `ionic_steps=100` 与未收敛状态共同说明其达到上限后停止。
- 数据训练/验证/测试划分在该任务中 `not_applicable`；不得追问 epoch 或学习率。

## 3. 合成成稿

### 计算方法

本研究使用 PWsim 2.1 对两种晶体输入进行平面波计算，交换相关泛函采用 PBE。每个体系依次完成结构读取、自洽求解与离子弛豫；自洽能量收敛阈值设为 $10^{-5}\ \mathrm{eV}$，平面波截断能为 $520\ \mathrm{eV}$，k 点网格为 $6\times6\times6$。离子弛豫最多执行 100 步，并在满足收敛判据或达到步数上限时终止。

### 实验设置与对照

两种体系均使用同一配置文件和 32 核并行环境，以保证输入条件一致。共享参数如下表所示。

| 参数 | 取值 | 作用域 | 来源 |
|-|-|-|-|
| solver_version | 2.1 | case_A、case_B | inputs/run.conf |
| functional | PBE | case_A、case_B | inputs/run.conf |
| encut_eV | 520 eV | case_A、case_B | inputs/run.conf |
| kpoints | 6×6×6 | case_A、case_B | inputs/run.conf |
| energy_tolerance | $10^{-5}$ eV | case_A、case_B | inputs/run.conf |
| max_ionic_steps | 100 | case_A、case_B | inputs/run.conf |
| cores | 32 | case_A、case_B | inputs/run.conf、run.sh |

本任务不涉及机器学习数据集划分。两种体系的作用是作为不同输入算例，而非训练集与测试集。材料未提供独立参考方法或更密网格的收敛对照，因此不声称已完成方法学基准比较。

### 复现与限制

复现命令为 `mpirun -np 32 pwsim --input inputs/run.conf --structure structures/case_A.cif`；将结构路径替换为 `case_B.cif` 即得第二个算例。日志表明 case_A 已完成离子弛豫，而 case_B 在 100 步后仍未收敛，因此 case_B 的构型不能作为最终收敛结构使用。

【待确认：两种晶体结构的来源与版本未提供】【待确认：PWsim 2.1 的具体构建哈希和依赖环境未提供】【待确认：是否存在独立重复运行或收敛独立性测试】。当前材料仅支持上述两种输入和单一参数设置下的流程复写，不支持对其他体系、其他泛函或更大规模并行条件的结论外推。

## 4. 合成结果片段

```json
{
  "case_id": "synthetic-simulation",
  "status": "partial",
  "element_coverage": [
    {"element":"steps","status":"covered"},
    {"element":"setup","status":"covered"},
    {"element":"parameters","status":"covered"},
    {"element":"data","status":"not_applicable","reason":"两种结构为独立算例，无训练/测试设计"},
    {"element":"baseline","status":"partial","reason":"未提供参考方法或收敛独立性对照"},
    {"element":"repro","status":"partial","reason":"结构版本、构建哈希与重复运行未提供；case_B 未收敛"}
  ],
  "gaps": [
    {"element":"baseline","missing":"参考方法或收敛对照","impact":"不能声称方法学优势或收敛独立性","question":"是否有更密 k 点/更高截断能或参考方法的对照？","evidence_ids":[]},
    {"element":"repro","missing":"结构版本与构建哈希","impact":"无法完全锁定输入和软件状态","question":"请提供结构来源版本及 PWsim 构建哈希。","evidence_ids":[]}
  ],
  "uncertainty": "共享计算参数可核验；case_B 未收敛，且输入版本、构建环境与对照实验仍待确认。"
}
```

该例的关键不是套用 ML 参数，而是保留体系作用域、收敛状态、输入版本和具体限制。
