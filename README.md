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
