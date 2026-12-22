import numpy as np
from scipy.interpolate import PchipInterpolator
_r=PchipInterpolator([-21,90],[1,1]); _d=.005; _s=[-20.]
while _s[-1]<73.4: _s.append(_s[-1]+_d*float(_r(_s[-1])))
_s=np.array(_s); _o=np.arange(len(_s))*_d; LEN=float(_o[-1]); story=lambda o: float(np.interp(o,_o,_s)); out=lambda s: float(np.interp(s,_s,_o))
