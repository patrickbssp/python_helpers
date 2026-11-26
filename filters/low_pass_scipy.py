#!/bin/python3

from scipy import signal
import numpy as np
import matplotlib.pyplot as plt

mag_col = 'black'
phase_col = 'red'

# transfer function of a 2nd order filter
G_x = [[0.5,1],[1.5,0.5,1]]

# transfer function of a 1st order low-pass filter, equiv. 1/(0.5s+1)
G_lp = [[1],[0.5,1]]

# transfer function of a 1st order high-pass filter, equiv. s/(0.5s+1)
G_hp = [[1, 0],[0.5,1]]

G = signal.TransferFunction(*G_hp)

print(G)

w_range = np.logspace(-2, 2, 200)
w, mag, phase = signal.bode(G, w_range)

fig, ax = plt.subplots()

ax.semilogx(w, mag, color=mag_col)
ax.set(xlabel = 'Frequency (rad/s)', ylabel = 'Magnitude (dB)')
ax2 = ax.twinx()
ax2.semilogx(w, phase, color=phase_col)
ax2.set(ylabel = 'Phase (deg)', color=phase_col)
ax2.tick_params(axis='y', labelcolor=phase_col)
ax2.set_yticks([90,45,0])
plt.grid()
plt.show()
