# ion-rf-testbench

RF test engineering for a MAGIC-style trapped-ion quantum computer,
practiced end to end in simulation: the microwave chain that drives
171Yb+ hyperfine qubits at 12.64 GHz, modeled component by component,
cascaded, and graded against written acceptance specs with automated
pass/fail reports.

In a MAGIC machine (MAgnetic Gradient Induced Coupling) qubits are
addressed by frequency, not by focused laser beams, so the RF chain's
phase noise, amplitude stability, spurs and timing map directly onto
gate error. Testing the chain IS testing the computer. The study that
motivates each test lives in
[docs/components.md](docs/components.md): every component of the
chain, what it does in the system, its key specs, and how a test
engineer proves it (VNA, spectrum analyzer, power meter, scope).

## First result: the cascade budget catches a real miss

`src/chain_s21.py` cascades a synthetic driver amp, bandpass filter,
isolator, coupler and 2 m of coax with scikit-rf and grades the chain:

| check | measured | limit | verdict |
|---|---|---|---|
| G1 gain at f0 | 23.88 dB | >= 24 dB | **FAIL** |
| G2 in-band ripple | 0.52 dB | <= 1.0 dB | PASS |
| G3 rejection at f0 +/- 2 GHz | > 30 dB | >= 30 dB | PASS |
| G4 input return loss | 11.8 dB | >= 10 dB | PASS |

The first acceptance run fails by 0.12 dB: the loss stack-up
(filter 1.2 + isolator 0.5 + coupler 0.3 + cable 1.5 dB) eats the
driver's margin. That is the point of a cascade budget: it catches
fraction-of-a-dB shortfalls before integration, and turns them into a
concrete engineering choice (one dB more driver gain, or lower-loss
cable). The script exits non-zero on FAIL, CI-style.

![chain](build/chain_s21.png)

## Roadmap (each step = one written protocol + one script + one report)

1. **Cascade gain/match budget** - done (above).
2. **Phase-noise budget**: reference -> PLL -> chain, rolled up to a
   dephasing contribution at gate-relevant offsets.
3. **Pulse fidelity**: switch timing + group delay -> gate envelope
   distortion.
4. **Two-tone IMD**: simultaneous multi-qubit drive
   intermodulation on a compressing PA.
5. **Trap-drive chain**: helical resonator S11, Q, amplitude
   stability -> secular frequency stability.
6. **Automated campaign**: run all protocols, collect one machine
   health report.

Swap-in point for reality: every synthetic component is a scikit-rf
`Network`; replacing it with a measured Touchstone (.s2p) file from a
VNA turns the same scripts into real acceptance tooling.

## Run

```bash
python -m venv .venv && .venv/bin/pip install scikit-rf numpy matplotlib
.venv/bin/python src/chain_s21.py
```

## References

- C. Piltz et al., "Versatile microwave-driven trapped ion spin
  system for quantum information processing", Science Advances 2,
  e1600093 (2016).
- "The role of higher-order terms in trapped-ion quantum computing
  with magnetic gradient induced coupling", arXiv:2409.10498.
- D. Pozar, "Microwave Engineering", 4th ed.

Companion project: [QuREA](https://github.com/Nanodevo/qurea), an
autonomous research agent that studies MAGIC two-qubit gate physics -
this repo covers the hardware chain that physics runs on.
