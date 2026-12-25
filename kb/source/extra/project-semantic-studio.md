---
title: Semantic Studio
url: /projects/semantic-studio
---

## What is Semantic Studio?
Personal project, Dec 2026 – present, in progress. Semantic Studio is a browser semantic layer. You add CSV or Excel tables, join them on a diagram, and define KPIs as sentences, for example "distinct count of employee code in month-end headcount, on the last date of the period". Nine checks run on the data and block publishing while errors remain, such as double counting, ambiguous joins, missing fields and rates that are summed. Dashboards and answers are computed from the same KPI definitions. Ask matches questions by keywords today, not with an AI model.

## How are Semantic Studio's numbers checked?
The numbers are checked against DuckDB: 2,882 test queries (1,904 HR and 978 retail) with no differences. A separate Python script recomputes the 20 HR KPIs. All sample data is synthetic: 11 HR tables, 159,990 rows, 36 months. It runs entirely in the browser; a Flask API, PostgreSQL and a self-hosted Hugging Face chatbot are planned. Huy set the problem, the model rules and the checks; Claude Code wrote the code and tests.
