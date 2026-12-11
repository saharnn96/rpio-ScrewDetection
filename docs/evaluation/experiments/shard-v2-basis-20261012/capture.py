"""Fresh actual application capture, invoked with frozen imports by run_trial."""
import json
import importlib.metadata
from pathlib import Path
import sys
from full_workloads import run

if __name__ == '__main__':
    name, transport, output, redis = sys.argv[1:]
    directory = Path(output)
    records, effects, trial = run(name, transport, directory, redis=json.loads(redis))
    (directory / 'capture-metadata.json').write_text(json.dumps(trial, indent=2) + '\n')
    packages = {}
    for name in ('numpy', 'opencv-python', 'opencv-python-headless', 'PyYAML', 'redis'):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            pass
    (directory / 'environment.json').write_text(json.dumps({
        'python': sys.executable, 'version': sys.version, 'packages': packages}, indent=2) + '\n')
