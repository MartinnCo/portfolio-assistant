---
title: E-Commerce & Smart Logistics Command Center
url: /projects/ecommerce-command-center
anchors: yes
---

## Overview
A three-page Power BI dashboard for a fictional Vietnamese e-commerce and logistics business, built end to end on synthetic data.
Period: May 2026.
Context: Personal project · synthetic data.
Status: Completed.
Tools: Power BI Desktop (PBIP, PBIR, TMDL), DAX, Power Query, Python (pandas, numpy), Power BI Modeling MCP, Claude, Git.
Code: https://github.com/MartinnCo/powerbi-command-center.

## Problem

The leadership of an e-commerce company that sells through an app, a website and a B2B channel, and delivers through six regional hubs, needs three answers in under a minute each: Are we growing profitably? Who buys, and what drives margin? Are we delivering on time? Each page of the dashboard answers one of these questions.

## What I built
Synthetic data in Python. A Star Schema generated with a fixed seed: 10,000 orders, 1,000 customers, 150 products, 6 regions and 730 days. It simulates seasonality, channel habits by weekday, Pareto concentration, SLA-driven delays, and their effect on returns and ratings. A validation script checks keys and business rules.
Semantic model. fact_orders with four dimensions, all one-to-many and single-direction. 28 DAX measures, each with a display folder, description and format string, edited through the Power BI Modeling MCP server.
Report as code. A layout plan defines every visual. A build script turns it into Power BI Project (PBIR) files for 3 pages and 47 visuals, and a checker tests for overlaps, spacing and missing fields.
Futuristic dark theme, with one accent glow per page on the most important visual.
Built with Claude as a pair-builder, in seven phases with a human check after each one. Every measure was validated with DAX queries against the data generator's benchmarks before it went on a page.

## Results
3 pages, 47 visuals and 28 DAX measures.
Every measure matches the generator’s benchmarks.
Each page loads in under 0.8 s in Power BI Desktop, and every DAX query runs in under 100 ms.
What the dashboard shows, 2025 → 2026: Net revenue (+13.2%): $1.60M → $1.81M; Gross margin: 22.2%; Orders: 10,000; Average order value: $375; On-time delivery: 87.2%.
All figures come from synthetic data generated for this project. They are not real business results.
