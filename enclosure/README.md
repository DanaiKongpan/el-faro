# Enclosure — biomimetic clay passive cooling

Design track for the clay cooling layer (rice-husk ceramic, evaporative + thermal-mass
+ buoyancy convection). Conceptual basis is in the COMPASS '26 paper; this folder holds
the design files and the empirical thermal data as it accumulates.

## Hard constraint from thermal testing (2026-12-08)

Under sustained inference with the lid closed, the CPU peaked **87–91 °C** (high
threshold 86 °C). **The enclosure cannot be hermetic.** It needs ventilation openings
aligned to the laptop's fan intake/exhaust, possibly a 5 V USB fan. Clay stabilizes
temperature and buffers diurnal swings but does not evacuate heat from a CPU under load
on its own.

Raw data: `../data/thermal/thermal_tests.csv`.

## Open design items
- Map each laptop model's fan intake/exhaust before cutting openings.
- Repeat the thermal test **inside** an enclosure prototype (current data is bare, lid closed).
- Expose the two front status LEDs (steady = power, blinking = activity) through the shell.
