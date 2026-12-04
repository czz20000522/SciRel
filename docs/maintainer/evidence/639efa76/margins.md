# 如何读火蛇和磁镜裕度的正负号

`scirel.diagnostics.pointwise-firehose-margin` 适合逐点查看沿磁力线方向的张力。`scirel.diagnostics.firehose-mirror-margins` 还要求同一磁通面上的垂直压强对场强的导数。压力输入用 Pa、磁场用 T，结果为 Pa。后一个接口会在所有样本的最小裕度严格大于零时给出对应的真值。

**火蛇。** Ryutov 等式 (89) 换成 SI 单位，稳定侧满足 `p∥−p⊥ < B²/μ₀`。移项即得算子返回的 `B²/μ₀ + p⊥ − p∥`。用 B=1、μ₀=1、p⊥=1 的算例，取 p∥=1.5、2、3，得到 +0.5、0、−1。这里显式指定的 μ₀ 用来简化复算，实际 SI 输入可沿用接口默认值。[1][复算](observations.json)

**磁镜。** 算子用 `B∂(p⊥+B²/2μ₀)/∂B`，求导时固定磁通面标签。Southwood 与 Kivelson 在低频、双麦克斯韦分布下给出对微小磁压缩的响应和阈值。要把文中的扰动响应对应到接口的平衡导数，还需指定压强如何随 B 变化。[2]

一种可验证的对应是在同一磁通面固定分布对能量 E 和磁矩 μ 的依赖，忽略静电势变化。取
`f(E,μ)=C exp[−E/T∥−μB₀(1/T⊥₀−1/T∥)]`，其中 `E=mv∥²/2+μB`。
当地速度分布于是有 `1/T⊥=1/T∥+(B₀/B)(1/T⊥₀−1/T∥)`。温度取能量单位，要求 T⊥>0。保持 C 和 T∥ 固定，对速度高斯积分得到 n∝T⊥，所以 p⊥∝T⊥²。求导得 `B ∂p⊥/∂B = 2p⊥(1−T⊥/T∥)`。代回算子并除以 B²/μ₀ 就是论文式 (3) 的阈值表达式 `1+β⊥(1−T⊥/T∥)`，其中 `β⊥=2μ₀p⊥/B²`。这是对该分布的推导，换分布、换面、加入变化的静电势时要重新确定导数。[2]

在 B=1、μ₀=1、p⊥=1 的三个独立样本中，T⊥/T∥ 取 1、1.5、2，按上述分布提供导数，得到磁镜裕度 +1、0、−1 和标志真、假、假。零值表示恰在边界。Ryutov 等式 (90) 的印刷形式却是 `B dp⊥/dB < B²/(4π)`。已核原页。若直接把两文导数当作同一个量，符号相反。文档可以引用式 (89) 支持火蛇，并用上段推导解释磁镜。把式 (90) 的符号归为作者勘误仍缺作者或出版社依据。装置整体稳定性与增长率需要独立模型。[1,2][复算](observations.json)

```python
from scirel.diagnostics import compute_firehose_mirror_margins
r = compute_firehose_mirror_margins([0.5], [1.0], [1.0], mu0=1.0, dp_perp_dB=[-2.0])
# r.mirror_margin[0] == -1.0，r.mirror_stable 为 False
```

[1] D. D. Ryutov et al., *Magneto-hydrodynamically stable axisymmetric mirrors*, Phys. Plasmas **18**, 092301 (2011), §VIII.C，页 092301-21，式 (89)–(90)，DOI 10.1063/1.3624763。[公开副本](https://w3fusion.ph.utexas.edu/ifs/ifsreports/IFSR%201401.pdf)

[2] D. J. Southwood & M. G. Kivelson, *Mirror instability: 1. Physical mechanism of linear instability*, JGR **98** (1993), 9181–9187，页 9182，式 (1)–(3)，DOI 10.1029/92JA02837。[原页](https://www-thphys.physics.ox.ac.uk/people/AlexanderSchekochihin/notes/LESHOUCHES15/SouthwoodKivelson93_Mirror.pdf)
