"""Persistent native accelerator, with exact certificate checks and fallback."""
from fractions import Fraction
from pathlib import Path
import subprocess


class Linear:
    def __init__(self, fallback):
        self.fallback = fallback
        executable = Path(__file__).with_name('linear.exe')
        self.process = subprocess.Popen([str(executable)], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, text=True, bufsize=1) if executable.exists() else None

    def close(self):
        if self.process is not None:
            self.process.stdin.close()
            self.process.wait()
            self.process.stdout.close()

    def __call__(self, rows, m):
        if self.process is None:
            return self.fallback(rows, m)
        self.process.stdin.write(str(len(rows)) + ' ' + str(m) + '\n' +
                                 '\n'.join(' '.join(map(str, row)) for row in rows) + '\n')
        self.process.stdin.flush()
        output = self.process.stdout.readline().split()
        if output == ['OVERFLOW']:
            return self.fallback(rows, m)
        if output and output[0] == 'SAT':
            x = list(map(Fraction, output[1:]))
            if len(x) != m or any(v < 0 for v in x) or any(sum(a*b for a, b in zip(row, x)) < 1 for row in rows):
                raise RuntimeError('invalid native linear feasibility certificate')
            return x, None
        if output and output[0] == 'UNSAT':
            count = int(output[1])
            if len(output) != 2+2*count:
                raise RuntimeError('invalid native conflict length')
            weights = [(int(output[j]), Fraction(output[j+1])) for j in range(2, len(output), 2)]
            if not weights or any(not 0 <= i < len(rows) or w <= 0 for i, w in weights):
                raise RuntimeError('invalid native conflict coefficients')
            if any(sum(w*rows[i][j] for i, w in weights) > 0 for j in range(m)):
                raise RuntimeError('invalid native Farkas certificate')
            return None, sorted({i for i, _ in weights})
        raise RuntimeError('native linear service failed: ' + ' '.join(output))
