---
title: Enterprise Lakehouse for a Government Ministry
url: /experience/enterprise-lakehouse
anchors: yes
about: National government ministry (name withheld)
---

## Overview
Turning 18 source systems and 2,000+ KPI requests into governed, AI-ready data products.
Role: BA Lead (10-member BA team).
Organisation: National government ministry (name withheld).
Period: May 2025 – present.
Tools: Kafka, Debezium (CDC), Apache Airflow, Apache Iceberg, PostgreSQL, Apache Superset, MCP, MDM, Metadata management.

## Context

A national government ministry runs about ten departments, each on its own business systems. Data for reporting lived in 18 separate source systems with different schemas, owners and data quality. Every department kept its own spreadsheets of KPIs, so the same metric could have several definitions.

The ministry commissioned an enterprise lakehouse to bring that data together, govern it, and serve it to BI dashboards and an AI assistant.

## My role

I lead a 10-member business analysis team. We own the requirements and data design between the business departments and the engineering team:
Source analysis: database structures, data flows, CDC readiness and data quality for all 18 systems.
KPI analysis: turning 2,000+ KPI and reporting requests into business definitions, aggregation logic, dimensions and data-mart requirements.
Master Data and Metadata Management design: master and reference data, lineage, business glossary and governance rules.
AI readiness: structuring table metadata, schema context and KPI definitions so AI applications can find and interpret data through MCP.

## Architecture

Data moves through five stages:
Ingest. Change data capture with Debezium streams source changes into Kafka; batch loads cover systems without CDC. Airflow orchestrates the pipelines.
Lakehouse layers. Raw data lands in Bronze, is cleaned and standardised in Silver, and becomes business-ready in Gold. Tables are stored in Apache Iceberg.
Master Data Management. Entities shared across systems are cleaned, matched and merged into golden records, which are joined back into the lakehouse before any KPI is computed.
Data marts. KPI marts read only from Gold and are served from PostgreSQL.
Consumption. Marts flow to Superset dashboards through Kafka CDC, and an AI assistant reaches the same marts and their metadata through MCP.

## Key decisions

Resolve master data once, before the marts.

Choice: run MDM between Silver and Gold and join golden records back into the lakehouse, instead of reconciling entities inside each data mart.

Why: with 18 systems and about ten departments, the same organisation or person appears under different codes. If every mart reconciled entities on its own, two dashboards could count the same thing differently.

Trade-off: an extra stage between Silver and Gold, and every KPI depends on the MDM rules being agreed first. We accepted the slower start for consistent numbers everywhere downstream.

Simple, wide marts that read only from Gold.

Choice: where it was enough, design a KPI mart as a single wide table that reads only from the Gold layer, rather than a full star schema of dimension and fact tables.

Why: the consumers are dashboards and an AI assistant that need clear, ready-to-use numbers. One table per KPI group is easier for business users to validate and for the CDC pipeline to deliver.

Trade-off: less reuse across marts and some duplicated columns. A star schema stays the option for subject areas that need many cross-cutting dimensions.

Give the AI assistant governed definitions, not raw tables.

Choice: expose curated metadata (table descriptions, schema context, glossary terms and KPI definitions) to the AI assistant through MCP, so it answers from the same definitions the dashboards use.

Why: a language model that guesses joins over hundreds of raw tables produces confident but inconsistent numbers. The same approach appears in industry tools: dbt's MCP server exposes governed Semantic Layer metrics to LLMs, and OpenMetadata ships an MCP server for catalog search, glossary and lineage.

Trade-off: the assistant can only answer what has been defined and documented, so metadata becomes a deliverable with its own owners and review cycle.

## Data quality

For each source database we agreed data quality rules with the data owners in formal working minutes: validation and standardisation rules per layer, and how each KPI is computed from source data.

## Outcomes
18 source systems analysed for structure, data flows, CDC readiness and data quality.
2,000+ KPI and reporting requests turned into business definitions, aggregation logic, dimensions and mart requirements.
Master Data and Metadata Management designed, covering master/reference data, lineage, glossary and governance.
KPI definitions and table metadata structured for MCP, so AI applications can discover and interpret data assets and metrics.
390+ data marts designed on the Gold layer and handed over.
All KPI and report requirements signed off by the client at acceptance.

## What I learned

The hardest part of a lakehouse is not moving data but agreeing what it means. Getting departments to sign off one definition per KPI did more for trust in the numbers, for both people and AI, than any pipeline change.

## Related engagement: lakehouse upgrade for a telecom operator

For an overseas telecom operator that already ran a lakehouse, I compared two paths: replace the platform, or upgrade it in place. I recommended the in-place upgrade: keep existing data flows untouched, add the new platform's management and integration features on top, and fix individual flows only when numbers are wrong or jobs are slow. It costs less disruption today in exchange for carrying some legacy pipelines longer. The scope also adds KPI aggregation and data preparation for AI/ML use cases.
