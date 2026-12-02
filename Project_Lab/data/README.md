# Data

## Synthetic grids (no files needed)

Flat, mound, and slope test grids are generated in code by `make_synthetic_grid`
in `src/secret_spot.ipynb`, so they always regenerate exactly.

## Bathymetry (`data/bathymetry/`)

| File | Source | Area | Format |
|---|---|---|---|
| *(to be added)* | GEBCO download application | Pine Point, ME (~10 km box) | Esri ASCII raster |

**How to regenerate:** use the GEBCO download application (gebco.net), select the
bounding box listed above, and choose the Esri ASCII raster format. GEBCO stores
*elevation* (negative below sea level); `load_bathymetry` converts it to depth.

**Citation:** GEBCO Compilation Group, GEBCO Grid (year of release used).

## Buoy readings (`data/buoy/`)

| Station | Location | Use |
|---|---|---|
| NDBC 44007 | 12 NM SE of Portland, ME | Swell input for Pine Point and East End Beach |
| NDBC 44097 | Block Island, RI | Swell input for Narragansett |

For the prototype, a few readings (peak energy, peak period, direction, height) are
entered by hand. Source: National Data Buoy Center (ndbc.noaa.gov).
