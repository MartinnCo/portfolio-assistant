---
title: Auckland GeoLakehouse: Urban Growth Forecast
url: /projects/auckland-geolakehouse
anchors: yes
---

## Overview
Where will Auckland build next, and does that match the plan? A geospatial lakehouse and a LightGBM forecast on H3 hexagons, tested on a later period.
Period: Nov – Dec 2026.
Context: Personal project · open data.
Status: Completed. Version 1.
Tools: PostGIS, Apache Iceberg (PyIceberg), DuckDB, H3, GeoPandas, Google Earth Engine, LightGBM, scikit-learn, Python (uv).
Code: https://github.com/MartinnCo/auckland-geolakehouse.

## Question

Which parts of mainland Auckland will change from non-built to built in 2025–2030 and 2030–2035, and does that match the Auckland Unitary Plan? Two side questions: how much new development lies in flood plains, and how close is it to a railway station?

## What I built
A geospatial lakehouse. Open data lands in a raw zone, vector layers load into PostGIS, and everything moves through Apache Iceberg Bronze, Silver and Gold tables. Silver fixes coordinate systems, geometry and water cells; Gold holds one row per H3 cell.
H3 hexagons as the unit. About 40,600 cells at resolution 9, each about 0.11 km². Google Earth Engine aggregates 10 m land cover and terrain onto the grid.
A clear label. A cell becomes urban when its built share, as a three-year median, crosses 50% and grows by at least 15 points.
A fair test. Trained on 2017 to 2020, tested on 2020 to 2023 with no shared images, plus spatial cross-validation. LightGBM is compared with a logistic regression and a rule that ranks cells by built share. Plan zones are kept out of the model, so the comparison with the plan stays independent.
Three analyses on the Gold tables: forecast against plan zones, flood exposure, and rail access as stations opened, from Parnell in 2017 to the City Rail Link in 2026.

## How far to trust it
The forecast for 2030 and 2035 assumes the three-year chance stays the same.
About 20% of the new urban cells fall below the limit again in 2023 to 2025, so the satellite labels still carry noise.
The model prefers rural areas that are already partly built, which may be lifestyle blocks or greenhouses.

## How I worked with Claude

I set the questions, the study area, the label rule and the test periods, made the design decisions and ran the pipeline on real data. I built it with Claude as an AI coding assistant, which also taught me the methods step by step.

## What comes next

Running the same pipeline on Spark, Sedona and Trino, and a transfer test in another city.

## Results
LightGBM found 58% of the new urban cells in its top 555, against 39% for a logistic regression and 31% for a simple rule. It was tested on 2020 to 2023, a period it had not seen.
Of 367 cells that became urban between 2017 and 2023, 150 are mainly in residential zones and 93 mainly in rural zones.
44% of the new urban cells have at least a tenth of their area in a flood plain, against 35% of all land cells.
Only 13% of the new urban cells are within 2 km of a railway station, against 39% of the cells that were already urban in 2017.
Key numbers (accuracy measured on 2020 to 2023): Average precision, LightGBM (logistic 0.122): 0.277; New urban cells found in the top 555: 58%; H3 cells, resolution 9: ~40,600; Forecast cells to 2035 in mainly rural zones: 231 of 520.
The forecast is probably too high: in the test period the model expected 259 new urban cells and 111 were observed. Use the map to compare places, not to count cells. Labels come from satellite land cover, not surveys, and the model does not know plan zones, consents or infrastructure.
