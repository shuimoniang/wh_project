"""Check same-structure phase flags and directional transport across the common window."""
import argparse
import json
from pathlib import Path
from statistics import geometric_mean

import matplotlib.pyplot as plt
import numpy as np

from .matched_direction import fit, matched
from .summarize_diffusion import read_csv, write_csv
from .zig650_snapshot import DIGEST


def main(out):
    root = Path("results/recheck/zig650")
    sources = [Path("results/recheck/combined90/current/tables"), root/"current/tables"]
    rows = [r for source in sources for r in read_csv(source/"diffusion_results.csv")]
    errors = [r for source in sources for r in read_csv(source/"benchmark_errors.csv")]
    data = []
    for row in matched(rows, errors):
        path = Path(row["qc"])
        qc = json.loads(path.read_text())
        meta = json.loads((Path(qc["run"])/"run.json").read_text())
        diag = qc["structure_diagnostic"]
        t = int(row["temperature_K"])
        ps = (qc["total_steps"] - 10000)/1000
        if (meta["structure_sha256"] != DIGEST or meta["temperature_K"] != t
                or diag["structural_risk_flag"] or row["structure_review"] != "pass"
                or ps != (100 if t == 650 else 200)):
            raise ValueError(row["run_id"])
        total, dc, dp, ratio, ac, ap = fit(path, ps/10, ps/4)
        np.testing.assert_allclose(total, float(row["D_cm2_s"]), rtol=1e-9, atol=0)
        data.append(dict(run_id=row["run_id"], model=row["model"], T_K=t, production_ps=ps,
                         order=diag["median_framework_coherent_ratio"],
                         exchange_ps=diag["max_persistent_shell_change_ps"],
                         D=total, Dc=dc, Dperp=dp, ratio=ratio, alpha_c=ac, alpha_perp=ap))
    out.mkdir(exist_ok=False)
    write_csv(out/"directions.csv", list(data[0]), data)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2), layout="constrained")
    temps = [650, 700, 800]
    for m, color, label in (("mace", "#235f94", "MACE"), ("chgnet", "#00785c", "CHGNet"),
                            ("reference", "#923c20", "Qi AIMD")):
        values = []
        for i, t in enumerate(temps):
            group = [r for r in data if r["T_K"] == t and r["model"] == m]
            if m == "reference":
                pair = [r for r in errors if r["reference_id"] == "qi_zig2" and int(r["temperature_K"]) == t]
                assert len(pair) == 2 and len({r["reference_D_cm2_s"] for r in pair}) == 1
                value, lo, hi = [float(pair[0][k]) for k in ("reference_D_cm2_s", "reference_display_low_cm2_s", "reference_display_high_cm2_s")]
            else:
                ds = [r["D"] for r in group]
                value, lo, hi = geometric_mean(ds), min(ds), max(ds)
                ratios = [r["ratio"] for r in group]
                axes[1].scatter([i+(-.08 if m == "mace" else .08)]*len(group), ratios, color=color,
                                label=label if i == 0 else None, marker="o" if m == "mace" else "^")
                print(m, t, len(group), min(ratios), max(ratios), min(r["order"] for r in group),max(r["exchange_ps"] for r in group))
            values.append(value)
            axes[0].errorbar(1000/t, value, yerr=[[value-lo],[hi-value]], color=color, fmt="o", capsize=4)
        x = 1000/np.array(temps)
        axes[0].plot(x, np.exp(np.polyval(np.polyfit(x, np.log(values), 1), x)), color=color, label=label)
    axes[0].set(yscale="log", xlabel="1000 / T (K⁻¹)", ylabel="D (cm²/s)", title="Common temperature fit")
    axes[1].set(xticks=range(3), xticklabels=temps, xlabel="Temperature (K)", ylabel="D along c / D perpendicular", title="Directional estimates by seed")
    axes[1].axhline(1, ls="--", color="gray")
    for ax in axes:
        ax.legend(frameon=False, fontsize=8)
        ax.grid(alpha=.15)
    fig.savefig(out/"common.svg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="New output directory")
    main(parser.parse_args().out)
