"""Check a complete 800 K CHGNet extension, including its continuation boundary."""
import csv
import json
import sys
from pathlib import Path

from .audit_boundary import audit
from .crossing_review import review
from .extension_review import validate_parent
from .experiment_inventory import completed_steps
from .review_hot_windows import windows
from .shell_events import inspect


def main(seed, out):
    run = Path("results/extensions") / f"qi_zig2_800K_chgnet_{seed}"
    meta = json.loads((run/"run.json").read_text())
    parent, device = validate_parent(run, meta, "chgnet", 800, seed)
    if completed_steps(run) != 210000 or completed_steps(parent) != 110000:
        raise ValueError(run)
    tables = {
        "cross": ("seed low_ps high_ps D_all D_within change_pct cross_fraction_low cross_fraction_high",
                  list(review(seed, 800, "chgnet"))),
        "windows": ("id start_ps end_ps mean_K order exchange_ps risk framework_2ps_A2 li_2ps_A2",
                    list(windows(run, 800, 210000))),
        "shell": ("id cadence_fs atom_index species first_ps last_ps span_ps recovered n_sets initial_S mode_S mode_fraction median_r5_minus_r4_A",
                  list(inspect(run, 210000))),
    }
    if device == "cpu":
        tables["boundary"] = (
            "id device start_step ps mean_K mean_E_atom_eV first_step_max_A max_step_A order shell_change_ps framework_msd_0p5ps_A2 li_msd_0p5ps_A2",
            list(audit(run, 10)))
    if len(tables["windows"][1]) != 20:
        raise ValueError("Expected twenty windows")
    for key, (header, rows) in tables.items():
        with (out/f"{key}{seed}.csv").open("x", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header.split())
            writer.writerows(rows)


if __name__ == "__main__":
    main(int(sys.argv[1]), Path(sys.argv[2]))
