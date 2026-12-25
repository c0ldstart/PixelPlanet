"""Desktop viewer for PixelPlanet. Requires Python with Tkinter."""
import random
import shutil
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from pixelplanet import PLANET_TYPES, generate


class PlanetViewer:
    def __init__(self, root):
        self.root = root
        self.root.title('PixelPlanet')
        self.root.resizable(False, False)
        self.temp = tempfile.TemporaryDirectory(prefix='pixelplanet-')
        self.image_path = Path(self.temp.name) / 'preview.png'
        self.image = None
        self.seed = tk.StringVar()
        self.planet_type = tk.StringVar(value='earthlike')

        frame = ttk.Frame(root, padding=16)
        frame.grid(sticky='nsew')
        controls = ttk.Frame(frame)
        controls.grid(row=0, column=0, sticky='ew', pady=(0, 12))
        ttk.Label(controls, text='Seed:').pack(side='left')
        ttk.Entry(controls, textvariable=self.seed, width=16).pack(side='left', padx=8)
        ttk.Button(controls, text='Generate', command=self.generate_seed).pack(side='left', padx=(0, 6))
        ttk.Button(controls, text='Random planet', command=self.generate_random).pack(side='left', padx=(0, 6))
        ttk.Button(controls, text='Save PNG', command=self.save).pack(side='left')
        type_controls = ttk.Frame(frame)
        type_controls.grid(row=1, column=0, sticky='w', pady=(0, 10))
        ttk.Label(type_controls, text='Planet type:').pack(side='left')
        ttk.Combobox(type_controls, textvariable=self.planet_type, values=list(PLANET_TYPES), state='readonly', width=14).pack(side='left', padx=8)
        self.preview = ttk.Label(frame)
        self.preview.grid(row=2, column=0)
        self.details = ttk.Label(frame, justify='left', padding=(0, 12, 0, 0))
        self.details.grid(row=3, column=0, sticky='w')
        self.root.protocol('WM_DELETE_WINDOW', self.close)
        self.generate_random()

    def generate_seed(self):
        try:
            seed = int(self.seed.get().strip())
        except ValueError:
            messagebox.showerror('Invalid seed', 'Enter a whole number for the seed.')
            return
        try:
            description = generate(seed, 128, 4, self.image_path, self.planet_type.get())
            self.image = tk.PhotoImage(file=str(self.image_path))
        except (OSError, tk.TclError) as exc:
            messagebox.showerror('Could not generate planet', str(exc))
            return
        self.seed.set(str(seed))
        self.preview.configure(image=self.image)
        self.details.configure(text='\n'.join(line for line in description.splitlines() if not line.startswith('Map: ')))

    def generate_random(self):
        self.seed.set(str(random.SystemRandom().randrange(1_000_000_000)))
        self.generate_seed()

    def save(self):
        if self.image is None:
            return
        target = filedialog.asksaveasfilename(title='Save planet', defaultextension='.png',
                                              filetypes=[('PNG image', '*.png')],
                                              initialfile=f'planet-{self.seed.get()}.png')
        if target:
            try:
                shutil.copyfile(self.image_path, target)
            except OSError as exc:
                messagebox.showerror('Could not save image', str(exc))

    def close(self):
        self.root.destroy()
        self.temp.cleanup()


def main():
    root = tk.Tk()
    PlanetViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
