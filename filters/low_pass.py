#!/bin/python3

# Note: on Ubuntu, install a virtual environment and start the script from within with:
# python3 <scriptname>

import numpy as np
import matplotlib.pyplot as plt
import control

dB=True
Hz=False
deg=True

# transfer function of a 2nd order filter
G_x = 0.2*control.tf([0.5,1],[1.5,0.5,1])

# transfer function of a 1st order low-pass filter, equiv. 1/(0.5s+1)
G_lp = control.tf([1],[0.5,1])

# transfer function of a 1st order high-pass filter, equiv. s/(0.5s+1)
G_hp = control.tf([1, 0],[0.5,1])

G = G_x

print(G)

w = np.logspace(-1.5,1,200)

control.bode(G,w,Hz=Hz,dB=dB,deg=deg)

plt.tight_layout()

ax1,ax2 = plt.gcf().axes     # get subplot axes

plt.sca(ax1)                 # magnitude plot
plt.title("Gain at Crossover = {0:.3g}".format(1))

plt.sca(ax2)                 # phase plot
plt.title("Crossover Frequency = {0:.3g} rad/sec".format(1))
plt.show()
