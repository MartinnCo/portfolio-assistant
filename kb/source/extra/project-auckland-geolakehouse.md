---
title: Auckland GeoLakehouse
url: /projects/auckland-geolakehouse
---

## What is the Auckland GeoLakehouse project?
Personal project, Nov – Dec 2026, version 1 complete. Huy's geospatial project forecasts where mainland Auckland, New Zealand, is likely to change from non-built to built in 2025–2030 and 2030–2035, and compares the forecast with the Auckland Unitary Plan. It also measures how much new development lies in flood plains and how close it is to a railway station.

## Why Auckland instead of Hanoi?
The study area moved from Hanoi to Auckland because Auckland publishes plan zones and flood plains as vector data and has dated station openings.

## How accurate is the Auckland urban growth model?
Open data (Dynamic World land cover, NASADEM terrain, Unitary Plan zones, Auckland Council flood plains, OpenStreetMap stations) lands in a raw zone and PostGIS, then moves through Apache Iceberg Bronze, Silver and Gold tables on about 40,600 H3 cells at resolution 9. A cell becomes urban when its three-year median built share crosses 50% and grows by at least 15 points. LightGBM was trained on 2017–2020 and tested on 2020–2023: average precision 0.277 against 0.122 for logistic regression and 0.059 for a built-share rule, and it found 58% of the new urban cells in its top 555. Of 367 new urban cells from 2017 to 2023, 150 are mainly residential and 93 mainly rural. 44% of new urban cells touch a flood plain (at least 10% of their area), against 35% of all land cells. Only 13% of new urban cells are within 2 km of a station.

## What are the limits of the Auckland forecast?
Limits: the forecast is probably too high (259 expected against 111 observed in the test period), labels come from satellite data, and the model does not know plan zones or consents.

## Who wrote the code for the Auckland project?
Huy built the Auckland GeoLakehouse with Claude as an AI coding assistant. He set the questions, study area, label rule and test periods, made the design decisions and ran the pipeline on real data. Repo: github.com/MartinnCo/auckland-geolakehouse
