"""PixelPlanet desktop viewer. Requires Python with Tkinter."""
import random
import shutil
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from pixelplanet import PLANET_TYPES, generate
from gallery import save_world, load_world, list_worlds
from flags import flag_design, flag_shapes

BG = '#141415'
PANEL = '#1d1d1f'
FIELD = '#2b2b2d'
TEXT = '#f0eee9'
MUTED = '#b2b0aa'
ACCENT = '#b9d8bf'


class PlanetViewer:
    def __init__(self, root):
        self.root = root
        root.title('PixelPlanet')
        root.configure(bg=BG)
        root.resizable(True, True)
        root.minsize(850, 660)
        self.temp = tempfile.TemporaryDirectory(prefix='pixelplanet-')
        self.image_path = Path(self.temp.name) / 'preview.png'
        self.image = None
        self.current_seed = None
        self.current_type = None
        self.history = ''
        self.locations = []
        self.current_description = ''
        self.seed = tk.StringVar()
        self.planet_type = tk.StringVar(value='earthlike')
        self.status = tk.StringVar(value='Ready')
        self.export_markers = tk.BooleanVar(value=False)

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
        header.pack(fill='x', pady=(0, 16))
        tk.Label(header, text='PixelPlanet', bg=BG, fg=TEXT,
                 font=('Segoe UI', 20)).pack(side='left')
        tk.Label(header, text='A field guide to imagined worlds', bg=BG, fg=MUTED,
                 font=('Segoe UI', 10)).pack(side='left', padx=(16, 0), pady=(6, 0))

        content = tk.Frame(shell, bg=BG)
        content.pack(fill='both', expand=True)
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)
        map_panel = tk.Frame(content, bg=PANEL, padx=16, pady=16)
        map_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 16))
        self.record = tk.StringVar(value='World record')
        tk.Label(map_panel, textvariable=self.record, bg=PANEL, fg=MUTED,
                 font=('Consolas', 10), anchor='w').pack(fill='x', pady=(0, 12))
        self.preview = tk.Canvas(map_panel, bg=FIELD, width=512, height=512, highlightthickness=0)
        self.preview.pack(expand=True)
        self.preview.bind('<Button-1>', self.select_location)
        tk.Label(map_panel, text='Gold: city   /   Mint: landmark   -   select a marker', bg=PANEL, fg=MUTED, font=('Segoe UI', 9)).pack(pady=(8, 0))
        flag_row = tk.Frame(map_panel, bg=PANEL)
        flag_row.pack(fill='x', pady=(8, 0))
        tk.Label(flag_row, text='Civilization flag', bg=PANEL, fg=MUTED, font=('Segoe UI', 9)).pack(side='left', padx=(0, 8))
        self.flag_canvas = tk.Canvas(flag_row, width=72, height=48, bg=PANEL, highlightthickness=0)
        self.flag_canvas.pack(side='left')
        tk.Checkbutton(map_panel, text='Include city and landmark markers in exports', variable=self.export_markers,
                       bg=PANEL, fg=TEXT, selectcolor=FIELD, activebackground=PANEL, activeforeground=TEXT,
                       highlightthickness=0).pack(anchor='w', pady=(8, 0))
        map_actions = tk.Frame(map_panel, bg=PANEL)
        map_actions.pack(fill='x', pady=(12, 0))
        self.button(map_actions, 'Save map', self.save).pack(side='left', padx=(0, 8))
        self.button(map_actions, 'Export world card', self.save_card).pack(side='left', padx=(0, 8))
        self.button(map_actions, 'Save world', self.save_to_gallery).pack(side='left', padx=(0, 8))
        self.button(map_actions, 'Gallery', self.open_gallery).pack(side='left')

        side = tk.Frame(content, bg=PANEL, width=292, padx=20, pady=20)
        side.grid(row=0, column=1, sticky='ns')
        side.grid_propagate(False)
        side.columnconfigure(0, weight=1)
        tk.Label(side, text='Create a world', bg=PANEL, fg=TEXT,
                 font=('Segoe UI', 16)).grid(row=0, column=0, sticky='w')
        tk.Label(side, text='Planet type', bg=PANEL, fg=MUTED,
                 font=('Segoe UI', 10)).grid(row=1, column=0, sticky='w', pady=(16, 4))
        ttk.Combobox(side, textvariable=self.planet_type, values=list(PLANET_TYPES),
                     state='readonly', style='Planet.TCombobox').grid(row=2, column=0, sticky='ew')
        tk.Label(side, text='Seed', bg=PANEL, fg=MUTED,
                 font=('Segoe UI', 10)).grid(row=3, column=0, sticky='w', pady=(12, 4))
        entry = tk.Entry(side, textvariable=self.seed, bg=FIELD, fg=TEXT, insertbackground=TEXT,
                         relief='flat', font=('Consolas', 11), highlightthickness=1,
                         highlightbackground=FIELD, highlightcolor=ACCENT)
        entry.grid(row=4, column=0, sticky='ew', ipady=8)
        entry.bind('<Return>', lambda event: self.generate_seed())
        self.button(side, 'Generate planet', self.generate_seed, True).grid(row=5, column=0, sticky='ew', pady=(16, 8))
        self.button(side, 'Surprise me', self.generate_random).grid(row=6, column=0, sticky='ew')
        tk.Frame(side, bg='#3a3a3c', height=1).grid(row=7, column=0, sticky='ew', pady=16)
        tk.Label(side, text='World notes', bg=PANEL, fg=TEXT,
                 font=('Segoe UI', 14)).grid(row=8, column=0, sticky='w')
        details_frame = tk.Frame(side, bg=PANEL)
        details_frame.grid(row=9, column=0, sticky='nsew', pady=(8, 8))
        side.rowconfigure(9, weight=1)
        self.details = tk.Text(details_frame, bg=PANEL, fg=TEXT, relief='flat', borderwidth=0,
                               wrap='word', font=('Segoe UI', 10), height=6,
                               highlightthickness=0, cursor='arrow', state='disabled')
        scrollbar = ttk.Scrollbar(details_frame, command=self.details.yview)
        self.details.configure(yscrollcommand=scrollbar.set)
        self.details.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        actions = tk.Frame(side, bg=PANEL)
        actions.grid(row=10, column=0, sticky='ew')
        self.button(actions, 'World notes', self.show_world_notes).pack(side='left', fill='x', expand=True, padx=(0, 4))
        self.button(actions, 'History', self.show_history).pack(side='left', fill='x', expand=True)
        tk.Label(shell, textvariable=self.status, bg=BG, fg=MUTED,
                 font=('Segoe UI', 9)).pack(anchor='w', pady=(12, 0))
        root.protocol('WM_DELETE_WINDOW', self.close)
        self.generate_random()

    def button(self, parent, label, command, primary=False):
        return tk.Button(parent, text=label, command=command, relief='flat', cursor='hand2',
                         bg=ACCENT if primary else FIELD, fg=BG if primary else TEXT,
                         activebackground='#c0f5d5' if primary else '#39485c',
                         activeforeground=BG if primary else TEXT,
                         font=('Segoe UI', 10), padx=12, pady=8, highlightthickness=1,
                         highlightbackground=FIELD, highlightcolor=ACCENT)

    def generate_seed(self):
        try:
            seed = int(self.seed.get().strip())
        except ValueError:
            messagebox.showerror('Invalid seed', 'Enter a whole number for the seed.', parent=self.root)
            return
        try:
            locations = []
            description = generate(seed, 128, 4, self.image_path, self.planet_type.get(), locations)
            image = tk.PhotoImage(file=str(self.image_path))
        except (OSError, tk.TclError) as exc:
            messagebox.showerror('Could not generate planet', str(exc), parent=self.root)
            return
        self.display_world(seed, self.planet_type.get(), description, locations, image)

    def display_world(self, seed, planet_type, description, locations, image):
        self.image = image
        self.current_seed = seed
        self.current_type = planet_type
        self.flag_canvas.delete('all')
        for shape, coords, color in flag_shapes(flag_design(seed, planet_type), 72, 48):
            getattr(self.flag_canvas, 'create_' + shape)(*coords, fill=color, outline='')
        self.planet_type.set(planet_type)
        self.current_description = description
        self.seed.set(str(seed))
        self.locations = locations
        self.preview.delete('all')
        self.preview.create_image(0, 0, image=self.image, anchor='nw')
        for location in self.locations:
            x, y = location['x'] * 4 + 2, location['y'] * 4 + 2
            color = '#f9e3aa' if location['kind'] == 'City' else '#a8e6df'
            self.preview.create_oval(x-5, y-5, x+5, y+5, fill=color, outline='#181818', width=2)
        summary, _, self.history = description.partition('\nHistory:\n')
        lines = [line for line in summary.splitlines() if not line.startswith(('Map: ', 'Seed: '))]
        self.world_lines = lines
        self.show_world_notes()
        name = next((line.partition(': ')[2] for line in lines if line.startswith('Planet: ')), 'Unknown')
        self.record.set(f'{name}  /  {planet_type.capitalize()}  /  Seed {seed}')
        self.status.set(f'Generated seed {seed} - {planet_type.capitalize()}')

    def select_location(self, event):
        nearby = [item for item in self.locations
                  if (event.x - (item['x'] * 4 + 2)) ** 2 + (event.y - (item['y'] * 4 + 2)) ** 2 <= 100]
        if nearby:
            item = min(nearby, key=lambda place: (event.x - (place['x'] * 4 + 2)) ** 2 + (event.y - (place['y'] * 4 + 2)) ** 2)
            lines = [f"{item['kind']}  /  {item['name']}", item['description']]
            if item['kind'] == 'Landmark':
                lines.append(f"Discovery: {item['discovery']}")
            if item['kind'] == 'City':
                lines.extend([f"Population: {item['population']:,}",
                              f"Known for: {item['specialty'].capitalize()}",
                              f"Architecture: {item['architecture'].capitalize()}",
                              f"Local custom: Residents {item['local custom']}."])
            self.details.configure(state='normal')
            self.details.delete('1.0', 'end')
            self.details.insert('1.0', '\n\n'.join(lines))
            self.details.configure(state='disabled')
            self.details.yview_moveto(0)
            self.status.set(f"Selected {item['kind'].lower()}: {item['name']}")

    def show_world_notes(self):
        self.details.configure(state='normal')
        self.details.delete('1.0', 'end')
        self.details.insert('1.0', '\n\n'.join(self.world_lines))
        self.details.insert('end', '\n\nPlanet history\n\n')
        self.details.mark_set('history_start', 'end-1c linestart')
        self.details.insert('end', self.history.strip())
        self.details.configure(state='disabled')
        self.details.yview_moveto(0)

    def show_history(self):
        if self.history:
            self.show_world_notes()
            self.details.see('history_start')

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
                if self.export_markers.get():
                    try:
                        from marker_export import map_with_markers
                    except ImportError:
                        messagebox.showerror('Pillow required', 'Install Pillow to export markers:\npython -m pip install Pillow', parent=self.root)
                        return
                    map_with_markers(self.image_path, self.locations).save(target, format='PNG')
                else:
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
                export_card(self.image_path, self.current_description, target, self.current_seed, self.current_type,
                            self.locations if self.export_markers.get() else None)
                self.status.set(f'Saved {Path(target).name}')
            except (OSError, ValueError) as exc:
                messagebox.showerror('Could not export card', str(exc), parent=self.root)

    def save_to_gallery(self):
        if self.image is None:
            return
        try:
            save_world(self.current_seed, self.current_type, self.current_description,
                       self.locations, self.image_path.read_bytes())
            self.status.set('World saved to gallery')
        except (OSError, ValueError) as exc:
            messagebox.showerror('Could not save world', str(exc), parent=self.root)

    def open_gallery(self):
        window = tk.Toplevel(self.root)
        window.title('Planet gallery')
        window.configure(bg=BG)
        window.geometry('660x460')
        frame = tk.Frame(window, bg=BG, padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        tk.Label(frame, text='Planet gallery', bg=BG, fg=TEXT, font=('Segoe UI', 16)).pack(anchor='w')
        tk.Label(frame, text='Search by planet name or seed', bg=BG, fg=MUTED).pack(anchor='w', pady=(4, 4))
        query = tk.StringVar()
        tk.Entry(frame, textvariable=query, bg=FIELD, fg=TEXT, insertbackground=TEXT,
                 relief='flat', font=('Segoe UI', 11)).pack(fill='x', ipady=6, pady=(0, 12))
        body = tk.Frame(frame, bg=BG)
        body.pack(fill='both', expand=True)
        entries = tk.Listbox(body, bg=FIELD, fg=TEXT, selectbackground='#465a50',
                             selectforeground=TEXT, relief='flat', font=('Segoe UI', 10), exportselection=False)
        entries.pack(side='left', fill='both', expand=True)
        scroll = ttk.Scrollbar(body, command=entries.yview)
        entries.configure(yscrollcommand=scroll.set)
        scroll.pack(side='left', fill='y')
        preview = tk.Label(body, bg=BG, fg=MUTED, text='Select a world', width=23)
        preview.pack(side='right', padx=(16, 0))
        filtered = []

        def refresh(*args):
            nonlocal filtered
            try:
                worlds = list_worlds()
            except OSError as exc:
                messagebox.showerror('Could not open gallery', str(exc), parent=window)
                return
            needle = query.get().strip().casefold()
            filtered = [item for item in worlds if needle in item[1].casefold() or needle in str(item[3])]
            entries.delete(0, 'end')
            for _, name, planet_type, seed in filtered:
                entries.insert('end', f'{name}  /  {planet_type.capitalize()}  /  Seed {seed}')
            preview.configure(image='', text='Select a world' if filtered else 'No matching worlds')
            preview.image = None

        def selected_path():
            selected = entries.curselection()
            return filtered[selected[0]][0] if selected else None

        def show_preview(event=None):
            path = selected_path()
            if path is None:
                return
            try:
                import base64
                world = load_world(path)
                original = tk.PhotoImage(data=base64.b64encode(world['png']))
                preview.image = original.subsample(max(1, (original.width() + 127) // 128),
                                                   max(1, (original.height() + 127) // 128))
                preview.configure(image=preview.image, text='')
            except (OSError, ValueError, KeyError, tk.TclError) as exc:
                preview.configure(image='', text='Preview unavailable')
                preview.image = None

        def open_selected(event=None):
            path = selected_path()
            if path is None:
                return
            try:
                world = load_world(path)
                if world['type'] not in PLANET_TYPES:
                    raise ValueError('Unknown planet type')
                import base64
                image = tk.PhotoImage(data=base64.b64encode(world['png']))
                self.image_path.write_bytes(world['png'])
                self.display_world(world['seed'], world['type'], world['description'], world['locations'], image)
            except (OSError, ValueError, KeyError, tk.TclError) as exc:
                messagebox.showerror('Could not open world', str(exc), parent=window)
                return
            window.destroy()
            self.status.set('Saved world opened')

        def delete_selected():
            path = selected_path()
            if path is None:
                return
            index = entries.curselection()[0]
            name = filtered[index][1]
            if not messagebox.askyesno('Delete saved world', f'Delete {name} from your gallery? This cannot be undone.', parent=window):
                return
            try:
                path.unlink()
            except OSError as exc:
                messagebox.showerror('Could not delete world', str(exc), parent=window)
                return
            refresh()
            self.status.set('Saved world deleted')

        controls = tk.Frame(frame, bg=BG)
        controls.pack(fill='x', pady=(12, 0))
        self.button(controls, 'Delete world', delete_selected).pack(side='left')
        self.button(controls, 'Open world', open_selected, True).pack(side='right')
        query.trace_add('write', refresh)
        entries.bind('<<ListboxSelect>>', show_preview)
        entries.bind('<Double-Button-1>', open_selected)
        entries.bind('<Return>', open_selected)
        refresh()

    def close(self):
        self.root.destroy()
        self.temp.cleanup()


def main():
    root = tk.Tk()
    PlanetViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
