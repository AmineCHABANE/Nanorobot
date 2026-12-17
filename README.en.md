# Nanorobot: printable magnetic microrobots

[![tests](https://github.com/AmineCHABANE/Nanorobot/actions/workflows/tests.yml/badge.svg)](https://github.com/AmineCHABANE/Nanorobot/actions/workflows/tests.yml) · **[Français](README.md)** · [References](docs/references.md) · [Cite](CITATION.cff)

An open catalogue of **324 magnetic microrobots** built on **17 printable parametric architectures**, covering 19 application domains. Each one comes with its print file, a physics simulation, and the open-source ESP32 driver that turns it on and off. Every robot passes automated tests: printable geometry, low-Reynolds swimming simulation, and firmware safety (about 380 tests run in CI). The designs are starting points: validate each one with a first print, then share your measurements.

Most of the code comments and documentation are in French. The code itself, the file formats and the commands are easy to use without reading French.

![Architectures](docs/images/architectures.png)

## Windows all-in-one tool

`Nanorobot.exe` bundles the catalogue browser, STL export, custom helix designer, coil calculator, swarm planner, characterisation and the control panel, with no command line needed. See [appli/README.md](appli/README.md) (in French).

## Quick start

```bash
python3 scripts/catalogue.py --stl build/stl        # 324 robots, 309 STL files (boolean-unioned, watertight)
python3 scripts/helice.py helix.stl --longueur 150 --tours 4   # a custom helical swimmer
python3 controle/calcul/bobines_helmholtz.py --champ 10 --rayon 30   # size your Helmholtz coils
pip install -r requirements-tests.txt && python -m pytest -q tests
```

## What is inside

| Path | What it does |
| --- | --- |
| `scripts/formes.py` | 17 parametric geometries, printed with two-photon lithography (µm scale) or a desktop resin printer (mm scale) |
| `scripts/simulation.py` | Resistive-force theory for helices, step-out frequency, Adler model above step-out, sedimentation including the magnetic coating, tumbling and rolling, Reynolds number, NdFeB dipole interactions |
| `scripts/essaim.py` | **Frequency-addressed swarms.** Solves the robot × frequency velocity matrix so that 2 to 4 robots under one uniform field each reach their own target, in 1D or 2D |
| `scripts/recalage.py` | Fits the model (pitch, step-out, magnetic efficiency) to measured speeds |
| `controle/firmware/` | ESP32 + 3 × BTS7960 three-axis rotating-field driver |
| `controle/web/pilote.html` | Browser control panel (WebSerial: Chrome or Edge), nothing to install |
| `scripts/essaim_boucle.py` | Closed-loop swarm control: replans from measured positions, robust to 20 % model error |
| `controle/pilote_auto/` | Camera autopilot with A* obstacle avoidance, multi-robot tracking, **automatic characterisation** (frequency sweep → measured step-out → recalibrated simulation) |
| `catalogue/` | All robots as JSON, CSV and Markdown: application, dimensions, functionalisation, simulated speed, maturity |
| `tests/` | Geometry (watertight, single body, minimum feature size, fuzzing), physics, firmware run on a PC against a mocked Arduino, web protocol |

The firmware accepts `ON`, `OFF`, `F`, `B`, `DIR`, `REV`, `SENS`, `HOLD`, `CAL`, `CALAUTO`, `SEQ ADD/RUN/LIST/CLEAR` and `STATUS`. Its safety layer rejects non-finite values and malformed lines. It also enforces a thermal budget on the coils, a hardware watchdog, a 10-minute timeout and a hardware plus software emergency stop.

## Architectures

| Code | Design | Size | Fabrication |
| --- | --- | --- | --- |
| NAG / CAG / FOU / FOR | Helical swimmer, with cargo cage, fork or drill tip | 60–270 µm | Two-photon + Ni/Ti |
| NAF | Biodegradable helical swimmer | 60–200 µm | Two-photon + bare iron |
| CUL / PEL / BRO / SPH | Tumbler, scraper, brush roller, Janus sphere | 30–450 µm | Two-photon + Ni |
| AGI | Rotating micro-stirrer | 80–300 µm | Two-photon + Ni/Ti |
| DUO / TRI / QUA | 2, 3 or 4 swimmers that are independently addressable | groups | Two-photon + Ni/Ti |
| MIL / CUM | Millimetre swimmer and tumbler for education (run in glycerol) | 6–20 mm | Desktop resin + NdFeB magnet |
| CUB | Self-assembling modular cube with a free NdFeB sphere | 3–8 mm | Desktop resin |
| PIN | Gripper with two free NdFeB spheres: field along their axis grips, perpendicular field opens | 6–12 mm | Flexible resin |

## Safety by design

No robot stores energy or can replicate. They move only inside an external magnetic field, so switching the field off stops everything. Read [docs/surete.md](docs/surete.md).

## Contributing

The most valuable contribution is a **measurement**: print a robot, film it, and open an issue with the "Print or measurement result" template. Every measurement recalibrates the model for everyone. Follow [the measurement protocol](docs/protocole-validation.md) (in French) and see the [technology atlas](https://aminechabane.github.io/Nanorobot/en/technologies.html). See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/references.md](docs/references.md).

## Licences

Hardware and design files: [CERN-OHL-S 2.0](LICENCE-MATERIEL.txt). Software: [MIT](LICENCE-LOGICIEL.txt).
