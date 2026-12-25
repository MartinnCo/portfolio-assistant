---
title: Semantic Studio
url: /projects/semantic-studio
anchors: yes
---

## Overview
A browser studio for defining KPIs once and using the same number everywhere. It joins tables on a diagram, checks the model against the data, and blocks publishing while errors remain.
Period: Dec 2026 – present.
Context: Personal project · synthetic data.
Status: In progress. .
Tools: Semantic layer, Data modelling, SQL, JavaScript, Python.

## The problem

In the HR sample, month-end headcount has one row per employee. Joined to position history, 2,155 rows become 2,603, because an employee who changed jobs has several history rows. Counts, sums and averages then include those people more than once. The query runs, the chart looks normal, and the number is wrong.

When every report writes its own SQL, the same mistake repeats and is hard to spot. Semantic Studio keeps joins, KPI definitions and allowed breakdowns in one model, and every chart or answer is computed from it.

## How it works
The designer adds CSV or Excel files. The Studio detects types and keys.
The designer joins tables on a diagram and defines KPIs as sentences. The Studio computes each result and writes its SQL.
Each KPI is reviewed. Ask only uses reviewed or certified KPIs.
Nine checks run on the data. An error blocks publishing and sends the designer back to the join or the KPI.
Publishing freezes a version that can be restored. The model exports as YAML.

## What it does
Model the data on a diagram. Drag from one field to another to join tables, or accept a suggested join.
Define a KPI as a sentence. For example: "Distinct count of employee code in month-end headcount, on the last date of the period." Ratios, formulas and monthly averages work too.
Block wrong numbers. Checks catch double counting, ambiguous joins, missing fields, rates that are summed, and saved questions whose answer has changed.
See the impact before a change. Simulate losing a field and trace the joins, KPIs, charts and questions that depend on it.
Use the numbers. Dashboards are built from the model's KPIs. A second sample, retail sales, runs on the same engine.
Ask, and see the source. Each answer shows its KPI, review status and SQL. If no KPI matches, it says so. Matching uses keywords today, not an AI model.

## Next
Flask API and a PostgreSQL connection
Chatbot on a self-hosted Hugging Face model
Sign-in and user roles

## How it was built

I defined the problem, the model rules, the nine checks and how results are verified. Claude Code wrote the code and tests.

## How the numbers are checked
1,904 HR and 978 retail queries compared with DuckDB running the SQL the Studio writes: no differences (24 Dec 2026).
A separate Python script computes the 20 HR KPIs without reading the model.
Expected answers are saved with the model, so an edit that changes a number shows up.
At a glance: KPIs in the HR sample model: 20; Rows of synthetic HR data: 159,990; Checks before publishing: 9; Test queries, no differences from DuckDB: 2,882.
All sample data is synthetic: 11 HR tables, 159,990 rows, 36 months.
