---
title: Portfolio Risk Lab: Monte Carlo VaR
url: /#projects
---

## Overview
Measuring how much a stock portfolio could lose, with historical, parametric and Monte Carlo methods.
Period: Nov 2026 – present.
Status: In progress. Foundations done · ingestion pipeline next.
Tools: Python (uv), pandas, NumPy, DuckDB, Apache Iceberg (PyIceberg), pytest.
Code: https://github.com/MartinnCo/portfolio-risk-lab.

## Question

For a portfolio of US stocks benchmarked against SPY, how large could a one-day or one-month loss be at 95% and 99% confidence, and which estimation method holds up best in a backtest?

## Progress
Done: Environment and repository, with data kept out of git.
Done: Daily prices since 2015 for the default portfolio, landed as raw batches with a manifest.
Done: Exploratory analysis: simple and log returns, volatility and annualisation, covariance, correlation and drawdown.
Done: Bronze, Silver and Gold table schemas in Iceberg, a generated data dictionary, lineage and traceability docs, with 29 passing unit tests.
Planned: Idempotent ingestion and cleaning pipeline
Planned: Historical and parametric VaR, CVaR
Planned: Monte Carlo VaR (correlated simulation, convergence, stress scenarios)
Planned: VaR backtesting and a one-page risk report
