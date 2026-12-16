"""Directional decomposition for the paired LGPS comparison."""
import csv
import json
from math import isclose
from pathlib import Path


def main():
    root = Path("results/recheck/chg700-long")
    with (root / "snapshot/tables/diffusion_results.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    records = []
    for row in rows:
        if (row["reference_id"] != "qi_zig2" or row["status"] != "released_per_seed"
                or int(row["temperature_K"]) not in (600, 700, 800)):
            continue
        transport = json.loads(Path(row["qc"]).with_name("transport.json").read_text())
        length = (transport["frames"] - 1) * transport["frame_dt_fs"] / 1000
        assert length in (100, 200) and transport["coordinate_mode"] == "continuous"
        fits = [transport["windows"][f"li_{axis}_c_msd_A2"][1]
                for axis in ("parallel", "perpendicular")]
        assert all(f["lag_ps"] == [length / 10, length / 4] for f in fits)
        dc, dp = [f["candidate_D_cm2_per_s"] for f in fits]
        assert min(dc, dp) > 0 and isclose((dc + 2 * dp) / 3, float(row["D_cm2_s"]))
        records.append([row["model"], row["temperature_K"], row["seed"], length, dc, dp,
                        dc / dp, *(f["log_slope"] for f in fits)])
    assert len({tuple(r[:3]) for r in records}) == len(records) == 14
    with (root / "direction.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("model T_K seed ps Dc_cm2_s Dperp_cm2_s ratio alpha_c alpha_perp".split())
        writer.writerows(records)


if __name__ == "__main__":
    main()
