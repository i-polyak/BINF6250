# Secret Spot: Surf Forecasting for Uncharted Breaks via Graph-Based Wave Refraction

## Project Overview

Research question: Can seafloor shape (bathymetry), combined with buoy wave energy and wind, predict which swells will produce surf at a beach that has no existing forecast?

Algorithm: Multi-source Dijkstra's shortest path (graph algorithms). The seafloor is a grid of cells (nodes), each connected to its neighbors (edges), and each edge is weighted by how long a wave takes to cross it. Waves slow down in shallow water, so the fastest paths trace how swell bends (refracts) on its way to shore. Running Dijkstra from the incoming wave front for 36 swell directions gives a swell window of how exposed a spot is to swell from each direction.

Data: gridded bathymetry (GEBCO 2026), plus buoy and wind readings (NOAA NDBC buoy 44007 and Surfline), entered by hand.

Main outputs:
- A swell window for a spot: exposure from 0 (blocked) to 1 (open ocean) for each direction
- A readable surf report with a verdict ("worth checking" / "not worth it") and the reasons
- Figures of swell paths over the seafloor (`results/figures/`)

The tool is demonstrated on Pine Point, Maine (main test spot) and East End Beach, Portland (negative control: a sheltered beach that should score low).

## Repository Structure

```
Project_Lab/
├── README.md              # this file
├── PROPOSAL.md            # Part 1
├── CONCEPT.md             # Part 2: pseudocode and design
├── IMPLEMENTATION.md      # Part 3: progress report
├── FINAL_REFLECTION.md    # Part 4: reflection and AI disclosure
├── requirements.txt
├── src/
│   └── secret_spot.ipynb  # all code: each function followed by its test cell
├── data/
│   ├── README.md          # data sources and how to regenerate them
│   └── bathymetry/        # GEBCO files for Pine Point and East End
├── results/figures/       # saved figures
└── logs/                  # development log for each phase
```

## Installation & Setup

Requirements: Python 3.13 and Git. No system-level installs are needed.

1. Clone the repository and switch to the project branch:
   ```
   git clone https://github.com/i-polyak/BINF6250.git
   cd BINF6250
   git checkout Lab_PR
   cd Project_Lab
   ```
2. (Optional) Create a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # Mac/Linux
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
   This installs numpy, matplotlib, networkx (used only to check results), and jupyter.

## Quick Start

1. Open `src/secret_spot.ipynb` in VS Code or with:
   ```
   jupyter notebook src/secret_spot.ipynb
   ```
   Keep the notebook in `src/`: data paths are relative to it (`../data/bathymetry/...`).
2. Run everything with Restart and then Run All. The whole notebook takes about a minute.

Inputs:
- `data/bathymetry/gebco_2026_n43.6_s43.4_w-70.42_e-70.15_ascii.asc` (Pine Point)
- `data/bathymetry/gebco_2026_n43.7_s43.59_w-70.27_e-70.14_ascii.asc` (East End)
- Synthetic test grids, generated in code
- Buoy and wind readings, entered in the notebook cells

Expected output:
- Every test cell prints `<function>: all tests passed`
- `Grid validation passed: 1681 cells, largest difference from NetworkX = 0.0e+00 s`
- Pine Point's swell window as a text bar chart, ending with `Most exposed to swell from: [110]° (smoothed exposure 0.57)`
- Surf reports, for example the real buoy 44007 reading from Oct 3 (Surfline that day: POOR, 0–1 ft):
  ```
  Location: Pine Point, ME (43.51875° N, 70.33542° W)
  Swell:    1.6 ft at 11 s from 100° (E), peak energy 0.19 m²/Hz
  Wind:     6 kts from 0° (N), offshore
  Exposure: 0.43 (this spot is open to E swell; 0 = blocked, 1 = open ocean)
  Verdict:  NOT WORTH IT
  Why:      low wave energy (0.19 m²/Hz)
  ```
- The negative control: the same strong ESE swell gives WORTH CHECKING at Pine Point (exposure 0.57) and NOT WORTH IT at East End (0.24), ending with `Negative control passed: same swell, different verdicts`
- Figures saved to `results/figures/` (`demo_flat.png`, `demo_slope.png`, `demo_mound.png`, `demo_island.png`, `pine_point_depth_map.png`, `east_end_depth_map.png`)

## Usage and Options

Main function: `run_forecast(forecast_point, bathymetry_file, buoy_reading, wind, offshore_direction, cutoffs, radius, neighbors)` runs the whole pipeline and returns a dictionary with the verdict, reasons, exposure, and swell window. `format_report(...)` turns it into readable text.

| Input | Meaning |
|---|---|
| `forecast_point` | (latitude, longitude) of the spot; west longitudes are negative |
| `bathymetry_file` | Esri ASCII file covering the spot |
| `buoy_reading` | `peak_energy` (m²/Hz), `peak_period` (s), `peak_direction` (degrees the swell comes FROM), `height` (ft) |
| `wind` | `speed` (knots), `direction` (degrees the wind comes FROM) |
| `offshore_direction` | wind direction that blows offshore at the spot (315° for both spots) |
| `cutoffs` | scoring thresholds (below) |
| `radius` | cells around the forecast point to examine (3 used here) |
| `neighbors` | 8 or 16 connections per cell (16 used here: more possible path angles) |

Scoring cutoffs (`DEFAULT_CUTOFFS` in the constants cell). A spot is "worth checking" when there's something and it's clean:
| Cutoff | Default | Check |
|---|---|---|
| `exposure_min` | 0.3 | spot is open to the swell's direction |
| `energy_min` | 2.0 m²/Hz | swell is strong enough |
| `period_min` | 6 s | swell, not wind chop |
| `light_wind_max` | 5 knots | light wind is fine from any direction |
| `offshore_tolerance` | 45° | otherwise, wind must be within this of offshore |

Example: forecast with today's conditions. Read the tallest peak (height and frequency; period = 1 ÷ frequency) from buoy 44007's spectral density plot, and the swell direction and wind from Surfline, then:
```python
today_buoy = {"peak_energy": 0.46, "peak_period": 10.0, "peak_direction": 141, "height": 0.8}
today_wind = {"speed": 2.0, "direction": 292}
report = run_forecast(PINE_POINT_FORECAST_POINT, PINE_POINT_FILE, today_buoy, today_wind,
                      PINE_POINT_OFFSHORE_DIRECTION, DEFAULT_CUTOFFS, radius=3, neighbors=16)
print(format_report("Pine Point, ME", PINE_POINT_FORECAST_POINT, today_buoy, today_wind, report,
                    PINE_POINT_OFFSHORE_DIRECTION, DEFAULT_CUTOFFS))
```

Example: a new spot. Download a GEBCO box around it (see `data/README.md`) with its ocean-facing edges in open water, choose a forecast point a short way offshore in a few meters of water, and pass both to `run_forecast`.

## Assumptions and Limitations

Assumptions:
- Swell arrives as one straight wave front from a single direction with a single period (the buoy's peak), and the buoy reading represents the swell at the grid's offshore edge.
- Water on a grid's edges is open ocean.
- Depth is fixed (no tides), and only refraction is modeled, so no diffraction, wave breaking, currents, or wind waves built near shore.

Limitations:
- Underrates southeast swell at Pine Point: For Surfline's forecast for Dec 16 (FAIR, 4–5 ft, 7 ft at 11 s from SE 145°, offshore wind), the tool says NOT WORTH IT, because exposure is only 0.24. Lowering the cutoff can't fix this because East End scores the same 0.24 for ESE swell, so any cutoff passing Pine Point would also pass East End.
- Exposure, not wave height: Dijkstra keeps only the fastest arrival at each cell, so it misses waves focusing behind shoals (they arrive later), and paths wrap around islands, so sheltered spots score low rather than zero.
- Background floor: Even blocked directions score about 0.14–0.19, from wrapping paths and box edges.
- Coarse bathymetry: At about 460 m per cell, GEBCO blends the coastline into a shallow apron, which is why forecast points are placed a short way offshore.
- Sensitive to settings: Results depend on the cutoffs, the radius, the forecast point's position, and the swell period; several cutoffs and Pine Point's offshore direction were set by judgment, not calibrated.
- Limited validation: Two real "no" days (Oct 3, Dec 13) match Surfline; no observed good day has been tested yet.
- Manual input: Buoy and wind readings are typed in; invalid values (i.e. a period of 0) raise an error.
- Runtime: pure Python; a full 36-direction profile takes under a second for these grids and about 6 seconds for a 200 x 200 grid.

## Evidence of Correctness

All checks run automatically with Restart then Run All:
- Unit tests: every function has a test cell with known answers and edge cases (land cells, missing data, wrap-around at north, invalid inputs).
- Known result: `dijkstra` reproduces the 6-node worked example in Javaid, Understanding Dijkstra's Algorithm.
- Comparison to a standard tool: on a 1,681-cell grid with angled swell, travel times match NetworkX exactly.
- Invariants: no edge offers a shortcut after Dijkstra finishes; every path starts at a source cell and stays in water; `wave_speed` matches the deep- and shallow-water limits and satisfies the wave equation at 40 depth/period combinations.
- Sanity checks on synthetic seafloors: straight paths over a flat bottom, paths turning toward the beach on a slope, a pin behind an island scoring well below open water.
- Negative control: for the same swell, Pine Point is WORTH CHECKING and East End is NOT WORTH IT (asserted in the notebook).
- Real-day comparisons with Surfline: see Limitations.

## Further Documentation

`PROPOSAL.md`, `CONCEPT.md`, and `IMPLEMENTATION.md` describe the design and development; `logs/` records each phase; `FINAL_REFLECTION.md` covers lessons learned and the generative AI disclosure.