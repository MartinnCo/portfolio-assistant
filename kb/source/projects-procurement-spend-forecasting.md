---
title: Daily Procurement Spend Forecasting
url: /projects/procurement-spend-forecasting
anchors: yes
---

## Overview
A self-initiated forecasting pipeline that predicts daily purchasing spend from order history.
Role: Self-initiated, built alone.
Period: Jun 2024 – Aug 2024.
Context: Self-initiated project at SDI · company data not published.
Tools: Python, pandas, scikit-learn Pipeline, XGBoost, Random Forest, Gaussian Process, ARIMA, TensorFlow/Keras (LSTM, GRU, RNN).
Part of my work at SDI.


## Problem

I wanted to understand how customers' ordering patterns drive their purchasing spend, and whether that spend could be predicted ahead of time. The first version forecasts daily spend for two operating sites, a few days to a couple of weeks ahead, from order history alone.

## Data

Purchase-order history for two sites: order number, order date and estimated order total. Orders were de-duplicated, then aggregated into one daily spending series. Missing days were filled so the series had a regular daily frequency.

## Approach

I built the feature engineering as a reusable scikit-learn Pipeline of custom transformers, so the same steps run identically for training and forecasting:
Aggregate: de-duplicate orders and sum spend per day.
Calendar features: weekday, month, year, ISO week number and US federal holidays.
Lag features: spending for each of the previous 30 to 90 days.
Growth and rolling features: day-over-day growth and rolling windows from 9 to 200 days.
Scaling and clean-up: standardise spend, drop rows left incomplete by the lags.

The data was split by time (the most recent 10–20% held out), never shuffled, so the test set always came after the training set.

Over the summer I built the model, tuned it, and refined the evaluation, adding variance and deviation measures between forecast and actual spend.

## Models compared
XGBoost, tuned with grid search, plus a version with a custom asymmetric loss that weights one direction of forecast error more heavily than the other.
Random Forest and Gaussian Process regression.
ARIMA / auto-ARIMA as a classical time-series baseline.
Neural networks: LSTM, GRU and simple RNN models in Keras.

Models were evaluated with RMSE, MAE and R², and by plotting the last ten days of predictions against actual spend. XGBoost gave the best results of the models compared.

## What I learned
Lag and calendar features carried most of the signal; feature importance made that visible.
With one noisy daily series, deep models were not automatically better than gradient boosting.
A custom loss is a business decision, not a technical one: it encodes which mistake costs more.

## Next step

Extend the forecast from total spend to which products are likely to be ordered next. Rebuild the pipeline on a public retail sales dataset, add time-series cross-validation and a simple forecast dashboard, and publish that version on GitHub.
