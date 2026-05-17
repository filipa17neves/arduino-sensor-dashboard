"""
GUI
---
Tkinter dashboard that visualises four sensor streams coming from the
Arduino board over the serial port:

  * Temperature (TMP36) — line chart, with raw value and moving average
  * Light intensity (LDR) — line chart
  * Distance (HC-SR04 ultrasonic) — horizontal progress bar
  * Humidity (DHT11) — arc gauge

The window is sized to a fixed background image and uses absolute (`place()`)
layout. Real-time sample streaming is handled by `main.py`, which reads the
serial port in a background thread and pushes values into this GUI.
"""

import tkinter as tk
from tkinter import ttk, PhotoImage
import datetime
from tkinter.scrolledtext import ScrolledText

from time_plots import TimePlot


class GUI(tk.Tk):
    def __init__(self, title, legends):
        super().__init__()
        # Fixed-size window — layout uses absolute coordinates matched to
        # the background image
        self.geometry('1153x497')
        self.title('Data Analysis')
        self.resizable(False, False)

        # Background image (must live next to this file)
        self.background = PhotoImage(file='apagado1.png')
        self.background_label = tk.Label(self, image=self.background)
        self.background_label.place(x=0, y=0)

        # --- Temperature line chart (left) ---------------------------------
        self.temp_label = tk.Label(
            self, text='Temperature Analysis',
            fg="#003152", bg='white', font='Helvetica 10 bold',
        )
        self.temp_label.place(x=150, y=126)

        self.timePlot1 = TimePlot(self, legends, time_window=40)
        self.timePlot1.canvas.get_tk_widget().place(
            x=100, y=145, width=250, height=260,
        )

        # --- Light-intensity line chart (right) ----------------------------
        self.light_label = tk.Label(
            self, text='Light Analysis',
            fg="#003152", bg='white', font='Helvetica 10 bold',
        )
        self.light_label.place(x=855, y=126)

        self.timePlot2 = TimePlot(self, ['LDR'], time_window=40)
        self.timePlot2.canvas.get_tk_widget().place(
            x=775, y=145, width=280, height=260,
        )

        # --- Distance progress bar (centre top) ----------------------------
        self.distance_label = tk.Label(
            self, text='Distance Analysis',
            fg="#003152", bg='white', font='Helvetica 10 bold',
        )
        self.distance_label.place(x=475, y=140)
        self.pb = ttk.Progressbar(
            self, orient='horizontal', mode='determinate',
            maximum=100, length=280,
        )
        self.pb.place(x=400, y=170)

        # --- Humidity arc gauge (centre bottom) ----------------------------
        self.humidity_label = tk.Label(
            self, text='Humidity Analysis',
            fg="#003152", bg='white', font='Helvetica 10 bold',
        )
        self.humidity_label.place(x=480, y=205)
        self.canvas = tk.Canvas(
            self, width=150, height=150, bg='white', highlightthickness=0,
        )
        self.canvas.place(x=460, y=235)
        # Initially empty arc (extent=0); update_progress() rotates it.
        self.arc = self.canvas.create_arc(
            30, 30, 130, 130, start=0, extent=0, style='arc', width=10,
        )

        # --- Exit button ---------------------------------------------------
        self.exit = tk.Button(
            self, command=lambda: self.destroy(),
            text='Exit', fg="white", bg='#003152',
        )
        self.exit.place(x=1070, y=460, width=50)

        # --- "Lights on" / "lights off" overlay used as proximity warning --
        self.light_on_img = PhotoImage(file='acesas.png')
        self.light_off_img = PhotoImage(file='apagado3.png')
        self.luzlabel = tk.Label(
            self, image=self.light_on_img,
            highlightthickness=0, borderwidth=0,
        )
        self.luzlabel.place(x=5, y=0)

        # --- Footer (course title + authors + year) ------------------------
        self.footer_course = tk.Label(
            self, text='Instrumentation and Control',
            font='Helvetica 9 bold', bg='white', fg='#003152',
        )
        self.footer_course.place(x=460, y=380)
        self.footer_author1 = tk.Label(
            self, text='Filipa Neves',
            font='Helvetica 7 bold', bg='white', fg='#003152',
        )
        self.footer_author1.place(x=505, y=395)
        self.footer_author2 = tk.Label(
            self, text='Maria João Mota',
            font='Helvetica 7 bold', bg='white', fg='#003152',
        )
        self.footer_author2.place(x=495, y=410)
        self.footer_year = tk.Label(
            self, text='2022/2023',
            font='Helvetica 8 bold', bg='white', fg='#003152',
        )
        self.footer_year.place(x=510, y=430)

    def update_progress(self, progress):
        """Update the humidity arc (0–100 -> 0–360 degrees)."""
        self.canvas.itemconfigure(self.arc, extent=progress / 100. * 360)

    def update_time(self):
        """Refresh a clock label every second (optional, not wired by default)."""
        current_time = datetime.datetime.now().strftime('%H:%M:%S')
        time_label.config(text=current_time)
        time_label.after(1000, update_time)

        time_label = tk.Label(
            self, font='Helvetica 10', fg='#003152', bg='white',
        )
        time_label.place(x=510, y=420)

    def hide_label(self):
        """Hide the lights overlay (used as visual warning toggle)."""
        gui.luzlabel.pack_forget()


if __name__ == "__main__":
    # Quick standalone test of the layout (no serial data)
    gui = GUI("Test", ["Legend"])
    gui.mainloop()
