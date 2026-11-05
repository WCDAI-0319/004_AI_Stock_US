"""Validate declared research inputs and task evidence; never starts a task."""
import argparse
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate_manifest(manifest):
    if not isinstance(manifest, dict) or not isinstance(manifest.get('datasets'), list):
        raise ValueError('datasets must be a list')
    for item in manifest['datasets']:
        try:
            start = dt.date.fromisoformat(item['start'])
            end = dt.date.fromisoformat(item['end'])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError('dataset requires valid start and end') from exc
        if start > end or end >= dt.date(2026, 1, 1):
            raise ValueError('invalid range or 2026 data in research manifest')


def validate_task(state, task):
    if not state.get('task_id') or state.get('task_id') != task.get('task_id'):
        raise ValueError('task ID mismatch')
    status = state.get('status')
    if status == 'PUBLISHED_NOT_ADMITTED' and state.get('native_codex_started') is not False:
        raise ValueError('not admitted cannot claim native execution')
    if status == 'RUNNING':
        required = ('writer', 'native_thread_id', 'accepted_input_blob_sha')
        if state.get('native_codex_started') is not True or any(not state.get(k) for k in required):
            raise ValueError('RUNNING requires native execution identity')


def fields(path):
    result = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        match = re.fullmatch(r'([a-z_]+):\s*(.*?)\s*', line)
        if match:
            key, value = match.groups()
            if key in result:
                raise ValueError(f'duplicate field {key} in {path}')
            result[key] = {'true': True, 'false': False, 'null': None}.get(value, value)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / 'DATA/SOURCE_MANIFEST.json')
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
        validate_manifest(manifest)
        state = fields(ROOT / 'CENTRAL/CODEX_JOB_STATE.md')
        task_id = state.get('task_id')
        if not isinstance(task_id, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', task_id):
            raise ValueError('invalid task ID')
        task_path = ROOT / 'RESULTS' / task_id / 'TASK.md'
        task = fields(task_path)
        heading = task_path.read_text(encoding='utf-8').splitlines()[0]
        if not heading.startswith('# '):
            raise ValueError('TASK must begin with its task ID')
        task['task_id'] = heading[2:].strip()
        validate_task(state, task)
        blob = subprocess.run(['git', 'hash-object', 'CENTRAL/CODEX_INPUT.md'], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout.strip()
        if blob != state.get('input_blob_sha'):
            raise ValueError('published INPUT blob differs from STATE')
    except (ValueError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        parser.exit(2, f'BLOCKED: {exc}\n')
    print('PASS: declared date ranges and task state are consistent')
    print(f"datasets={len(manifest['datasets'])}; this does not prove data access, sealing, or native execution")


if __name__ == '__main__':
    main()
