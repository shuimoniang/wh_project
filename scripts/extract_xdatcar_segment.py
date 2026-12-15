import argparse
import re
from pathlib import Path


FRAME = re.compile(rb"Direct configuration=\s*(\d+)\s*")


def split_frames(raw):
    lines = raw.splitlines(keepends=True)
    first = next(index for index, line in enumerate(lines) if FRAME.fullmatch(line))
    header = lines[:first]
    atoms = sum(map(int, header[-1].split()))
    segments = []
    for start in range(first, len(lines), atoms + 1):
        block = lines[start : start + atoms + 1]
        match = FRAME.fullmatch(block[0])
        if not match or len(block) != atoms + 1:
            raise ValueError(f"Unexpected or truncated XDATCAR record at line {start + 1}")
        step = int(match[1])
        if not segments or step <= segments[-1][-1][0]:
            segments.append([])
        segments[-1].append((step, block))
    return header, segments


def main():
    parser = argparse.ArgumentParser(description="Extract one contiguous indexed run from XDATCAR")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--segment", type=int, required=True, help="Zero-based segment index")
    parser.add_argument("--expected-step-gap", type=int, required=True)
    args = parser.parse_args()
    header, segments = split_frames(args.source.read_bytes())
    for index, segment in enumerate(segments):
        print(f"segment={index} frames={len(segment)} steps={segment[0][0]}..{segment[-1][0]}")
    selected = segments[args.segment]
    if args.expected_step_gap <= 0 or any(
        later[0] - earlier[0] != args.expected_step_gap for earlier, later in zip(selected, selected[1:])
    ):
        raise ValueError("The selected segment does not have the requested uniform step gap")
    with args.output.open("xb") as output:
        output.writelines(header)
        for _, block in selected:
            output.writelines(block)


if __name__ == "__main__":
    main()
