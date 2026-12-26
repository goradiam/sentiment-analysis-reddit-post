# Click-labelled sample (synthetic, MIND schema)

Rows (shown items): 3,000. Overall click-through rate: 0.102.

## Click-through rate by news category

| category | rate | count |
|---|---:|---:|
| finance | 0.107 | 975 |
| sports | 0.119 | 1007 |
| tech | 0.082 | 1018 |

## Click-through rate by position

| position | rate | count |
|---|---:|---:|
| 1 | 0.167 | 600 |
| 2 | 0.095 | 600 |
| 3 | 0.088 | 600 |
| 4 | 0.070 | 600 |
| 5 | 0.092 | 600 |

Position bias is visible: the top slot has the highest rate, and the rate falls overall as position rises. The curve is not strictly monotonic, because of sampling noise. The generator also makes users click their preferred category more. That preference is per user, so it does not show in the category table above. It would need a per-user view to measure. All of this comes from the synthetic generator, so it checks the labelling step, not real behaviour.
