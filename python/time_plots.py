"""
TimePlot
--------
Reusable matplotlib-based time series widget for Tkinter.

Embeds a Matplotlib Figure inside a Tk window using FigureCanvasTkAgg and
exposes an `update()` method that appends a new sample (single value or a
list of values) and re-draws the chart. The X-axis is a sliding window of
the last `time_window` seconds, so the chart behaves like a real-time
oscilloscope.

Used by `main.py` to render the temperature and light-intensity plots in
the sensor dashboard.
"""

import tkinter
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import datetime
import numpy as np


class TimePlot:
    def __init__(self, root, label, time_window=20):
        # Sliding-window length (in seconds) shown on the X-axis
        self.time_window = time_window

        # Matplotlib figure + single subplot embedded inside the Tk widget
        self.fig = Figure(dpi=100)
        self.ax = self.fig.add_subplot()
        self.ax.set_xlabel('')
        self.label = label

        # Sample buffers (timestamps on X, sensor values on Y)
        self.x = []
        self.y = []

        # Attach the matplotlib canvas to the parent Tk widget
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(
            side=tkinter.TOP, fill=tkinter.BOTH, expand=True
        )

    def update(self, new_val):
        """Append a new sample and redraw the plot.

        `new_val` may be a scalar or a list of values (one per series). When
        plotting multiple series, each call must pass the same number of
        values so the per-series lines stay aligned.
        """
        t = datetime.datetime.now()

        self.x.append(t)
        self.y.append(new_val)

        # First sample: create the line(s) and the legend
        if len(self.y) == 1:
            self.line = self.ax.plot(self.x, self.y)
            self.ax.legend(self.line, self.label, loc='upper left')
        else:
            # Subsequent samples: just update the existing line data
            if isinstance(self.line, list):
                for l, y in zip(self.line, np.array(self.y).T):
                    l.set_data(self.x, y)

        # Keep the X-axis showing only the last `time_window` seconds
        self.ax.set_xlim(
            t - datetime.timedelta(seconds=self.time_window), t
        )

        # Auto-scale Y-axis with 10% padding around min/max
        if len(self.y) > 1:
            maximum = np.array(self.y).max()
            minimum = np.array(self.y).min()
            v_padding = (maximum - minimum) * 0.1
            self.ax.set_ylim(minimum - v_padding, maximum + v_padding)

        self.fig.autofmt_xdate()
        self.canvas.draw()
