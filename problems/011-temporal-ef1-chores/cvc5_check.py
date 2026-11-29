"""Run an SMT-LIB 2 file through cvc5 (the second, independent solver for tef1_min.py).

  python3 cvc5_check.py <file.smt2>
"""
import sys
import time

import cvc5

solver = cvc5.Solver()
solver.setOption("produce-models", "true")
sm = cvc5.SymbolManager(solver)
parser = cvc5.InputParser(solver, sm)
parser.setFileInput(cvc5.InputLanguage.SMT_LIB_2_6, sys.argv[1])
t0 = time.time()
while True:
    cmd = parser.nextCommand()
    if cmd.isNull():
        break
    out = cmd.invoke(solver, sm)
    if out.strip():
        print(f"{sys.argv[1]}: {out.strip()} ({time.time() - t0:.1f}s)", flush=True)
