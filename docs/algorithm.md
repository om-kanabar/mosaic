<!-- (c) Om Kanabar 2026 -->

```math
D = \{x^{(1)}, x^{(2)}, \dots, x^{(n)}\}, \text{i.e, } D \in \mathbb{R}^{n \times T \times d}
```
```math
x^{(m)} = (\mathbf{x}_1^{(m)}, \mathbf{x}_2^{(m)}, \dots, \mathbf{x}_T^{(m)})
```
```math
\mathbf{x}_p^{(m)} \in \mathbb{R}^d, \text{ where } d \ge 1
```
```math
\mathbf{X}_w = \{\mathbf{x}_w^{(1)}, \mathbf{x}_w^{(2)}, \dots , \mathbf{x}_w^{(n)}\}, \text{ where } 1 \le w \le T
```
```math
\mathbf{z}_1^{(j)} \sim \text{Uniform}(\mathbf{X}_1)
```
```math
b = \begin{cases} b_r & \text{if the researcher provides a bandwidth, } b_r, \text{where } b_r \in \mathbb{R}_{> 0} \\ \sigma & \text{otherwise} \\ \end{cases}
```
```math
d_m = ||\mathbf{z}_{p-1}^{(j)} - \mathbf{x}_{p-1}^{(m)}||_2
```
```math
w_m = \exp \left(-\frac{d_m^2}{2b^2}\right)
```
```math
\mathbf{y} \in \mathbb{R}^d
```
```math
K(\mathbf{y}, \mathbf{x}_p^{(m)}) = \frac{1}{(2 \pi b^2)^{d/2}} \exp \left(-\frac{||\mathbf{y} - \mathbf{x}_{p}^{(m)}||_2^2}{2b^2}\right)
```
```math
M_p(\mathbf{y}) = \frac{\sum_{g=1}^{n}w_g K(\mathbf{y}, \mathbf{x}_p^{(g)})}{\sum_{g=1}^n w_g}
```
```math
\mathbf{z}_p^{(j)} \sim M_p, \text{ where } 2 \le p \le T
```
```math
z^{(j)} = (\mathbf{z}_1^{(j)}, \mathbf{z}_2^{(j)}, \dots, \mathbf{z}_T^{(j)})
```