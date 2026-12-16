"""Compare the frozen batch 88 tables and plots, ignoring SVG dates and generated IDs."""
import argparse
from pathlib import Path
import re
from xml.etree import ElementTree


def normalized(path):
    svg = path.read_text()
    tree = ElementTree.fromstring(svg)
    ids = [e.attrib["id"] for e in tree.iter() if "id" in e.attrib]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate SVG ids: {path}")
    mapping = {name: f"generated{i}" for i, name in enumerate(ids) if re.fullmatch("(?:[mp]|image)[0-9a-f]{10}", name)}
    svg = re.sub(r"<dc:date>[^<]+</dc:date>", "", svg)
    return re.sub(r'(?<=id=")(?:[mp]|image)[0-9a-f]{10}(?=")|(?<=#)(?:[mp]|image)[0-9a-f]{10}(?=[")])',
                  lambda m: mapping[m.group()], svg)


def check(out):
    root = Path("results/recheck")
    for name in ("coverage.csv", "released_msd.csv", "error_envelope.csv", "beta_audit.csv"):
        if (out / name).read_bytes() != (root / "rebuild88" / name).read_bytes():
            raise ValueError(name)
    for original in ("post88/duration_window.svg", "live85/beta_order_pair.svg", "combined67/chg_bounds.svg",
                     "chg700-long/core_msd.svg", "rebuild88/coverage.svg",
                     "beta648/registry_1729_2718_3141.svg", "sulfur_registry34.svg",
                     "combined88/current/prx_li3ps4_transport_benchmark.svg",
                     "combined88/current/qi_zig2_transport_benchmark.svg"):
        target = out / "snapshot/current" if original.startswith("combined88/") else out
        if normalized(root / original) != normalized(target / Path(original).name):
            raise ValueError(original)
    print("Matched four current tables and nine SVG figures")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    check(parser.parse_args().out)
