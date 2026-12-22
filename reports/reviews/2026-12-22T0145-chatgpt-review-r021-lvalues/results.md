# Numerical results

The direct PARI ellL1 attempts all timed out. The estimates below instead use independent finite sums with PARI 2.19.1 coefficients, a separate C sieve and explicit error bounds. They are not ellL1 outputs. The intervals use T ≤ 1 and the conservative rounding allowance, with endpoints rounded outward. See report.md for assumptions.

| Fiber and curve | Conductor | Torsion | Independent S | Difference from stored S | L(E,1) interval |
|---|---:|---:|---:|---:|---|
| (109,84) e_minus | 564156560289315 | 8 | 6.437846637094 | 3.91902E-16 | [5.437846330181, 7.437846944008] |
| (144,137) uv | 2510854705336278 | 4 | 10.930332803279 | 2.6667E-16 | [9.930331725602, 11.930333880956] |
| (123,116) e_minus | 4582386944188305 | 8 | 2.871623033069 | 1.0688E-16 | [1.871621597042, 3.871624469096] |
| (123,116) e_plus | 5153159632095615 | 8 | 5.546829230384 | 2.0071E-17 | [4.546827642242, 6.546830818526] |
| (125,102) e_plus | 8516804775853560 | 8 | 13.456056472149 | 5.5238E-16 | [12.456055074764, 14.456057869535] |
| (149,18) e_plus | 9600704847107160 | 8 | 9.873599440486 | 4.646E-16 | [8.873597960992, 10.873600919979] |
| (140,137) uv | 11721224073512310 | 4 | 17.832523763187 | 2.01829E-15 | [16.832521044163, 18.832526482210] |

## Period diagnostics for all seven

The ratios use the independent truncated sums and numerical periods. The coarse tail bound is too wide to establish proximity to a particular rational. The tighter ledger checks follow.

| Fiber and curve | S/Ω | Coarse uncertainty | Nearest k/t² |
|---|---:|---:|---:|
| (109,84) e_minus | 4095.99998152790319642760 | 636.237777868791001949923 | 4096 |
| (144,137) uv | 24576.0000076332841043523 | 2248.42435586540225005043 | 24576 |
| (123,116) e_minus | 2047.99999893029543188250 | 713.186555591930614164917 | 2048 |
| (123,116) e_plus | 4096.00000334472940779867 | 738.441069347436040434873 | 4096 |
| (125,102) e_plus | 24576.0000017983538708781 | 1826.39203356420231786563 | 24576 |
| (149,18) e_plus | 16384.0000003068899447294 | 1659.37704269561254548547 | 16384 |
| (140,137) uv | 32767.9999980464295189970 | 1837.54635800006505452826 | 32768 |

## Tighter checks on the two ledger curves

The extended sums use a tail below 10⁻⁷. The conservative rounding allowance dominates the uncertainty. The period is the numerical real period of the minimal model times the number of real components. Its own error was not certified. The ratio is consistent with the indicated rational grid point. This is a diagnostic and does not prove the full BSD formula.

| Fiber and curve | L(E,1) interval | S/Ω | Error bound for ratio, approximately | Nearest k/t² |
|---|---|---:|---:|---:|
| (109,84) e_minus | 6.43784595997991473879827, 6.43784737227555411176573 | 4095.99999999997727958569 | 0.000449277781754864972068169 | 4096 |
| (144,137) uv | 10.9303306168845336795729, 10.9303349828823233166471 | 24575.9999999992243815763 | 0.00490830259437579466227338 | 24576 |

Here t is the torsion order. The reported interval and period rounding are numerical displays. The exact rational bounds used for the sums are in evidence/tight-sums. For all seven curves the stored S/Ω diagnostics are in evidence/periods.json. The original T ≤ 1 bounds alone are too wide to isolate a rational grid point.

## Direct attempts

| Fiber and curve | Limit (s) | Elapsed (s) | Result |
|---|---:|---:|---|
| (109,84) e_minus | 300 | 300.13 | timeout |
| (144,137) uv | 300 | 300.134 | timeout |
| (123,116) e_minus | 300 | 300.115 | timeout |
| (123,116) e_plus | 300 | 300.113 | timeout |
| (125,102) e_plus | 300 | 300.12 | timeout |
| (149,18) e_plus | 300 | 300.123 | timeout |
| (140,137) uv | 300 | 300.12 | timeout |

The GP input, output, warnings and precision setting are recorded for each attempt. No L-value is inferred from a timeout.
