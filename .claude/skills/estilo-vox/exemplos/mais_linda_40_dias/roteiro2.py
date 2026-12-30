# mesmo vídeo, no tempo da voz nova: cada ação roda em velocidade normal na palavra; a sobra vai para as pausas
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roteiro as R
from roteiro import render, folha
JAN = [(0, 1.1, .05), (2.2, 3.1, .34), (3.42, 5.4, .42), (6.14, 6.75, .70), (6.82, 7.45, 1.1), (7.52, 8.15, 1.84), (8.36, 9.0, 2.12), (9.72, 10.68, 2.5), (10.72, 11.4, 2.84), (11.55, 13.4, 3.33),
       (13.62, 15.05, 3.61), (15.92, 16.5, 3.37), (17.1, 17.6, 3.28), (17.8, 18.2, 3.15), (18.6, 18.95, 3.45), (19.16, 19.42, 3.7), (19.5, 20.9, 3.75), (21.05, 22.8, 3.7)]
A = [0.] + [x for a, b, d in JAN for x in (a, b)][1:]; N = [0.] + [x+d for a, b, d in JAN for x in (a, b)][1:]
assert all(np.diff(N) > 0) and all(np.diff(A) > 0); DUR = N[-1]
velho = lambda t: float(np.interp(t, N, A)); novo = lambda t: float(np.interp(t, A, N))
def quadro(t): return R.quadro(velho(t))
if __name__ == '__main__':
    if sys.argv[1] == 'folha': folha(quadro, [float(x) for x in sys.argv[3].split(',')], sys.argv[2], *(int(v) for v in sys.argv[4:]))
    else: render(__file__, DUR, sys.argv[2], ini=0.)
