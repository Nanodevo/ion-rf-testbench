# The RF chain of a MAGIC trapped-ion quantum computer, component by component

A study companion for RF test engineering on microwave-controlled
trapped-ion platforms (MAGIC scheme: MAgnetic Gradient Induced
Coupling), anchored in the published Siegen-lineage system
(Piltz et al., Sci. Adv. 2, e1600093 (2016); arXiv:2409.10498).

## Why the RF chain IS the computer

In a MAGIC machine the qubit is the hyperfine ground-state doublet of
171Yb+, split by ~12.64 GHz. A static magnetic gradient along the ion
chain shifts each ion's transition by a different amount, so every
qubit answers to its own microwave frequency: addressing is done in
frequency space, not with focused laser beams. Single-qubit gates are
resonant microwave pulses; two-qubit gates use the gradient-induced
spin-motion coupling, again driven by microwaves. Consequences for the
test engineer:

- **Frequency accuracy** of the chain maps directly to addressing the
  right qubit and not its neighbour (crosstalk).
- **Phase noise** of the carrier converts into qubit dephasing: the
  gate error floor is partly set by the synthesizer's phase noise
  skirt at offsets comparable to gate Rabi frequencies (kHz-MHz).
- **Amplitude stability and flatness** map to Rabi-frequency errors,
  i.e. over- or under-rotation of gates.
- **Pulse timing and switching** (rise time, on/off ratio) map to gate
  duration errors and residual light-shift-like errors.
- **Spurs and harmonics** can drive unintended transitions.

Every test below exists to bound one of these error channels.

---

## A. The microwave (qubit control) chain, source to ion

### 1. Reference oscillator (OCXO / rubidium, 10 MHz)
**What it is:** the timebase every other frequency is derived from;
an oven-stabilized crystal (OCXO) or Rb standard.
**Role here:** its stability and phase noise are inherited by every
synthesized tone; a bad reference degrades all qubits at once.
**Key specs:** Allan deviation (e.g. 1e-12 at 1 s), phase noise at
1 Hz-10 kHz offsets, aging per day.
**How you test it:** compare against a second reference on a frequency
counter (Allan deviation vs averaging time); phase noise analyzer or
cross-correlation measurement on a signal/spectrum analyzer.

### 2. Frequency synthesizer / LO (PLL-based)
**What it is:** phase-locked loop multiplying the 10 MHz reference up
to the ~12.6 GHz region (local oscillator).
**Role here:** provides the carrier that, after mixing with the agile
low-frequency stage, becomes the qubit drive. PLL loop bandwidth
shapes where reference noise ends and VCO noise begins.
**Key specs:** phase noise vs offset (the classic "skirt"), spur
levels (reference spurs at multiples of the comparison frequency),
frequency settling time after a hop.
**How you test it:** spectrum analyzer with phase-noise personality;
check spurs over full span; settling with a fast counter or by
demodulating on a scope.

### 3. DDS / AWG (direct digital synthesis, multi-channel)
**What it is:** digitally generated agile tones (typically up to a few
hundred MHz), one channel per addressed qubit; amplitude, phase and
frequency programmable per pulse.
**Role here:** THE agility of the machine. In frequency-addressing
MAGIC, the DDS supplies each qubit's personal offset frequency and
the pulse envelopes that are the gates themselves. Multi-tone
operation drives several qubits simultaneously.
**Key specs:** spurious-free dynamic range (SFDR), amplitude
resolution, phase-continuity on frequency switching, channel-to-
channel phase coherence and skew, update latency.
**How you test it:** spectrum analyzer for SFDR and images; two
channels into a scope or IQ demodulator for relative phase and skew;
programmed pulse sequences checked on a fast scope (envelope, rise
time, overshoot).

### 4. IQ mixer / single-sideband upconverter
**What it is:** multiplies the DDS signal onto the LO carrier;
IQ topology suppresses the unwanted sideband and carrier.
**Role here:** shifts the agile low-frequency tones up to the
12.6 GHz qubit band while preserving their phase relationships.
**Key specs:** sideband suppression (dBc), carrier/LO leakage (dBc),
conversion loss, IQ amplitude/phase imbalance (which sets achievable
suppression), 1 dB compression.
**How you test it:** spectrum analyzer: inject known I/Q, measure
wanted tone vs image vs LO leakage; sweep drive power for
compression; imbalance calibration by nulling.

### 5. Bandpass filter (12.6 GHz band)
**What it is:** cavity, SAW/BAW (lower bands) or planar filter
passing the qubit band, rejecting images, LO leakage, harmonics.
**Role here:** what the filter does not reject can drive unwanted
transitions or saturate the amplifier.
**Key specs:** insertion loss, passband ripple, group-delay flatness
(pulse fidelity!), rejection at image/LO/harmonic frequencies, return
loss.
**How you test it:** VNA two-port S21/S11 sweep; group delay from the
phase derivative; power handling if before the PA.

### 6. RF switch (pulse gating)
**What it is:** PIN-diode or GaAs switch turning the drive on/off, or
routing between paths.
**Role here:** defines gate pulse edges together with the DDS
envelope; its off-state isolation sets how much residual drive leaks
onto idle qubits between gates.
**Key specs:** isolation (dB, at 12.6 GHz!), insertion loss,
switching time (ns), video feedthrough, settling.
**How you test it:** VNA for loss/isolation in both states; fast scope
with a detector for switching time and settling; repeat over
temperature.

### 7. Variable attenuator (power calibration)
**What it is:** step or voltage-controlled attenuator.
**Role here:** sets and calibrates the Rabi frequency per channel;
closed-loop power leveling uses it.
**Key specs:** attenuation accuracy and repeatability per step,
insertion phase change vs setting (phase-invariant attenuation
matters for coherent control!), frequency flatness.
**How you test it:** VNA S21 magnitude AND phase vs setting; power
meter cross-check at the operating point.

### 8. Driver amplifier + power amplifier (PA)
**What it is:** the gain stages bringing the drive to the watt level
the antenna needs.
**Role here:** Rabi frequency scales with B1, i.e. with sqrt(P).
Gain drift = gate-angle drift; nonlinearity creates harmonics and
intermodulation between simultaneously addressed qubits.
**Key specs:** gain and flatness over the band, P1dB / P_sat, AM-PM
conversion (deg/dB, phase shifts with power!), harmonics, IMD3 with
two tones, noise figure, thermal drift, duty-cycle behavior.
**How you test it:** VNA (small-signal S21, watch input power!);
power sweep for P1dB and AM-PM; two-tone IMD on a spectrum analyzer;
long-run drift with a power meter logging; harmonics vs band.

### 9. Isolator / circulator
**What it is:** ferrite device passing power one way, absorbing the
reverse wave.
**Role here:** the antenna near the trap is not a perfect 50-ohm
load; reflected power would pull the PA (AM-PM again) or damage it.
The isolator makes the PA see a stable match.
**Key specs:** insertion loss, isolation (dB), bandwidth, power
rating of the internal load.
**How you test it:** VNA S21 forward vs reverse (S12); return loss of
its input with the output intentionally mismatched.

### 10. Directional coupler (power monitor tap)
**What it is:** four-port passive device diverting a defined fraction
(-20/-30 dB) of forward and reflected power to detectors.
**Role here:** the eyes of the automated leveling loop and the
health monitor of the chain (a rising reflected-power reading means
something moved or broke near the trap).
**Key specs:** coupling factor accuracy, directivity (how well it
separates forward from reflected), insertion loss.
**How you test it:** VNA on all port pairs; directivity via matched
and shorted terminations.

### 11. Coaxial cables and connectors (SMA/2.92 mm)
**What it is:** the plumbing; at 12.6 GHz, mechanical parts with
electrical personality.
**Role here:** loss steals Rabi frequency; phase length drifts with
temperature and bending (coherent control cares!); bad connector
torque is the classic intermittent fault.
**Key specs:** loss per meter at band, phase stability vs flexure and
temperature, return loss, shielding effectiveness.
**How you test it:** VNA insertion loss and return loss; phase drift
while flexing (the "wiggle test"); torque wrench discipline; time-
domain gating / TDR to localize a fault along the line.

### 12. Microwave antenna / near-field conductor at the trap
**What it is:** the final element converting chain output into an
oscillating magnetic field B1 at the ions; in microwave ion traps
often a resonant conductor or dedicated electrode near the chip trap.
**Role here:** its resonance and coupling set how much of your watt
becomes Rabi frequency; its field profile sets addressing uniformity
across the chain.
**Key specs:** input match (S11) at 12.64 GHz, bandwidth, field per
sqrt(watt) at ion position (ultimately calibrated by the ions
themselves via Rabi frequency).
**How you test it:** VNA S11 at the feed (in situ, through the vacuum
feedthrough); the final calibration is a physics measurement: Rabi
flopping vs drive power, ion by ion.

---

## B. The trap-drive (confinement) chain, ~10-50 MHz

### 13. Trap RF source + helical resonator
**What it is:** a Paul trap confines ions with an RF quadrupole field
(hundreds of volts at some tens of MHz). A helical resonator is a
high-Q step-up transformer between a modest amplifier and the trap's
capacitive load.
**Role here:** RF amplitude stability maps to secular-frequency
stability; the motional modes that MAGIC two-qubit gates use live at
frequencies set by this chain. Amplitude noise here becomes motional
heating and gate detuning error.
**Key specs:** resonance frequency and loaded Q with the trap
attached, drive amplitude stability (active stabilization loop),
harmonic content.
**How you test it:** S11 of the resonator+trap to find f0 and Q;
pickup/divider monitoring of the actual trap voltage; long-term
amplitude logging; spectrum of the drive for harmonics/sidebands.

### 14. Magnetic gradient coils + precision current drivers
**What it is:** the "MAGIC" itself: coils (or permanent-magnet
assemblies) producing a static B-field gradient of order tens of T/m
along the ion string.
**Role here:** the gradient sets the qubit-frequency spacing
(addressability) and the spin-motion coupling strength (two-qubit
gate speed). Current noise = qubit frequency noise = dephasing.
**Key specs:** current stability (ppm level), current noise spectral
density, thermal drift, reproducibility after power cycling.
**How you test it:** precision shunt + nanovoltmeter / high-res ADC
logging; noise spectrum with a low-noise preamp + FFT; ultimately the
ions measure it via Ramsey coherence.

---

## C. The instruments you drive daily

- **VNA (vector network analyzer):** S-parameters (match, gain, loss,
  isolation, group delay) of every 1- and 2-port above. Calibration
  (SOLT/TRL) discipline decides whether your numbers mean anything.
- **Spectrum analyzer:** spurs, harmonics, sideband suppression,
  IMD, and with the right option, phase noise.
- **Oscilloscope (fast) + detector:** pulse envelopes, switching
  times, timing alignment between channels.
- **RF power meter (thermal / diode):** the absolute-power truth
  standard the leveling loops and specs trace to.
- **Frequency counter:** absolute frequency and Allan deviation.

## D. From component tests to an end-to-end validation

The campaign logic this repo will implement in simulation:

1. **Per-component acceptance** against a written spec (each section
   above = one protocol with pass/fail limits).
2. **Cascade budget:** predicted chain gain/phase/noise from measured
   component data (scikit-rf cascading) vs the measured full chain:
   discrepancies localize hidden problems.
3. **System-level proxies:** phase-noise budget rolled up to a
   predicted dephasing contribution; power stability rolled up to
   Rabi-angle error (connecting RF metrology to gate fidelity, the
   language the physicists speak).
4. **Automation:** every protocol as a Python script producing a
   timestamped report: instrument settings, raw data, limits,
   verdict. A test that is not automated is a test that will not be
   repeated.

## References

- C. Piltz, T. Sriarunothai, S. Ivanov, S. Woelk, C. Wunderlich,
  "Versatile microwave-driven trapped ion spin system for quantum
  information processing", Science Advances 2, e1600093 (2016).
- "The role of higher-order terms in trapped-ion quantum computing
  with magnetic gradient induced coupling", arXiv:2409.10498.
- D. Pozar, "Microwave Engineering" (transmission lines,
  S-parameters, noise: the vocabulary chapters).
