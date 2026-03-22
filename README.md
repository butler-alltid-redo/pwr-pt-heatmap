PWR fuel assembly element concentration visualizer

Goal
----
Plot concentrations for all chemical elements arranged as the periodic table, producing a color map per burnup step (and optionally an animation / small multiples) so you can see buildup/decay across the fuel life.

Structure
---------
- plot_periodic_heatmap.py - main plotting script. Reads CSV input (sample provided) and produces static PNGs or an MP4/GIF.
- periodic_table_layout.py - mapping of element atomic numbers/symbols to (row,col) positions used for plotting.
- sample_data.csv - example input with element symbols as first column and burnup steps as additional columns.
- requirements.txt - python dependencies

Usage
-----
1. Create a Python virtualenv and install requirements:

   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

2. Prepare your data CSV. The sample included has this format:

   Element,step_0,step_1,step_2,...
   H,1e-6,1e-6,1e-6,...
   He,2e-7,2.1e-7,2.2e-7,...
   ...

   - Element column: element symbol (H, He, Li, ...)
   - Steps: numeric concentrations (float)

3. Run the script to generate images or an animation:

   python plot_periodic_heatmap.py sample_data.csv --out-dir out --animate

What the script does
--------------------
- Loads the periodic table layout (positions for each element) and builds a 2D grid
- For each burnup step column in the CSV, maps concentrations to their periodic positions
- Plots a heatmap using matplotlib, draws element symbols and atomic numbers in each cell
- Optionally creates an animation (MP4 or GIF)

Notes
-----
- The script tolerates missing elements (cells appear blank/white)
- Colors are on a log scale by default (configurable)
- If your data uses atomic numbers instead of symbols, you can convert using periodic_table_layout.py

License
-------
MIT
