"""Estimate serial core hours using observed production chunks after warmup."""
import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

def main():
    times = defaultdict(list)
    remaining = defaultdict(int)
    with open(sys.argv[1]) as stream:
        for row in csv.DictReader(stream):
            if row['stage'] != 'production_candidate':
                continue
            key = row['reference_id'], row['model']
            done = int(row['checkpoint_steps'])
            remaining[key] += max(0, int(row['target_total_steps']) - done)
            if not done:
                continue
            for path in Path(row['run_manifest']).parent.glob('chunk-*/chunk.json'):
                data = json.loads(path.read_text())
                start, end = data['start_step'], data['end_step']
                if start >= int(row['equilibration_steps']) and end <= done:
                    times[key].append(data['elapsed_seconds_with_sampling'] / (end - start))
    out = csv.writer(sys.stdout)
    out.writerow(['reference','model','remaining_steps','blocks','median_s_step','core_hours'])
    for key, steps in sorted(remaining.items()):
        rate = statistics.median(times[key])
        out.writerow([*key, steps, len(times[key]), rate, steps*rate/3600])

if __name__ == '__main__':
    main()
