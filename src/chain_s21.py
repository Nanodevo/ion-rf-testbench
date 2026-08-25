#!/usr/bin/env python3
"""Cascade budget of a MAGIC-style 12.6 GHz qubit-drive chain.

Models each component of the microwave chain as a two-port network
(synthetic S-parameters with realistic shapes), cascades them with
scikit-rf, and grades the result against a written spec, producing
the kind of timestamped pass/fail report an RF test engineer hands
over. All component values are plausible-by-datasheet, not measured:
this is the methodology bench, ready to swap in Touchstone files from
real instruments.

Chain: driver amp -> bandpass filter -> isolator -> coupler (thru)
       -> 2 m cable -> antenna feed

Spec (example acceptance limits at f0 = 12.6428 GHz):
  G1: chain small-signal gain at f0        >= 24 dB
  G2: gain ripple within f0 +/- 250 MHz    <= 1.0 dB
  G3: rejection at f0 +/- 2 GHz            >= 30 dB below in-band gain
  G4: input return loss at f0              >= 10 dB

Outputs: build/chain_s21.png, build/chain_report.md
"""

import pathlib
import sys

import numpy as np
import skrf as rf

F0 = 12.6428  # GHz, 171Yb+ hyperfine qubit transition
freq = rf.Frequency(8, 18, 1001, "ghz")
f = freq.f  # Hz
f_ghz = f / 1e9

build = pathlib.Path(__file__).resolve().parent.parent / "build"
build.mkdir(exist_ok=True)


def two_port(s21_lin, s11_lin, s12_lin=None):
    """Assemble a reciprocal-ish 2-port from magnitude arrays."""
    n = len(f)
    s = np.zeros((n, 2, 2), dtype=complex)
    s[:, 1, 0] = s21_lin
    s[:, 0, 1] = s12_lin if s12_lin is not None else s21_lin
    s[:, 0, 0] = s11_lin
    s[:, 1, 1] = s11_lin
    return rf.Network(frequency=freq, s=s)


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def lin(x_db):
    return 10 ** (x_db / 20)


# ---- components (synthetic but shaped like their datasheets) ----------

# Driver amplifier: 30 dB gain, gentle 2-pole rolloff above 15 GHz,
# input match -14 dB
amp_gain = lin(30) / (1 + (f_ghz / 15.0) ** 4)
amp = two_port(amp_gain, np.full_like(f, lin(-14)), np.full_like(f, lin(-40)))

# Bandpass filter: 4th-order Butterworth-like around f0, 800 MHz BW,
# 1.2 dB insertion loss
bw = 0.8
h = 1 / np.sqrt(1 + ((f_ghz - F0) / (bw / 2)) ** 8)
bpf = two_port(lin(-1.2) * h, np.where(h > 0.7, lin(-16), lin(-1)))

# Isolator: 0.5 dB forward loss, 23 dB reverse isolation
iso = two_port(np.full_like(f, lin(-0.5)),
               np.full_like(f, lin(-18)),
               np.full_like(f, lin(-23)))

# Directional coupler through-path: 0.3 dB loss
cpl = two_port(np.full_like(f, lin(-0.3)), np.full_like(f, lin(-20)))

# 2 m coax: 0.75 dB/m at 12.6 GHz, sqrt(f) scaling
cable_loss_db = -0.75 * 2 * np.sqrt(f_ghz / F0)
cable = two_port(lin(cable_loss_db), np.full_like(f, lin(-22)))

chain = amp ** bpf ** iso ** cpl ** cable
s21_db = db(chain.s[:, 1, 0])
s11_db = db(chain.s[:, 0, 0])

# ---- grade against the spec ------------------------------------------
i0 = np.argmin(np.abs(f_ghz - F0))
in_band = np.abs(f_ghz - F0) <= 0.25
gain_f0 = s21_db[i0]
ripple = s21_db[in_band].max() - s21_db[in_band].min()
rej_lo = gain_f0 - s21_db[np.argmin(np.abs(f_ghz - (F0 - 2)))]
rej_hi = gain_f0 - s21_db[np.argmin(np.abs(f_ghz - (F0 + 2)))]
rl_f0 = -s11_db[i0]

checks = [
    ("G1 gain at f0 >= 24 dB",            gain_f0, ">=", 24.0),
    ("G2 in-band ripple <= 1.0 dB",       ripple,  "<=", 1.0),
    ("G3 rejection at f0-2 GHz >= 30 dB", rej_lo,  ">=", 30.0),
    ("G3 rejection at f0+2 GHz >= 30 dB", rej_hi,  ">=", 30.0),
    ("G4 input return loss >= 10 dB",     rl_f0,   ">=", 10.0),
]

rows, all_pass = [], True
for name, val, op, limit in checks:
    ok = val >= limit if op == ">=" else val <= limit
    all_pass &= ok
    rows.append(f"| {name} | {val:.2f} | {op} {limit} | "
                f"{'PASS' if ok else 'FAIL'} |")

# ---- outputs ----------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(f_ghz, s21_db)
ax[0].axvline(F0, color="crimson", ls="--", lw=1,
              label=f"qubit band {F0} GHz")
ax[0].axvspan(F0 - 0.25, F0 + 0.25, color="crimson", alpha=0.08)
ax[0].set(xlabel="frequency (GHz)", ylabel="S21 (dB)",
          title="Chain gain: amp + BPF + isolator + coupler + cable")
ax[0].legend()
ax[1].plot(f_ghz, s11_db, color="darkorange")
ax[1].axvline(F0, color="crimson", ls="--", lw=1)
ax[1].set(xlabel="frequency (GHz)", ylabel="S11 (dB)",
          title="Chain input match")
for a in ax:
    a.grid(alpha=0.3)
fig.tight_layout()
png = build / "chain_s21.png"
fig.savefig(png, dpi=160)

report = build / "chain_report.md"
report.write_text(
    "# Chain cascade acceptance report\n\n"
    f"Chain: driver amp -> BPF({bw*1000:.0f} MHz) -> isolator -> "
    "coupler -> 2 m coax\n\n"
    "| check | measured | limit | verdict |\n|---|---|---|---|\n"
    + "\n".join(rows)
    + f"\n\n**Overall: {'PASS' if all_pass else 'FAIL'}**\n\n"
    "Method: synthetic S-parameters cascaded with scikit-rf; swap in "
    "measured Touchstone (.s2p) files per component to turn this into "
    "a real acceptance run.\n")

print(f"gain@f0 = {gain_f0:.2f} dB | ripple = {ripple:.2f} dB | "
      f"RL = {rl_f0:.1f} dB | overall: {'PASS' if all_pass else 'FAIL'}")
print("wrote", png)
print("wrote", report)
sys.exit(0 if all_pass else 1)
