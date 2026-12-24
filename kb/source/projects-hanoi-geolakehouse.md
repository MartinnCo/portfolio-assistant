---
title: Hanoi GeoLakehouse: Urban Growth Forecasting
url: /#projects
---

## Overview
A geospatial lakehouse to predict which land in Hanoi is likely to urbanise next.
Period: Nov 2026 – present.
Status: In progress. Design done · data ingestion next.
Tools: PostGIS, Apache Iceberg (PyIceberg), DuckDB, H3, Google Earth Engine, LightGBM (planned), Python (uv).
Code: https://github.com/MartinnCo/hanoi-geolakehouse.

## Question

Which areas of Hanoi are most likely to become built-up by 2030 and 2035, and how do those predictions compare with the city's land-use plan?

## Plan

Satellite and open geospatial data land in a Bronze/Silver/Gold lakehouse. Land is aggregated onto an H3 hexagon grid, features are built per cell, and a LightGBM model (with a logistic baseline and spatial cross-validation) predicts urban growth.

## Progress
Done: Reproducible environment: Python with uv, PostGIS, DuckDB, PyIceberg, environment check script.
Done: Repository structure, central configuration and data-flow diagrams (level 0 and 1) in Mermaid.
Done: Key design decisions logged, including keeping a raw landing zone and aggregating raster data onto the H3 grid in Google Earth Engine.
Planned: Source schema in PostGIS
Planned: Bronze, Silver and Gold tables
Planned: Ingestion and data quality
Planned: H3 feature store
Planned: Forecast model and 2030/2035 maps
