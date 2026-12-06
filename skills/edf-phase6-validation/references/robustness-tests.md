# Robustness tests selectable with common equipment (thesis Quadro 30)

For ground vehicles, from ISO 16750-1 (2006), -2 (2012, 2023), -3 (2012) and -4 (2010). Check the
edition your team must use. For other categories, the profile's `environment` section lists the
reference standards; when none applies, adapt the *idea* of the test (what it simulates) and record
the team-defined level in a DEC.

| Test | Reference | What it simulates | Minimum functional status |
|---|---|---|---|
| Supply voltage across the code's range | ISO 16750-2 §4.2 | Operation at minimum and maximum voltage | A |
| Overvoltage (18 V for 60 min, 12 V systems) | ISO 16750-2 §4.3.1.1 | Generator regulator failure | C |
| Transient overvoltage (18 V for 400 ms) | ISO 16750-2:2023 §4.3.2 | Load switching on the vehicle network | B |
| Slow decrease and increase of voltage | ISO 16750-2 §4.5 | Gradual battery discharge and recharge | A within range; D outside |
| Momentary drop and micro-interruption | ISO 16750-2 §4.6.1 | A fuse blowing in another circuit | B |
| Reverse polarity | ISO 16750-2 §4.7 | Battery connected backwards | A after replacing fuses |
| Open line, single and bursts | ISO 16750-2 §4.9 | Contact opening in a connection | C |
| Short circuit on signal and load lines | ISO 16750-2 §4.10.2 | Inputs/outputs shorted to supply or ground | C |
| Low and high temperature operation | ISO 16750-4 §5.1.1.2, §5.1.2.2 | Operation at the limits of the temperature code | A |
| Temperature cycling | ISO 16750-4 §5.3.1 | Temperature changes over the life | A |
| Vibration | ISO 16750-3 §4.1 | Vibration at the mounting location | A during the test |
| Dust and water | ISO 16750-4 §7; ISO 20653 | IP required for the sector | Per the IP code |

Functional status classes (ISO 16750-1): **A** all functions normal during and after; **B** all
functions during, some may go outside tolerance, back to normal after; **C** some functions do not
work during, back to normal after; **D** does not work during, needs reset/restart after; **E**
works only after repair or replacement.

Record for each test the **operating mode** of the device under load (ISO 16750-1:2023 §5).

**Test to failure** when a spare unit exists: pass/fail plans tell little about failure modes;
testing to failure shows the distance between the specified limit and the real capability.
