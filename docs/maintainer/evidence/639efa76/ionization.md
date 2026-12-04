# 在给定电子温度下查氢的电离率

`scirel.collisions.janev-electron-impact-ionization-rate` 返回每个电子和靶粒子对的速率系数，单位 m³/s。在麦克斯韦电子分布下，H 指基态 H(1s)，H2 分支指基态分子生成分子离子的电离通道。要得到每单位体积的反应次数，再乘电子密度和对应靶密度。分子解离成质子的反应是另一个通道。[1]

**公式和数据**　HYDHEL 是 EIRENE 维护者依据 Janev 等 1987 年专著编制并带有勘误的资料。2020-01-13 版 H.2 的反应 2.1.5 与 2.2.9 分别列出九个系数。按表计算 `exp(Σ bᵢ [ln(T/eV)]ⁱ) × 10⁻⁶`，最后的因子把 cm³/s 换成 m³/s。2、10、150 eV 的两个分支均复现这两行多项式。10 eV 下分别得到 5.17256×10⁻¹⁵ 和 6.18461×10⁻¹⁵ m³/s。[1][复算](observations.json)

**两个容易误用的数字**　两页都把最低参考温度写成 2.00 eV。用同页系数在该温度求值，与同页列出的参考数有差异。

| 反应 | 表中参考值（m³/s） | 分发包（m³/s） | 相对表值 |
|---|---:|---:|---:|
| H | 7.22×10⁻¹⁸ | 7.40271×10⁻¹⁸ | +2.53% |
| H2 | 2.34×10⁻¹⁸ | 2.40173×10⁻¹⁸ | +2.64% |

表中给了有限位数。这里仅比较按印刷值代入的结果，差异超过参考速率末位的半个单位。表中温度取整、原始数据点和拟合残差各自的贡献仍待查证。速率的实验误差和整个温度区间的精度也仍待核实。接口会把温度截在 0.1 到 20100 eV 之间，因此特别要标记低于表中 2 eV 的结果。[1][复算](observations.json)

```python
from scirel.collisions import evaluate_janev_electron_impact_ionization_rate
k = evaluate_janev_electron_impact_ionization_rate([10.0], "H2")
```

[1] D. Reiter, *The data file HYDHEL: Atomic and Molecular Data for EIRENE*, 2020-01-13, H.2，印刷页 109、122（PDF 页 120、133）。原表归属及勘误见扉页与第 I 节。[资料库手册](https://www.eirene.de/Documentation/hydhel.pdf)
