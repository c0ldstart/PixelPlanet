<p align="center">
  <img src="assets/pixelplanet-logo.svg" alt="PixelPlanet" width="600" />
</p>

# PixelPlanet

Generate a colorful pixel-art planet map and a fictional civilization using Python. No extra packages required.

## Requirements

Python 3.9 or newer.

## Run

Open PowerShell in this folder and run:

```powershell
python pixelplanet.py
```

The image is saved as `planet.png` in your current folder, and civilization details appear in the terminal. Use a seed to recreate the same planet:

```powershell
python pixelplanet.py --seed 4821
```

Customize the map:

```powershell
python pixelplanet.py --seed 4821 --size 128 --scale 4 --output myplanet.png
```

Run `python pixelplanet.py --help` to see all options. Existing output files are overwritten. Civilizations are generated descriptions; they are not simulations.

## Desktop viewer

For a visual preview, run:

```powershell
python viewer.py
```

Click **Random planet** for a new world, enter a whole-number seed and click **Generate** to revisit one, or click **Save PNG** to save the current map. The viewer requires Tkinter, included with many Python installations; on some systems it needs to be installed separately. The original command-line generator still works as described above.

## Planet types

Choose `earthlike`, `desert`, `frozen`, or `volcanic` in the viewer, then click **Generate**. Each type has its own colors, settlement settings, and traditions. Random planet changes the seed while keeping the selected type.

From the command line:

```powershell
python pixelplanet.py --seed 4821 --type volcanic --output volcanic.png
```

The same seed and type reproduce the same world. Without `--type`, the CLI uses the original generator (`legacy`) so existing seeds still work. The viewer starts with earthlike selected.

## Planet history

Each planet has a short fictional timeline generated from its seed and type. The CLI prints it after the planet details; in the viewer, scroll through **World notes** or select **History**. Use the same seed and type to reproduce it. Events are generated stories, not a simulation.

## Export a world card

Install the optional Pillow package with `python -m pip install Pillow`, then start the viewer. Generate a planet and click **Export world card** to save a PNG combining its map and details. The history is not included on the card. **Save PNG** still saves only the map, and the rest of the app works without Pillow.

Civilizations on each planet type now draw from distinct settlement, livelihood, and tradition profiles. The same seed and planet type reproduce the same civilization, independently of map size. Existing map images remain unchanged, but civilization names, details, and the names appearing in history may differ from earlier versions. The CLI legacy type keeps its original civilization generation.

## Cities and landmarks

The viewer places up to three cities and two landmarks on suitable land. Select a gold city or mint landmark marker to read about it. Their positions are reproducible for the same seed, planet type, and map size; worlds with little suitable land may have fewer locations. Use the **Include city and landmark markers in exports** checkbox to add markers to saved maps and world cards (requires Pillow).

Select a city to explore its population, specialty, architecture, and local custom in the World notes panel. Select **World notes** to return to the planet, or **History** to jump to its timeline. City details are fictional and reproducible for the same seed, type, and map size.

## World discoveries

Select a landmark on the map to reveal a short fictional discovery in World notes. The story is reproducible for the same seed, planet type, and map size.

## Planet gallery

In the desktop viewer, select **Save world** to keep the currently displayed planet, then select **Gallery** to reopen it. The snapshot includes the map, world notes, history, city details, and discoveries. Saved worlds are stored locally in `~/.pixelplanet/gallery`; saving the same world twice creates two entries. The gallery is local to your computer.

## More worlds and civilization flags

Choose ocean, forest, toxic, alien, or crystal in the desktop viewer or with `--type`. Each type has its own colors, civilizations, city specialties, and landmarks. Ocean worlds use a lower land threshold. The other types currently change the palette and world flavor, not terrain physics.

Every world gets a simple seeded geometric civilization flag in the viewer and on newly exported world cards. Flags are generated from the seed and planet type; older gallery snapshots receive a flag when reopened. World-card export still requires the optional Pillow package.

The gallery supports searching by name or seed, a preview of the selected map, and deleting saved worlds after confirmation. Marker export uses Pillow (`python -m pip install Pillow`); unmarked map export works without it.
