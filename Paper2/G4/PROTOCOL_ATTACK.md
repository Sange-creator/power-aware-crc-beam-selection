# G4 attacks on the S2 result (SIMULATED). Written 2026-12-23 after the gate, before running

The gate verdict cannot change here. Question: do the simple rule (Hybrid) and the frozen Ray2 average survive realistic errors in what they are given? San Francisco and Columbus, 40 splits per tower, 6 and 25 sweeps, no retraining.

| Attack | What is damaged (inputs only; true powers unchanged) |
|---|---|
| gps3, gps10 | every user position has Gaussian error of 3 m or 10 m per axis, local sweeps included |
| drop | 20% of buildings missing from the map |
| flat | every building 9 m high (heights unknown, as in Nepal) |

Expectation: gps10 hurts both strongly; flat changes little because most walls exceed the 6 m tower. A method "survives" an attack if its readings rise by less than 20% and its miss stays at or below 10% + 2 SE.
