---
title: Procurement Analytics and Data Pipelines
url: /experience/sdi-procurement-analytics
anchors: yes
about: SDI Inc., Los Angeles, CA
---

## Overview
Automating how purchasing data in Coupa reaches the buyers and managers who plan with it.
Role: Operations Analyst.
Organisation: SDI Inc., Los Angeles, CA.
Period: Nov 2023 – Feb 2025.
Tools: Python, BeautifulSoup, pandas, python-docx, Power BI, DAX, Coupa, NLP (word frequency, n-grams).

## Context

Purchasing ran on Coupa, a cloud procurement platform. There was no direct database or API access for reporting, so weekly and monthly figures were assembled by hand.

## My role

As Operations Analyst I built the data flow from Coupa to the dashboards and reports the purchasing team used every week, and applied analytics to procurement data to support planning.

## What I built
Automated extraction in Python. Logs in to Coupa, uses BeautifulSoup to reach the data tables and downloads them as CSV, a full load every run. Raw files are kept locally as the Bronze layer.
Validation and clean-up. Each load is checked, data types and codes are standardised, and the clean files are saved as the Silver layer.
Power BI as the Gold and serving layer. DAX measures for the core purchasing KPIs, with three dashboards (weekly, monthly, yearly) for about five core users: buyers, operations analysts and the site manager.
Text analysis of requisitions. Requisitions were entered as free text, with no material master. I used simple NLP (word counts, word clouds and frequent-phrase analysis) to see which items were requested most, then weighted them by quantity and value to estimate demand.
Report automation. A python-docx template fills the weekly and monthly Word reports with the latest figures. I then add the qualitative commentary.

## Key decision: why Python for the pipeline

Without a direct connection, the data had to come through the web interface. Python handled the login, scraping, cleaning and Word reports in one place, so a single script ran the whole weekly cycle.

## Outcomes
The weekly cycle became extract → clean → refresh Power BI → Word report.
Buyers, operations analysts and the site manager read from the same dashboards.
Report writing time went to commentary, not copying numbers.

## What I learned

Most reporting pain is not analysis but plumbing. Once the data arrives on time and in one place, people start asking better questions.
