# Chain cascade acceptance report

Chain: driver amp -> BPF(800 MHz) -> isolator -> coupler -> 2 m coax

| check | measured | limit | verdict |
|---|---|---|---|
| G1 gain at f0 >= 24 dB | 23.88 | >= 24.0 | FAIL |
| G2 in-band ripple <= 1.0 dB | 0.52 | <= 1.0 | PASS |
| G3 rejection at f0-2 GHz >= 30 dB | 52.08 | >= 30.0 | PASS |
| G3 rejection at f0+2 GHz >= 30 dB | 55.87 | >= 30.0 | PASS |
| G4 input return loss >= 10 dB | 11.75 | >= 10.0 | PASS |

**Overall: FAIL**

Method: synthetic S-parameters cascaded with scikit-rf; swap in measured Touchstone (.s2p) files per component to turn this into a real acceptance run.
