# SECRET SPOT - Implementation Progress Report

## 1. Project Snapshot

**Research question:** Can seafloor shape (bathymetry), combined with buoy wave energy and wind, predict which swells will produce surf at a beach that has no existing forecast?

**Algorithm:** Multi-source Dijkstra's shortest path (graph algorithms). The seafloor is a grid of cells (nodes), each connected to its neighbors (edges), with each edge weighted by how long a wave takes to cross it. Waves slow down in shallow water, so the fastest paths trace how swell bends (refracts) on its way to shore. Running Dijkstra from the incoming wave front for 36 swell directions gives a swell window of how exposed a chosen spot is to swell from each direction. A scoring step then combines the swell window with buoy and wind readings into a verdict if it is "worth checking" or "not worth it."

**Current status:**
- The full pipeline runs end to end. bathymetry → graph → Dijkstra → swell window → verdict → readable surf report
- It is tested on synthetic seafloors, and its Dijkstra matches NetworkX.
- It runs on real GEBCO bathymetry for Pine Point, Maine, which comes out open to swell from east to southeast (peak at 110°, ESE).
- Not yet done: the East End Beach negative control, The Boom (Nicaragua), and automatic buoy and wind data (readings are currently entered by hand).

## 2. What Is Implemented

All code is in `src/secret_spot.ipynb`. Each function has its own cell, followed by a test cell.

| Function | Purpose | Status |
|---|---|---|
| `make_synthetic_grid` | Flat, mound, and slope test seafloors | Implemented, tested |
| `load_bathymetry` | Read a GEBCO Esri ASCII file into a depth grid | Implemented, tested |
| `latlon_to_cell` | Latitude/longitude - grid cell | Implemented, tested (new) |
| `wave_speed` | Wave speed at a depth and period | Implemented, tested (method changed) |
| `passes_land` | Block moves that cut through or past land | Implemented, tested (new) |
| `build_graph` | Depth grid - weighted graph | Implemented, tested |
| `get_source_cells` | Entry cells and start times for the incoming swell | Implemented, tested |
| `dijkstra` | Multi-source shortest paths | Implemented, tested |
| `reconstruct_path` | Trace a path back to its starting cell | Implemented, tested |
| `count_converging_paths` | Distinct starting cells feeding the area around a pin | Implemented, tested |
| `exposure_ratio` | Count - exposure score from 0 to 1 | Implemented, tested (new) |
| `swell_window_profile` | Exposure for every swell direction | Implemented, tested |
| `smooth_profile` | Remove noisy dips between neighboring directions | Implemented, tested (new) |
| `plot_paths` | Draw the seafloor, wave fronts, and paths | Implemented, tested (new) |
| `angle_difference` | Smallest angle between two compass directions | Implemented, tested |
| `score_conditions` | "There's something and it's clean" verdict | Implemented, tested |
| `run_forecast` | Full pipeline from a location and conditions to a verdict | Implemented, tested |
| `compass_label` | Degrees - compass name | Implemented, tested (new) |
| `format_report` | Readable surf report | Implemented, tested (new) |

**Partial or missing:**
- Buoy and wind readings are entered by hand; there is no automatic download yet.
- Only Pine Point has been run on real data. East End Beach and The Boom are not done yet.

### Deviations from the Part 2 pseudocode

- **One notebook instead of several.** Notebooks can't easily import functions from each other, so all code is in a single notebook.
- **`wave_speed` uses Newton's method** instead of the pseudocode's fixed-point iteration, which did not converge in shallow water, at 0.5 m depth it returned 2.85 m/s instead of 2.21 m/s. The shallow-water limit test caught this.
- **New helper functions**, each solving one problem: `passes_land`, `latlon_to_cell`, `exposure_ratio`, `smooth_profile`, `plot_paths`, `compass_label`, `format_report`.
- **New constant `DIRECTION_TOLERANCE`**: in Python, `cos(90°)` is not exactly zero, which would have added a wrong entry edge for swell arriving straight on.
- **`load_bathymetry` takes no `bounds`** (the GEBCO download is already cut to the area) and returns the grid's edges, which `latlon_to_cell` needs.
- **`swell_window_profile` returns exposure scores (0 to 1)** instead of raw counts.
- **`score_conditions`** takes dictionaries as inputs, finds the nearest profile direction with `angle_difference`, and includes real values in its reasons. New cutoffs: `exposure_min` = 0.3 and `light_wind_max` = 5 knots.
- **`run_forecast`** takes a latitude/longitude instead of a grid cell, smooths the profile, returns a dictionary, and returns "not enough data" when the swell period is missing.
- **Output reframed from focusing to exposure** (see Section 5).
- **Code style:** descriptive variable names (single letters only for loop indices), all constants in one cell, and a Physics Reference cell showing each equation next to its code.

## 3. Prototype Demo Description

**Setup:**
```
pip install -r requirements.txt
```

**Run:** open `src/secret_spot.ipynb` and use Restart then Run All.

**Input:** `data/bathymetry/gebco_2026_n43.6_s43.4_w-70.42_e-70.15_ascii.asc`. Synthetic test grids are generated in code. Buoy and wind readings are entered in the notebook.

**Output:**
- Every test cell prints  "all tests passed".
- Figures are saved to `results/figures/`.
- The Pine Point section prints the swell window as a text bar chart.
- The final cell prints surf reports for four test days at Pine Point.

**Example output** (the real buoy 44007 reading from Oct 3, a day Surfline rated Pine Point POOR, 0–1 ft):
```
=== Test day 2: real buoy 44007 reading, Oct 3 ===
Location: Pine Point, ME (43.51875° N, 70.33542° W)
Swell:    1.6 ft at 11 s from 100° (E), peak energy 0.19 m²/Hz
Wind:     6 kts from 0° (N), offshore
Exposure: 0.43 (this spot is open to E swell; 0 = blocked, 1 = open ocean)
Verdict:  NOT WORTH IT
Why:      low wave energy (0.19 m²/Hz)
```

The other test days show a strong ESE swell with an offshore breeze (WORTH CHECKING), a strong swell from the west over land (NOT WORTH IT, sheltered), and a reading with no period (NOT ENOUGH DATA).

## 4. Data Documentation

**Synthetic grids:** generated by `make_synthetic_grid` is a flat seafloor, a single shallow mound, and a slope toward an east-facing beach, plus an island grid built in the validation cells. Each has a known expected behavior. They need no files and regenerate exactly on every run.

**Real bathymetry:** GEBCO 2026 Global grid, downloaded with the GEBCO Grid Subsetting App.
- Area: 43.40–43.60° N, 70.42–70.15° W (Saco Bay, Maine)
- Format: Esri ASCII raster (plain text, readable with NumPy alone)
- Grid: 48 rows × 65 columns; cells of 1/240° (15 arc-seconds), about 463 m north-south × 335 m east-west at this latitude
- 2,063 water cells and 1,057 land cells; deepest point 105 m
- To regenerate: in the GEBCO Grid Subsetting App, choose GEBCO 2026 Global, enter the box above, and select the Bathymetry layer in ASCII format.

**Preprocessing (in `load_bathymetry`):**
- GEBCO stores elevation, which is negative below sea level, so the sign is flipped to get depth.
- Missing values (NODATA) are treated as land, with a warning; this file has none.
- Cell size is converted from degrees to meters, with the east-west size scaled by the cosine of the latitude.

**Box choice:** the code treats water on the grid's edges as open ocean, so the box was chosen.

**Forecast point:** 43.51875° N, 70.33542° W (cell 19, 20), about 2.5 km offshore of Pine Point Beach in 12 m of water. See Section 5 for why it isn't on the beach itself.

**Buoy data:** readings from NOAA NDBC buoy 44007 (12 nautical miles southeast of Portland, Maine), the peak spectral energy, peak period, direction, and height are entered by hand.

**Ground truth / interpretation:** there is no measured "true" swell window. Results are interpreted as relative exposure by direction and compared with Surfline observations. Surfline shows no spot guide for Pine Point, so two snapshots were used:

| Date | Surfline swell at Pine Point | Model exposure | Consistent? |
|---|---|---|---|
| Oct 3 | ESE 108°, 10 s | ~0.52 (open) | Yes |
| Nov 28 | ESE 119°, 9 s | ~0.43–0.57 (open) | Yes |
| Nov 28 | SSE 163°, 12 s | ~0.19–0.24 (edge of window) | Partly |
| Nov 28 | WSW 248°, 4 s | 0.14 (sheltered) | Yes: local wind chop, which the model doesn't include |

These are two snapshots consistent with the predicted window, not yet a systematic validation.

## 5. Initial Observations

**Behavior on simple examples:**
- `dijkstra` reproduces the 6-node worked example from Javaid's Understanding Dijkstra's Algorithm and matches NetworkX.
- On a 1,681-cell mound grid with angled swell, travel times match NetworkX (largest difference 0.0 s), using an extra super source node to handle staggered start times. Every property check passes when no edge offers a shortcut, and every path starts at a source and stays in water.
- On a flat seafloor, paths stay straight at any angle.
- On a slope, wave fronts curve to line up with the beach, and paths turn to meet the shore nearly head-on: the refraction the project set out to model.
![Slope demo](results/figures/demo_slope.png)

**Surprising behavior:**
- Dijkstra misses focusing behind shoals. Real waves passing over a shoal bend and focus behind it, but those focused waves arrive later than waves going around. Dijkstra keeps only the fastest arrival, so its paths go around the mound; the path behind it never crosses water shallower than 13.1 m, though the mound rises to 5 m. The wave fronts still show the shoal slowing the swell. The output was reframed as exposure (which directions reach a spot) rather than focusing.
![Mound demo](results/figures/demo_mound.png)

- Paths wrap around islands. Behind an island, paths hug its corners and fill in the shadow, so a sheltered pin was fed by 2 starting cells instead of 0 (open water: 5). Real waves do bend into an island's shadow, but with much less energy. `exposure_ratio` turns this into a score of 0.40, "mostly sheltered."
- Paths bend in sharp kinks rather than smooth curves, because even 16 neighbors allow only certain angles.
- A flat swell window at the beach. With the pin on Pine Point Beach itself, nearly every direction scored 0.20. GEBCO has 117 water cells exactly 1 m deep, a flat apron where the coarse grid meets the coast. Paths funnel together through this shallow water, so nearby cells trace back to the same starting cell in every direction. Moving the forecast point 2.5 km offshore (12 m deep) and widening the search radius from 2 to 3 cells produced a clear window.
- Noisy dips between directions. 130° scored 0.14 between two 0.57s, because small differences in how paths branch can flip a count. `smooth_profile` fixed this (130° became 0.38).
- A background floor of about 0.14. Even sheltered directions score about 1 in 7, from paths wrapping around land and entering along the box edges. The window is the range clearly above this floor, which is why `exposure_min` is 0.3.
- The window depends on the swell period. The Oct 3 reading (11 s) gives an exposure of 0.43 at 100°, versus 0.52 for a 10-second swell.

**Real-data result:** Pine Point is open to swell from east to southeast (70°–160°), peaking at 110° (ESE), and sheltered from all other directions, matching the way Saco Bay opens to the southeast. On the real Oct 3 buoy reading, the tool's verdict (not worth it, low wave energy) agrees with Surfline's rating that day (POOR, 0–1 ft).

**Performance (pure Python, 16 neighbors):**

| Grid | Cells | `build_graph` | `dijkstra` | Full profile (36 directions, estimated) |
|---|---|---|---|---|
| 50 × 50 | 2,500 | 0.08 s | 0.01 s | 0.4 s |
| 100 × 100 | 10,000 | 0.16 s | 0.02 s | 1.1 s |
| 200 × 200 | 40,000 | 0.83 s | 0.14 s | 5.8 s |

Dijkstra's time grows roughly in proportion to grid size, consistent with the O(N log N) estimate from Part 2. A full Pine Point forecast (3,120 cells) takes under a second.

## 6. Reflection on Changes and Challenges

The biggest lesson was that passing every synthetic test did not mean the design was ready for real data. On real bathymetry, the forecast point at the beach produced a flat swell window, because GEBCO's coarse grid blends the coastline into a 1 m deep apron. Fixing that meant moving the forecast point offshore, widening the search radius, and adding smoothing, decisions I could only make after looking at the real data.

The most important conceptual change was understanding what Dijkstra can and can't represent. I originally expected the paths to show waves focusing behind a shoal. The mound test showed that shortest paths capture only the fastest arrival, and focused waves arrive later. Rather than force the algorithm to do something it can't, I reframed the output as exposure, which swell directions reach a spot and which are blocked. That is still the question a surfer cares about, and it is what the algorithm does well.

Several decisions kept the project somewhat manageable, an exposure ratio instead of a turning-angle filter (which would also have removed real refraction paths), GEBCO's global grid instead of a higher-resolution beta product, and one real spot (Pine Point) before expanding to East End Beach and Nicaragua.

I will be very honest, I bit off more than I could chew with this project idea. Algorithm-based programs are new to me, and I conceptually didn't realize at the start what this project would take to build alone. I researched and understood the algorithm I chose, worked with an oceanographic engineer to understand the physics behind the calculations, and drafted a reasonable outline and pseudocode. Then it fell apart when I tried to implement it. At first Claude was helping write just the test cases for my functions, and when things didn't work, I used it to understand where the problems were and how to fix them. At that point, I could have stopped and limited the project, but I was getting really excited about how it was coming together and how much I was learning along the way. Also, this project is really cool to me and I was getting excited about its creation.  Even though AI helped pull a lot of this working program together, I genuinely learned a lot about troubleshooting implementations that don't work and about the process of building a program that does. I learned that working programs are built by failing along the way and learning how to fix what breaks.

## 7. Next Steps

- East End Beach negative control: with its own bounding box whose open edges face the ocean, testing whether it scores much lower than Pine Point for the same swell.
- The Boom (Nicaragua): using NOAA WaveWatch III swell data in place of a buoy (an NDBC search found no wave buoys on the Pacific side within about 500 nautical miles).
- Automatic data: download buoy and wind readings instead of entering them by hand.
- Systematic validation: compare verdicts with Surfline over many days, and tune the cutoffs (especially `light_wind_max`).
- Possible improvements: early stopping in Dijkstra once the cells near the pin are finalized; a higher-resolution bathymetry comparison (NOAA Coastal Relief Model or GEBCO's multi-resolution grid) to test the coarse-bathymetry pitfall directly.
- Part 4: README with a Quick Start.

## Appendix: Generative AI Usage and Reflection

Claude (Anthropic), Claude Opus 5.5 helped write the tests for each function from my Part 2 pseudocode, explained each change, diagnosed errors, and advised on how to correct implementations that didn't work.
