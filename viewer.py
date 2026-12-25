"""PixelPlanet desktop viewer. Requires Python with Tkinter."""
import random
import shutil
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from pixelplanet import PLANET_TYPES, generate

BG = '#10141e'
PANEL = '#1a2130'
FIELD = '#252e40'
TEXT = '#eff3f6'
MUTED = '#aebbd0'
ACCENT = '#a6edc4'


class PlanetViewer:
    def __init__(self, root):
        self.root = root
        root.title('PixelPlanet')
        root.configure(bg=BG)
        root.resizable(False, False)
        self.temp = tempfile.TemporaryDirectory(prefix='pixelplanet-')
        self.image_path = Path(self.temp.name) / 'preview.png'
        self.image = None
        self.current_seed = None
        self.history = ''
        self.current_description = ''
        self.seed = tk.StringVar()
        self.planet_type = tk.StringVar(value='earthlike')
        self.status = tk.StringVar(value='Ready')

        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('Planet.TCombobox', fieldbackground=FIELD, background=FIELD,
                        foreground=TEXT, arrowcolor=TEXT, bordercolor=FIELD,
                        padding=8, font=('Segoe UI', 10))
        style.map('Planet.TCombobox', fieldbackground=[('readonly', FIELD)],
                  foreground=[('readonly', TEXT)], selectbackground=[('readonly', FIELD)],
                  selectforeground=[('readonly', TEXT)])
        root.option_add('*TCombobox*Listbox.background', FIELD)
        root.option_add('*TCombobox*Listbox.foreground', TEXT)
        root.option_add('*TCombobox*Listbox.selectBackground', '#465a6a')

        shell = tk.Frame(root, bg=BG, padx=24, pady=20)
        shell.pack(fill='both', expand=True)
        header = tk.Frame(shell, bg=BG)
        header.pack(fill='x', pady=(0, 18))
        tk.Label(header, text='PixelPlanet', bg=BG, fg=TEXT,
                 font=('Segoe UI', 22, 'bold')).pack(anchor='w')
        tk.Label(header, text='Generate a world. Explore its story.', bg=BG, fg=MUTED,
                 font=('Segoe UI', 10)).pack(anchor='w', pady=(2, 0))

        content = tk.Frame(shell, bg=BG)
        content.pack()
        map_panel = tk.Frame(content, bg=PANEL, padx=12, pady=12)
        map_panel.grid(row=0, column=0, sticky='n', padx=(0, 16))
        self.preview = tk.Label(map_panel, bg=FIELD, width=512, height=512)
        self.preview.pack()
        self.preview.configure(width=0, height=0)
        self.button(map_panel, 'Export world card', self.save_card).pack(fill='x', pady=(10, 0))

        side = tk.Frame(content, bg=PANEL, width=310, height=610, padx=20, pady=18)
        side.grid(row=0, column=1, sticky='nsew')
        side.grid_propagate(False)
        side.columnconfigure(0, weight=1)
        tk.Label(side, text='CREATE A WORLD', bg=PANEL, fg=MUTED,
                 font=('Segoe UI', 9, 'bold')).grid(row=0, column=0, sticky='w')
        tk.Label(side, text='Planet type', bg=PANEL, fg=TEXT,
                 font=('Segoe UI', 10)).grid(row=1, column=0, sticky='w', pady=(14, 5))
        ttk.Combobox(side, textvariable=self.planet_type, values=list(PLANET_TYPES),
                     state='readonly', style='Planet.TCombobox').grid(row=2, column=0, sticky='ew')
        tk.Label(side, text='Seed', bg=PANEL, fg=TEXT,
                 font=('Segoe UI', 10)).grid(row=3, column=0, sticky='w', pady=(12, 5))
        entry = tk.Entry(side, textvariable=self.seed, bg=FIELD, fg=TEXT, insertbackground=TEXT,
                         relief='flat', font=('Segoe UI', 11), highlightthickness=1,
                         highlightbackground=FIELD, highlightcolor=ACCENT)
        entry.grid(row=4, column=0, sticky='ew', ipady=8)
        entry.bind('<Return>', lambda event: self.generate_seed())
        self.button(side, 'Generate planet', self.generate_seed, True).grid(row=5, column=0, sticky='ew', pady=(14, 6))
        self.button(side, 'Surprise me', self.generate_random).grid(row=6, column=0, sticky='ew')
        self.button(side, 'Save PNG', self.save).grid(row=7, column=0, sticky='ew', pady=(6, 0))
        self.button(side, 'View history', self.show_history).grid(row=8, column=0, sticky='ew', pady=(6, 0))
        tk.Frame(side, bg='#394355', height=1).grid(row=9, column=0, sticky='ew', pady=10)
        tk.Label(side, text='WORLD DETAILS', bg=PANEL, fg=MUTED,
                 font=('Segoe UI', 9, 'bold')).grid(row=10, column=0, sticky='w')
        self.details = tk.Label(side, text='', bg=PANEL, fg=TEXT, justify='left', anchor='nw',
                                wraplength=270, font=('Segoe UI', 10))
        self.details.grid(row=11, column=0, sticky='nw', pady=(8, 0))
        tk.Label(shell, textvariable=self.status, bg=BG, fg=MUTED,
                 font=('Segoe UI', 9)).pack(anchor='w', pady=(12, 0))
        root.protocol('WM_DELETE_WINDOW', self.close)
        self.generate_random()

    def button(self, parent, label, command, primary=False):
        return tk.Button(parent, text=label, command=command, relief='flat', cursor='hand2',
                         bg=ACCENT if primary else FIELD, fg=BG if primary else TEXT,
                         activebackground='#c0f5d5' if primary else '#39485c',
                         activeforeground=BG if primary else TEXT,
                         font=('Segoe UI', 10, 'bold'), pady=8, highlightthickness=0)

    def generate_seed(self):
        try:
            seed = int(self.seed.get().strip())
        except ValueError:
            messagebox.showerror('Invalid seed', 'Enter a whole number for the seed.', parent=self.root)
            return
        try:
            description = generate(seed, 128, 4, self.image_path, self.planet_type.get())
            image = tk.PhotoImage(file=str(self.image_path))
        except (OSError, tk.TclError) as exc:
            messagebox.showerror('Could not generate planet', str(exc), parent=self.root)
            return
        self.image = image
        self.current_seed = seed
        self.current_description = description
        self.seed.set(str(seed))
        self.preview.configure(image=self.image)
        summary, _, self.history = description.partition('\nHistory:\n')
        self.details.configure(text='\n'.join(line for line in summary.splitlines()
                                              if not line.startswith(('Map: ', 'Seed: '))))
        self.status.set(f'Generated seed {seed} · {self.planet_type.get().capitalize()}')

    def show_history(self):
        if self.history:
            messagebox.showinfo('Planet history', self.history, parent=self.root)

    def generate_random(self):
        self.seed.set(str(random.SystemRandom().randrange(1_000_000_000)))
        self.generate_seed()

    def save(self):
        if self.image is None:
            return
        target = filedialog.asksaveasfilename(title='Save planet', defaultextension='.png',
                                              filetypes=[('PNG image', '*.png')],
                                              initialfile=f'planet-{self.current_seed}.png',
                                              parent=self.root)
        if target:
            try:
                shutil.copyfile(self.image_path, target)
                self.status.set(f'Saved {Path(target).name}')
            except OSError as exc:
                messagebox.showerror('Could not save image', str(exc), parent=self.root)

    def save_card(self):
        if self.image is None:
            return
        try:
            from world_card import export_card
        except ImportError:
            messagebox.showerror('Pillow required', 'Install Pillow to export world cards:\npython -m pip install Pillow', parent=self.root)
            return
        target = filedialog.asksaveasfilename(title='Export world card', defaultextension='.png',
                                              filetypes=[('PNG image', '*.png')],
                                              initialfile=f'world-card-{self.current_seed}.png',
                                              parent=self.root)
        if target:
            try:
                export_card(self.image_path, self.current_description, target)
                self.status.set(f'Saved {Path(target).name}')
            except (OSError, ValueError) as exc:
                messagebox.showerror('Could not export card', str(exc), parent=self.root)

    def close(self):
        self.root.destroy()
        self.temp.cleanup()


def main():
    root = tk.Tk()
    PlanetViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
