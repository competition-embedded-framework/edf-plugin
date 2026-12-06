# Phase 3 checklists (thesis section 5.4)

## Component and sensor selection

| Criterion | Question | Source |
|---|---|---|
| Measurement range | Does the sensor range cover the quantity's range with slack? | DPR variable parameters |
| Accuracy and resolution | Sensor error + converter error below the required accuracy? (LSB = V_FS / 2^N, converted to the quantity's unit, leaving room for noise, non-linearity, offset) | DPR |
| Dynamic response | Sensor + conditioning bandwidth compatible with the sampling rate? | DPR |
| Temperature range | Part/board range covers the sector's temperature code? Without board range: most limiting component, or a test | Robustness matrix |
| Protection and fixing | Enclosure and connector meet the sector's IP and vibration? | Robustness matrix; ISO 20653 |
| Electrical interface | Output type and supply compatible with the defined interface? | DAT interface table |
| Availability and docs | Stock, lead time, complete datasheet and an alternative equivalent? | Schedule; BOM |

AEC-Q100 temperature grades for ICs go from grade 0 (−40 to +150 °C) to grade 3 (−40 to +85 °C).

## BOM minimum fields

Item and designator (U3, R12); description and value (function, value, package); manufacturer and
manufacturer part number (unambiguous); quantity per board; supplier, supplier code and unit price
on purchase date; approved equivalent; temperature range and automotive qualification;
**traceability (REQ or INT)**.

## Schematic review before layout

- [ ] Connectors and pinout match the DAT interface table
- [ ] Component values and power ratings checked
- [ ] Input protections for the electrical code (range, overvoltage, dips, reverse polarity, transients)
- [ ] Anti-aliasing and overvoltage protection on analog inputs
- [ ] Decoupling on every supply pin
- [ ] Test points and debug/programming access
- [ ] Estimated consumption vs DAT energy budget
- [ ] ERC clean (or every waiver explained)

## Bring-up steps (record each in the log)

a) visual inspection — solder joints, polarity, shorts; b) continuity/resistance between rails and
ground before power; c) first power-up on a current-limited bench supply, measured vs expected
current; d) each regulator's voltage at test points; e) minimal firmware, each peripheral alone
(communication, ADC, memory, radio). Note every modification. Existing bench logs in the repo count
if they carry date, configuration and result of each step.

## Phase 3 artifacts and review criteria

| Artifact | Minimum content | Reviewer checks |
|---|---|---|
| BOM | Fields above | Every item with manufacturer code and REQ or INT; temperature compatible with sector |
| Schematic | Sheets per DAT block; connectors per interface table; input protections | Inspection review recorded |
| Fabrication files | Gerber, drill, BOM, placement; revision on the board | Generated from an identified repo version |
| Bring-up log | Steps a)–e), measurements, modifications | As-built configuration recorded; consumption sent to Phase 5 |
| Source code | Layers, state machine, coding standard, README | Release numbered and tagged in the repo |
| Module verification report | TSTs, instruments, results | Every REQ allocated to the module verified or with an open NC |
