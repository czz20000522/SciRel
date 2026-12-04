# 从电子温度推算氢的指定壳层布居

`scirel.kinetic.hydrogen-saha-equilibrium-population` 适用于局部热平衡、电子可按经典理想气体处理、质子密度等于电子密度的氢等离子体。返回指定主量子数 n 的全部子能级合计数密度。电子温度用 eV，电子数密度与返回值用 m⁻³。[1]

**常数来自哪里。** 对相邻电离级使用 Saha 关系，再用玻尔兹曼关系将中性氢从基态换到壳层 n，中性氢配分函数消去。束缚壳层统计权重是 2n²，自由电子自旋给因子 2，裸离子电子态权重为 1。质子核自旋在两侧采用一致约定后抵消。记 e 为每 eV 的焦耳数，则

`Nₙ = nₑ nₚ n² [h²/(2π mₑ e)]^(3/2) Tₑ^(−3/2) exp[R/(n²Tₑ)]`。

用 CODATA 2022 和精确定义的 h、e 计算，方括号因子为约 3.31283×10⁻²⁸ m³·eV³ᐟ²。软件保留历史数值 3.310×10⁻²⁸，低约 0.0855%。结合无限核质量氢样模型的 R≈13.60569 eV，两者在本次三组输入上的相对差均约 −0.0854%。首轮关于约 1.6 倍差异的疑点可撤回。[1,2][复算](observations.json)

```python
from scirel.kinetic import evaluate_h_saha_equilibrium_population
n1 = evaluate_h_saha_equilibrium_population([1e19], [10.0], 1)  # 4.08052e9 m⁻³
```

模型采用无限核质量近似。精确氢基态的电离能约为 13.5984 eV。指数对低温敏感，示例里的误差只适用于对应输入。混合离子体系、非平衡的碰撞辐射布居、能级精细结构，以及高密度下能级并入连续谱的情形，均需要另外的依据。[1,2]

[1] H. K. Chung, R. W. Lee, M. H. Chen & Y. Ralchenko, *The How To for FLYCHK @ NIST*, November 2008，§II.A，PDF 页 5–6，Saha 与 Boltzmann 布居关系。[手册](https://nlte.nist.gov/FLY/Doc/Manual_FLYCHK_Nov08.pdf)

[2] NIST, 2022 CODATA，电子质量、普朗克常数、电荷与 Rydberg 能量。[基本常数](https://physics.nist.gov/cuu/Constants/)；NIST Atomic Spectra Database，[H I 电离能](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable1.htm)。

另见 J. D. Huba, *NRL Plasma Formulary* (2013)，印刷页 56，式 (17)。它按 cm⁻³ 给出电离平衡；对氢代入壳层权重并换成 SI，与上述推导一致。[原册](https://library.psfc.mit.edu/catalog/online_pubs/NRL_FORMULARY_13.pdf)
