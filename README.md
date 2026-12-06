# CP2K: valid cell vectors without a positive entry are rejected

Benchmark for the CP2K pull request "Accept cell vectors A, B, C that have no positive entry".

PR: https://github.com/cp2k/cp2k/pull/6794

## Issue

`read_cell_from_input` in `src/cell_methods.F` decides whether the cell vectors A, B, C were given in the input with `IF (ANY(read_mat(:, :) > eps))`. This tests whether any entry of the cell matrix is positive, not whether any entry is nonzero. A valid right-handed cell whose entries are all zero or negative, for example A = (0, 0, -a), B = (0, -a, 0), C = (-a, 0, 0) (determinant +a³), is therefore rejected with

```
No meaningful cell information is read from parser!
```

The fix tests the absolute value, `IF (ANY(ABS(read_mat(:, :)) > eps))`. The whole change (one line) is in `cell_parser_fix.diff`.

## Test set

All 12 inputs of the k-point runs of the CP2K SCF convergence test set (https://github.com/JWilhelm/CP2K_SCF_convergence) that the current CP2K master rejected: the conventional cubic cell (two atoms) of bcc Li, Na, V, Nb and Ta, each with the basis sets used there (aug-TZVP-MOLOPT-GTH tier-2 = `aug-TZ2`, ccGRB-Q, and for Li and Na cc-pVQZ-GTH). The cell vectors of all 12 inputs are A = (0, 0, -a), B = (0, -a, 0), C = (-a, 0, 0).

Setup of all runs: PBE, GTH pseudopotentials (`POTENTIAL_UZH`), cutoff 600 Ry, REL_CUTOFF 60 Ry, Monkhorst-Pack k-mesh (`25x25x25` to `35x35x35`), Fermi-Dirac smearing at 300 K, diagonalisation with Broyden mixing (ALPHA 0.15, BETA 0.4), EPS_SCF 1e-9. The cc-pVQZ-GTH basis file `BASIS_ccGTO_YE` (converted from github.com/hongzhouye/ccgto) is in this repository; the inputs name it by the absolute path on the cluster where they ran.

Folders:

- `current_master/<system>/<basis>/`: the input with the negative cell vectors, run with the current CP2K master b97038e937.
- `with_fix/negative_vectors/<system>/<basis>/`: the same input, run with b97038e937 plus the one-line fix.
- `with_fix/positive_vectors/<system>/<basis>/`: the same structure with A = (a, 0, 0), B = (0, a, 0), C = (0, 0, a), run with the fix.

## Result

The current CP2K master aborts in 12 of 12 inputs. With the fix, all 12 run; the energy agrees with the one of the same structure with positive cell vectors within 8.8e-11 Ha, with the same number of SCF steps. Energies as printed in the outputs; ΔE = E(negative vectors) - E(positive vectors). `make_table.py` reads all outputs and writes `table.md`.

| system | basis | k-mesh | negative cell vectors (Å) | current CP2K master | with fix: E (Ha), SCF steps | positive cell vectors, with fix: E (Ha), SCF steps | ΔE (Ha) |
|---|---|---|---|---|---|---|---|
| bcc Li (`li_bulk_double`) | aug-TZVP-MOLOPT-GTH tier-2 | 31x31x31 | A=(0, 0, -3.44); B=(0, -3.44, 0); C=(-3.44, 0, 0) | aborts: No meaningful cell information | -14.945456826117812, 11 | -14.945456826118379, 11 | 5.7e-13 |
| bcc Li (`li_bulk_double`) | cc-pVQZ-GTH | 31x31x31 | A=(0, 0, -3.44); B=(0, -3.44, 0); C=(-3.44, 0, 0) | aborts: No meaningful cell information | -14.945898233504478, 13 | -14.945898233503460, 13 | -1.0e-12 |
| bcc Li (`li_bulk_double`) | ccGRB-Q | 31x31x31 | A=(0, 0, -3.44); B=(0, -3.44, 0); C=(-3.44, 0, 0) | aborts: No meaningful cell information | -14.947449101060561, 12 | -14.947449101058446, 12 | -2.1e-12 |
| bcc Na (`na_bulk_double`) | aug-TZVP-MOLOPT-GTH tier-2 | 25x25x25 | A=(0, 0, -4.23); B=(0, -4.23, 0); C=(-4.23, 0, 0) | aborts: No meaningful cell information | -95.850271202229507, 14 | -95.850271202229337, 14 | -1.7e-13 |
| bcc Na (`na_bulk_double`) | cc-pVQZ-GTH | 25x25x25 | A=(0, 0, -4.23); B=(0, -4.23, 0); C=(-4.23, 0, 0) | aborts: No meaningful cell information | -0.455118914061589, 12 | -0.455118914061970, 12 | 3.8e-13 |
| bcc Na (`na_bulk_double`) | ccGRB-Q | 25x25x25 | A=(0, 0, -4.23); B=(0, -4.23, 0); C=(-4.23, 0, 0) | aborts: No meaningful cell information | -95.847612567714108, 14 | -95.847612567714165, 14 | 5.7e-14 |
| bcc Nb (`nb_bcc_double`) | aug-TZVP-MOLOPT-GTH tier-2 | 31x31x31 | A=(0, 0, -3.3); B=(0, -3.3, 0); C=(-3.3, 0, 0) | aborts: No meaningful cell information | -113.249444792847811, 14 | -113.249444792820540, 14 | -2.7e-11 |
| bcc Nb (`nb_bcc_double`) | ccGRB-Q | 31x31x31 | A=(0, 0, -3.3); B=(0, -3.3, 0); C=(-3.3, 0, 0) | aborts: No meaningful cell information | -113.256530388306544, 14 | -113.256530388328144, 14 | 2.2e-11 |
| bcc Ta (`ta_bcc_double`) | aug-TZVP-MOLOPT-GTH tier-2 | 31x31x31 | A=(0, 0, -3.31); B=(0, -3.31, 0); C=(-3.31, 0, 0) | aborts: No meaningful cell information | -116.356255028662702, 16 | -116.356255028656221, 16 | -6.5e-12 |
| bcc Ta (`ta_bcc_double`) | ccGRB-Q | 31x31x31 | A=(0, 0, -3.31); B=(0, -3.31, 0); C=(-3.31, 0, 0) | aborts: No meaningful cell information | -116.353008028444137, 14 | -116.353008028410798, 14 | -3.3e-11 |
| bcc V (`v_bcc_double`) | aug-TZVP-MOLOPT-GTH tier-2 | 35x35x35 | A=(0, 0, -3.02); B=(0, -3.02, 0); C=(-3.02, 0, 0) | aborts: No meaningful cell information | -142.609977865216933, 14 | -142.609977865245384, 14 | 2.8e-11 |
| bcc V (`v_bcc_double`) | ccGRB-Q | 35x35x35 | A=(0, 0, -3.02); B=(0, -3.02, 0); C=(-3.02, 0, 0) | aborts: No meaningful cell information | -142.597285545019503, 16 | -142.597285545107894, 16 | 8.8e-11 |

## Regtest of the pull request

`regtest_Si8/` holds the input of the new regtest `tests/QS/regtest-nonortho/Si8_cell_vectors_non_positive.inp` (cubic cell of diamond Si, 8 atoms, A = (0, 0, -5.431 Å), B = (0, -5.431 Å, 0), C = (-5.431 Å, 0, 0), PBE, DZVP-MOLOPT-SR-GTH, `2x2x2` k-mesh) and the same structure with positive cell vectors. The regtest in the pull request additionally switches off the k-point restart file (10 MiB); the energy is unchanged.

| run | binary | result |
|---|---|---|
| `current_master` | current CP2K master b97038e937 | aborts: No meaningful cell information is read from parser! |
| `with_fix_negative_vectors` | current CP2K master ac741e6bd2 plus the fix | E = -31.467701833002362 Ha, 10 SCF steps |
| `with_fix_positive_vectors` | current CP2K master ac741e6bd2 plus the fix | E = -31.467701833019156 Ha, 10 SCF steps |
