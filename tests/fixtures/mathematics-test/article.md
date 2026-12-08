---
title: "A quadratic map: a rendering test"
status: published
date: 2026-12-08
type: scientific-inquiry
description: "Synthetic mathematical fixture for inline and display mathematics, code and tabular values."
topics: [Mathematics, Dynamical systems]
---

This test demonstrates the native typesetting of $x_{n+1}=r x_n(1-x_n)$.

## Iteration

For the illustrative input $x_0=0.5$ and $r=2$,

$$x_1=2(0.5)(1-0.5)=0.5.$$

| Step | Value |
| --- | ---: |
| 0 | 0.5 |
| 1 | 0.5 |

```python
x = 0.5
r = 2.0
x = r * x * (1 - x)
```

This elementary calculation is a test fixture and is not an original research result.
