"""Draws the Blaze fonts: Mono, Sans and Serif in five weights each.

python build.py                    everything, into fonts/
python build.py all DIR            everything, into DIR
python build.py Sans DIR           one family
python build.py Sans-Bold DIR      one font
"""
import os, sys, time
os.environ['SOURCE_DATE_EPOCH'] = '1766448000'      # the same bytes on every run
from concurrent.futures import ThreadPoolExecutor
from subprocess import run
from styles import WEIGHTS

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = min(4, os.cpu_count() or 1)

def one(family, weight, out):
    """Every font is drawn in its own process."""
    if family == 'Mono': command = ['mono.py', weight, out]
    else: command = ['-c', f'import family; family.save({family!r}, {weight!r}, {out!r})']
    return run([sys.executable, *command], cwd=HERE).returncode

if __name__ == '__main__':
    which, out = (sys.argv[1:] + ['all', os.path.join(HERE, 'fonts')][len(sys.argv) - 1:])[:2]
    family, _, weight = which.partition('-')
    jobs = [(f, w, os.path.abspath(out)) for f in ('Mono', 'Sans', 'Serif') for w in WEIGHTS if family in ('all', f) and weight in ('', w)]
    if not jobs: sys.exit(__doc__)
    start = time.time()
    with ThreadPoolExecutor(JOBS) as pool: failed = [job for job, code in zip(jobs, pool.map(lambda job: one(*job), jobs)) if code]
    print(f'{len(jobs) - len(failed)} fonts in {time.time() - start:.0f} s'); sys.exit(failed and f'failed: {failed}' or 0)
