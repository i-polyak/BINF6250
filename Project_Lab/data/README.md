# Data

## Synthetic grids (no files needed)

Flat, mound, and slope test seafloors are generated in code by `make_synthetic_grid`in `src/secret_spot.ipynb`. An island grid is built in the validation cells. They
regenerate exactly on every run.

## Bathymetry (`data/bathymetry/`)

Both files are from the GEBCO 2026 Global grid (15 arc-second cells, about 463 m north-south by 335 m east-west at this latitude), in Esri ASCII format.

| File | Spot | Area | Grid |
|---|---|---|---|
| `gebco_2026_n43.6_s43.4_w-70.42_e-70.15_ascii.asc` | Pine Point, ME (main test spot) | 43.40-43.60° N, 70.42-70.15° W | 48 x 65 cells |
| `gebco_2026_n43.7_s43.59_w-70.27_e-70.14_ascii.asc` | East End Beach, Portland, ME (negative control) | 43.59-43.70° N, 70.27-70.14° W | 26 x 31 cells |

Each `.asc` file has a matching `.png` color map from the same download.

How to regenerate:
1. Open the GEBCO Grid Subsetting App at download.gebco.net.
2. Click Select and choose GEBCO 2026 - Global.
3. Click Select subset options and enter the area from the table above
   (west longitudes are negative).
4. Click Layers and formats, check Bathymetry and ASCII (Data), then
   Add to basket.
5. Open the basket, click Submit, then download the zip from the download icon.
6. Extract the `.asc` file into `data/bathymetry/`.

Notes:
- GEBCO stores elevation (negative below sea level); `load_bathymetry` flips the
  sign to get depth.
- The code treats water on a grid's edges as open ocean, so each box was chosen with
  its ocean-facing edges in open water (checked with a depth map).

Citation: GEBCO Compilation Group (2026). GEBCO 2026 Grid.

## Buoy and wind readings

Readings are entered by hand in the notebook, not stored as files:
- Swell: NOAA NDBC buoy 44007 (12 nautical miles southeast of Portland, ME).
  Peak energy and period are read from the station's spectral density plot
  (ndbc.noaa.gov).
- Swell direction and wind: Surfline's Pine Point report.

The `data/buoy/` folder is reserved for future automatic downloads.