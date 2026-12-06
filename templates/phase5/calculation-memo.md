# Power calculation memo — v[ ]

Organised so it can also serve as the electrical memo required at technical inspection, if the
rulebook asks for one.

## Premises

Battery: [model, chemistry, nominal capacity] · Usable fraction f_u: [ ] (from datasheet) · Margin
m: [ ] (ageing and temperature) · Reference scenario: [ ] h · Generation on board: yes/no.

## 1. Load inventory summary

See `load-inventory.csv`. Share of values measured: __ % .

## 2. Protection coordination (I_B ≤ I_n ≤ I_Z)

| Branch | I_B (A) | Fuse/breaker I_n (A) | Derating at sector temperature | Voltage rating | Breaking capacity | Wire section | I_Z at sector temperature (A) | OK? |
|---|---|---|---|---|---|---|---|---|

Selectivity: for each branch, the module input protections it feeds and how their time–current
curves separate: __ .

## 3. Voltage drop ΔV = 2·ρ·L·I_B / S

| Branch | L (m) | I_B (A) | S (mm²) | ΔV (V) | Voltage at the farthest load at end of discharge | Regulator minimum input | OK? |
|---|---|---|---|---|---|---|---|

## 4. Autonomy C_min = Σ(I_i·t_i)·(1+m) / f_u

| Load | I_i (A) | t_i (h) | I·t (Ah) |
|---|---|---|---|
| **Total** | | | |

C_min = __ Ah vs available __ Ah. Discharge voltage curve vs modules' minimum voltage: __ .
Rule limits on capacity/chemistry: __ (item).

## 5. Connectors

| Connector | Current per contact | Ways | IP vs sector | Lock | Rule requirement |
|---|---|---|---|---|---|
