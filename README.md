# Exclusive-UPC-NLO

Exclusive J/ψ and Υ production at NLO in the dipole picture, for protons and nuclei.

Code and NLO calculation by Jani Penttala
([JaniPenttala/NLO_VM_production](https://github.com/JaniPenttala/NLO_VM_production)). Please cite
[arXiv:2104.02349](https://arxiv.org/abs/2104.02349) and [arXiv:2204.14031](https://arxiv.org/abs/2204.14031).

## Dipole fits

All in `cpp/data/`, one config per fit in `cpp/config_files/`.

| Fit | Evolution | Running coupling | Target | Data folder | Reference |
|---|---|---|---|---|---|
| NLO HERA fits | KCBK, ResumBK, TBK | Bal+SD or parent | p (Au for some) | `dipole-*.dip` | [2007.01645](https://arxiv.org/abs/2007.01645) |
| KCBK MAP | KCBK | Bal+SD or parent | p, Pb | `kcbk_2506.00487/` | [2506.00487](https://arxiv.org/abs/2506.00487) |
| NLO-BK MV | full NLO BK | Bal+SD | p, Pb | `nlobk_2604.22332/` | [2604.22332](https://arxiv.org/abs/2604.22332) |

The proton (fixed σ0/2) and Pb dipoles of the last two fits come from
[hejajama/nlobk_dipole_nucleus](https://github.com/hejajama/nlobk_dipole_nucleus).

| Fit | σ0/2 [mb] | C² |
|---|---:|---:|
| KCBK MAP, parent | 20.7 | 663 |
| KCBK MAP, Bal+SD | 9.08 | 1.74 |
| NLO-BK MV, Bal+SD | 22.8 | 9.83 |

**Nuclei:** one dipole file per impact parameter b = 0, 2, 4, … GeV⁻¹, integrated over b in the code.
Beyond the b where the nucleus is thinner than one proton (A T_A(b) σ0/2 = 1), the code uses
A T_A(b) σ0/2 × the proton dipole. That b depends on the fit (Pb: 27.8, 33.1, 33.5 GeV⁻¹ for
the three fits above).

## Build

Needs CMake, GSL, and [nlodisfit](https://github.com/hejajama/nlodisfit) built in `nlodisfit/`
next to this repository.

```bash
cd cpp && mkdir -p build && cd build && cmake .. && make
```

## Run

Pick the calculation at the bottom of `cpp/calculate_amplitudes.sh`, e.g.

```bash
#                   config                     fixed  value  W range   L      T     meson    accuracy
calculate_amplitude A208-kcbk-map-parent-0.00  Q2     0.01   50 1000   false  true  upsilon  2
```

then run `./calculate_amplitudes.sh` from `cpp/`. Results go to `cpp/output/`.
