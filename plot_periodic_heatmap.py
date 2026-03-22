"""plot_periodic_heatmap.py

Usage:
  python plot_periodic_heatmap.py data.csv --out-dir out [--animate] [--log] [--cmap viridis]

Reads CSV with columns: Element, step_0, step_1, ...
Produces PNGs (one per step) and optionally an animated GIF mp4.

"""
import os
import sys
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as colors
from periodic_table_layout import positions, atomic_number
import imageio

CELL_WIDTH = 1
CELL_HEIGHT = 1
NROWS = 9  # 0..8
NCOLS = 18

def build_grid_for_step(df, step_col):
    # Initialize grid with NaNs
    grid = np.full((NROWS, NCOLS), np.nan)
    labels = np.full((NROWS, NCOLS), '', dtype=object)
    for _, row in df.iterrows():
        sym = row['Element']
        if sym not in positions:
            continue
        r, c = positions[sym]
        grid[r, c] = row[step_col]
        labels[r, c] = sym
    return grid, labels


def plot_grid(grid, labels, title, out_path, cmap='viridis', log_scale=True, vmin=None, vmax=None):
    fig, ax = plt.subplots(figsize=(12, 6))
    # Display blank cells as white
    cmap_obj = plt.get_cmap(cmap).copy()
    cmap_obj.set_bad(color='white')

    if log_scale:
        norm = colors.LogNorm(vmin=max(vmin, 1e-20) if vmin is not None else None, vmax=vmax)
    else:
        norm = None

    im = ax.imshow(grid, cmap=cmap_obj, norm=norm, interpolation='none')
    ax.set_xticks(np.arange(NCOLS))
    ax.set_yticks(np.arange(NROWS))
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    ax.set_xlim(-0.5, NCOLS-0.5)
    ax.set_ylim(NROWS-0.5, -0.5)
    ax.set_title(title)

    # Draw grid lines
    for x in range(NCOLS+1):
        ax.axvline(x-0.5, color='grey', linewidth=0.5)
    for y in range(NROWS+1):
        ax.axhline(y-0.5, color='grey', linewidth=0.5)

    # Annotate each cell with symbol and atomic number
    for r in range(NROWS):
        for c in range(NCOLS):
            sym = labels[r, c]
            if sym:
                z = atomic_number.get(sym, '')
                val = grid[r, c]
                ax.text(c, r-0.15, f"{sym}", ha='center', va='center', fontsize=8, weight='bold')
                ax.text(c, r+0.22, f"{z}", ha='center', va='center', fontsize=6, color='black')
                # optionally, show numeric value
                if not np.isnan(val):
                    ax.text(c, r+0.5, f"{val:.2g}", ha='center', va='center', fontsize=6, color='black')

    cbar = fig.colorbar(im, ax=ax, orientation='vertical', fraction=0.03)
    cbar.ax.set_ylabel('Concentration')
    plt.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('csv', help='input CSV file')
    parser.add_argument('--out-dir', default='out')
    parser.add_argument('--animate', action='store_true')
    parser.add_argument('--log', dest='log', action='store_true')
    parser.add_argument('--cmap', default='viridis')
    args = parser.parse_args()

    df = pd.read_csv(args.csv)
    # Validate
    if 'Element' not in df.columns:
        print('CSV must contain Element column')
        sys.exit(1)

    step_cols = [c for c in df.columns if c != 'Element']
    os.makedirs(args.out_dir, exist_ok=True)

    # Determine global vmin/vmax for consistent color scaling
    all_values = df[step_cols].values.flatten()
    all_values = all_values[~np.isnan(all_values)]
    vmin = float(np.nanmin(all_values)) if all_values.size else None
    vmax = float(np.nanmax(all_values)) if all_values.size else None

    images = []
    for i, step in enumerate(step_cols):
        grid, labels = build_grid_for_step(df, step)
        out_path = os.path.join(args.out_dir, f"step_{i:03d}.png")
        plot_grid(grid, labels, title=step, out_path=out_path, cmap=args.cmap, log_scale=args.log, vmin=vmin, vmax=vmax)
        images.append(out_path)

    if args.animate and images:
        frames = [imageio.imread(p) for p in images]
        gif_path = os.path.join(args.out_dir, 'animation.gif')
        imageio.mimsave(gif_path, frames, duration=1.0)
        print('Saved animation to', gif_path)
    else:
        print('Saved images to', args.out_dir)

if __name__ == '__main__':
    main()
