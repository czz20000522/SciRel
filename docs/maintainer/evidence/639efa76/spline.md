# 有明确端点方程时，用三次样条补齐径向数据

`scirel.numerics.second-clamped-cubic-spline` 适用于已知从原点开始的节点值，且需要下面这对端点条件的插值。令 R 为最后一个节点。每段用三次多项式穿过相邻节点，在内点连接一、二阶导数。原点必须同时给 x₀=y₀=0，左端 f″(0)=0。右端约束是 `f″(R)+f′(R)/R−m²f(R)/R²=0`。在区间内可取函数值、一阶导数和二阶导数。[1]

**怎样从输入检验这两行。** 设 h 是首段宽度、k 是节点斜率。三次 Hermite 多项式的左端二阶导数为 `6(y₁−y₀)/h²−(4k₀+2k₁)/h`，令它为零得到上游第一行。末段右端二阶导数是 `−6Δy/h²+(2k前+4k末)/h`，代回右端约束得到上游末行。独立算例取 R=1、m=2、f(r)=5r+3r³。原点 f″=0；在 R 处 f=8、f′=14、f″=18，故 18+14−4×8=0。五个不等距节点输入后，六个查询点的值和两阶导数均复现解析多项式。[1][复算](observations.json)

```python
import numpy as np
from scirel.numerics.basis import SecondClampedCubicSpline
r = np.array([0., 1/8, 3/8, 3/4, 1.])
s = SecondClampedCubicSpline(r, 5*r+3*r**3, m=2)
s(np.array([0.5]), deriv=1)  # 7.25
```

右端形式可由二维、无轴向变化的标量圆柱拉普拉斯方程，取单一角向谐波后得到。方程在最后一个节点成立属于调用方给定的条件。若要用它描述真实边界，应先说明被插值的物理量、源项和外侧匹配条件。三次样条的单行约束只作用在 R 处；它允许区间内部有源。接口也接受有限非整数 m，实际周期角向模式的选择需另行说明。[1,2]

[1] E. E. Peterson, *Pleiades*，提交 0161abb3e9a1d85143c650f068ec524d672fc9ab，`pleiades/analysis/basis_functions.py`，`SecondClampedCubicSpline`，行 156–180。该记录支持边界行的来源。[固定源码](https://github.com/eepeterson/pleiades/blob/0161abb3e9a1d85143c650f068ec524d672fc9ab/pleiades/analysis/basis_functions.py#L156-L180)

[2] 柱坐标标量拉普拉斯算子可从 `∇²f=(1/r)∂ᵣ(r∂ᵣf)+(1/r²)∂²φ f+∂²z f` 直接推导，代入 `f=F(r)cos(mφ)` 且 ∂z f=0 后，外端恰为所列方程。

还可用一个反例判断左端条件的限制。即使外部模型要求 m=2，正则解 r² 在原点的二阶导数为 2，仍与该样条的左端条件不相容。左端自然条件的独立实现可查 C. de Boor 随书 PPPACK 的 [cubspl.f](https://www.netlib.org/pppack/cubspl.f)，分支 ibcbeg=2 代入给定的二阶导 0。
