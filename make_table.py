"""Table of all test cases: current CP2K master (abort) vs. the fix, negative vs. positive cell vectors."""
import pathlib, re

root = pathlib.Path(__file__).parent
basis_name = {"aug-TZ2": "aug-TZVP-MOLOPT-GTH tier-2", "ccGRB-Q": "ccGRB-Q", "cc-pVQZ": "cc-pVQZ-GTH"}
system_name = {"li_bulk_double": "bcc Li", "na_bulk_double": "bcc Na", "v_bcc_double": "bcc V", "nb_bcc_double": "bcc Nb", "ta_bcc_double": "bcc Ta"}

def read(path):
    text = path.read_text()
    energy = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", text)
    steps = re.findall(r"SCF run converged in\s+(\d+) steps", text)
    abort = "No meaningful cell information is read from parser!" in text
    return (energy[-1] if energy else None), (steps[-1] if steps else None), abort

def cell(inp):
    lines = inp.read_text().splitlines()
    vec = {l.split()[0]: l.split()[1:4] for l in lines if re.match(r"\s+[ABC]\s", l)}
    return "; ".join(f"{k}=({', '.join(f'{float(x):g}' for x in vec[k])})" for k in "ABC")

def kmesh(inp):
    return "x".join(re.search(r"MONKHORST-PACK\s+(\d+)\s+(\d+)\s+(\d+)", inp.read_text()).groups())

rows = ["| system | basis | k-mesh | negative cell vectors (Å) | current CP2K master | with fix: E (Ha), SCF steps | positive cell vectors, with fix: E (Ha), SCF steps | ΔE (Ha) |",
        "|---|---|---|---|---|---|---|---|"]
n_abort = n_run = 0
for d in sorted((root / "current_master").glob("*/*")):
    name = d.relative_to(root / "current_master")
    _, _, abort = read(d / "run.out")
    e_neg, s_neg, _ = read(root / "with_fix/negative_vectors" / name / "run.out")
    e_pos, s_pos, _ = read(root / "with_fix/positive_vectors" / name / "run.out")
    n_abort += abort
    n_run += e_neg is not None
    inp = root / "with_fix/negative_vectors" / name / "run.inp"
    rows.append(f"| {system_name[name.parts[0]]} (`{name.parts[0]}`) | {basis_name[name.parts[1]]} | {kmesh(inp)} | {cell(inp)} | "
                f"{'aborts: No meaningful cell information' if abort else 'runs'} | {e_neg}, {s_neg} | {e_pos}, {s_pos} | "
                f"{float(e_neg) - float(e_pos):.1e} |")
(root / "table.md").write_text("\n".join(rows) + "\n")
print("\n".join(rows))
print(f"current master aborts in {n_abort} of {len(rows) - 2}; with the fix {n_run} of {len(rows) - 2} run")
