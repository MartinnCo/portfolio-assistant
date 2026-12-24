---
title: Manufacturing Analytics on ERP Data
url: /experience/minth-manufacturing-analytics
anchors: yes
about: Minth Tennessee International, Lewisburg, TN
---

## Overview
Faster, more reliable reporting for sales, production and inventory planning at an automotive parts plant.
Role: Business Analyst.
Organisation: Minth Tennessee International, Lewisburg, TN.
Period: Sep 2022 – Sep 2023.
Tools: SQL, Power BI, ERP data, MRP planning, Plex ERP.

## Context

An automotive parts plant ran sales, purchasing, production and inventory on Plex ERP. Reports were built by extracting data manually, so production and sales KPIs arrived late, and material planning relied on numbers that were already out of date.

## My role

As Business Analyst I sat between the operations teams and the data: automating extraction, building KPI dashboards, and analysing material usage for planning.

## What I built
Automated SQL extraction workflows that replaced manual data pulls, so reports refreshed close to real time instead of on a manual schedule.
Two Power BI dashboards. Production: efficiency for about 20 work centers, including injection molding, chroming, painting and assembly. Finance: expense from purchase orders and revenue from shipments by customer.
Material usage analysis feeding MRP planning, to align what the system expected with what production actually consumed.

## Approach
Fix the data supply before the dashboards. Automated extraction came first, so every dashboard sat on the same refreshed data.
Tie analysis to a planning decision. Material usage analysis was framed around the MRP plan, not as a standalone report.
Speak finance and operations. The same data had to answer production questions on the shop floor and expense and revenue questions in finance.

## The hard part: one efficiency measure for 20 work centers

Each work center ran different parts with different cycle times, so raw output could not be compared across, say, molding and assembly. Efficiency rate = (units produced × standard cycle time per unit) ÷ actual hours worked, in the same time unit, × 100%. In plain terms: the standard time the output should have taken, divided by the time it actually took. That put every work center on the same scale.

## Outcomes
Recurring reports moved from manual extraction to automated, near real-time refresh.
Sales and production KPIs became available in shared dashboards instead of separate spreadsheets.
MRP planning was supported by analysis of actual material usage.

## What I learned

In manufacturing, a report is only useful if it arrives before the planning meeting. Speed of data was worth as much as depth of analysis.
