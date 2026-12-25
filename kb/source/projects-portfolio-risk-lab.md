---
title: Portfolio Risk Lab: Monte Carlo VaR
url: /projects/portfolio-risk-lab
anchors: yes
---

## Overview
How much could a stock portfolio lose in a day or a month? Four ways to estimate it, each tested against 2,479 days of real market history.
Period: Nov – Dec 2026.
Context: Personal project · real market data.
Status: Completed.
Tools: Python (uv), NumPy, SciPy, Apache Iceberg (PyIceberg), pandas, PyArrow, Plotly, pytest, Claude, Git.
Code: https://github.com/MartinnCo/portfolio-risk-lab.

## Question

Value at Risk (VaR) is a loss limit that should be broken only 5% or 1% of the time. For an equal-weight portfolio of seven US stocks, how large is that limit over one day and one month, and which way of estimating it can be trusted?

Open the live report to see the full answer on one page, or read the Validation notes.

## What I built
A small lakehouse. 23,840 daily price rows from 2015 to November 2026, in Iceberg Bronze, Silver and Gold tables. Raw downloads are never overwritten, and a rerun adds no duplicates. Extreme days are flagged and kept, because they are what VaR measures.
Four VaR methods. Historical, parametric, and Monte Carlo with correlated normal and Student-t returns, using 100,000 paths and a fixed seed.
A backtest with no look-ahead. Each forecast uses only the 500 trading days known at that time. An automated test changes all future prices and checks that no forecast moves.
Stress tests. Every correlation raised to 0.8, and the 2020 and 2022 crises replayed with today's weights.
A report generated from the data. Every number is read from the Gold tables, and none is typed by hand. The project has 186 passing tests.

## How I worked with Claude

I set the questions, scope and pass rules, approved each plan, and ran the project on real data. Claude Code wrote the code and tests, and a separate Claude chat reviewed the code and numbers and taught me the methods.

## What comes next

All four methods weigh the last 500 days equally, so they notice a storm late. A volatility model such as GARCH, which reacts faster, is the natural next step.

## Results
No method passed all four backtests. That is the main finding, and the pass rule was fixed before the results were seen.
The bell curve is too optimistic: its 99% limit was broken 53 times in 2,479 days, against about 25 expected.
Historical was the least wrong over one day, with 27 breaks. Over 21 days it was the weakest at 99%, though that sample has only 118 periods.
Equal money is not equal risk: each stock is 14.3% of the portfolio, but TSLA carries 33.8% of the risk and KO 1.6%.
Key numbers, with data up to 6 November 2026: 99% 21-day VaR if all correlations rise to 0.8: 12.17% → 18.42%; 99% 1-day VaR (historical): 3.29%; Methods that passed every test: 0 of 4; TSLA’s share of the risk: 33.8%; 2020 crash, today’s weights: −35.5%.
A learning project on seven well-known US stocks, so the past looks better than it would have to a real investor. It does not forecast prices and is not investment advice. A backtest does not guarantee future results.
