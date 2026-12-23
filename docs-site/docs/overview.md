---
id: overview
title: 1. PANDA overview
slug: /overview
description: PANDA's purpose, model providers, verified data tools, storage, and deployment boundaries.
sidebar_position: 1
last_update:
  date: 2026-12-04
---

# 1. PANDA overview

**PANDA** means **PERSEUS AI for Natural-language Data Analysis**. It is a
Streamlit chat application for exploring forestry, tree-inventory, forest
simulation, and spatial datasets. Users select a dataset, ask questions in plain
language, and receive explanations, tables, charts, and maps when data permits.

PANDA does not run the Forest Vegetation Simulator (FVS) or Leto stand-creation
model. It reads and explains their outputs. It is not a substitute for a
professional forester, a boundary survey, or a legal determination.

## Current capabilities

- Bounded Python operations and parameterized SQLite queries for CSV/FVS data.
- Maps of usable inventory coordinates, stand polygons and linked TreeMap
  profiles; raster metadata and attribute summaries.
- Model-written explanations based on dataset profiles and verified query facts.
- Conversational follow-ups and general questions, not just data commands.
- Saved chats, uploaded datasets, usage counters and answer feedback when
  application storage is persistent.
- PDF conversation reports with summaries and text appendices. These are not
  automatically approved forest management plans.

The current release identifies itself as v1.1.0. The dashboard still uses
Streamlit; the proposed React migration is not implemented.

## Repository and components

Source: [winterblacksmith/PANDA](https://github.com/winterblacksmith/PANDA).
Read the current default branch before following older integration notes.
Canopy and tree_ai_demo are historical names that remain in some paths and the
`canopy.sqlite` database filename.

| Component | Responsibility |
| --- | --- |
| `app.py` | Interface, dataset selection, chat and data-tool routing |
| `fvs_integration.py`, `fvs_streamlit.py` | FVS queries, charts and spatial results |
| `llm_client.py` | Shared provider selection, requests and fallback |
| `grounded_answers.py`, `conversation.py` | Result-based answers and bounded chat context |
| `dataset_library.py` | Built-in and uploaded dataset library |
| `llm_usage.py`, `response_actions.py` | Usage counts and answer flags |
| `inference_gateway/` | Authenticated FastAPI boundary for private Ollama |
| `docs-site/` | Docusaurus documentation |

## Models and deployment

The shared model client tries configured providers in order. The default is:

```text
Groq -> Google Gemini -> local route
                         |
                         +-- approved Irene gateway, when configured
                         +-- direct Ollama for suitable local development
```

A hosted provider is enabled only when its API key is set.
`PANDA_LLM_PROVIDERS` controls order and membership. Hosted providers can try
backup models; failures and cooldowns determine when PANDA moves on.
Responses include provider metadata so runtime diagnostics can identify fallback.
See [model providers and usage](./architecture/model-providers.md). Availability
and quotas depend on the provider account, not just code defaults.

The local model baseline is `qwen2.5:3b`. On Irene, Ollama stays private behind
FastAPI. Railway needs a separately approved route to that gateway; setting a
URL does not create the route. Live connectivity needs independent testing.
See the [Irene gateway guide](./architecture/irene-inference-gateway.md).

:::warning Data processing boundary
Hosted calls send prompt content to external providers. This can include chat
context, dataset profiles, verified results and report content. Do not describe
this configuration as keeping all data on the user's machine or inside UGA.
For restricted data, use `PANDA_LLM_PROVIDERS=local`, verify the actual endpoint
and access controls, and obtain the relevant data approval. Removing only
Gemini is insufficient while another hosted provider remains enabled.
:::

## How a data question becomes an answer

```text
Selected dataset + question
           |
           v
Bounded intent/filter routing
           |
           v
Python / parameterized SQLite query
           |
           +---- result table and chart
           +---- MU_ID ----> stand polygons
           +---- TM_Value -> TreeMap profile cells
           |
           v
Verified facts + dataset profile
           |
           v
Configured model writes explanation
           |
           v
Numeric checks / correction attempt / deterministic fallback
           |
           v
Displayed result and saved conversation
```

General conversation follows its own model path rather than always running a
query. Routing remains heuristic and may require clarification.
The numerical checks are safeguards, not proof that every statement is correct:
they allow rounding, exempt small numbers, and do not verify every relationship
or non-numerical claim. Review consequential answers against sources and query
results. Answer flags support review; they do not automatically correct or train
the model.

## Datasets and spatial meaning

| Source | Role | Link or key |
| --- | --- | --- |
| Tree-inventory CSV | Inventory records and available coordinates | Inferred column roles and query table |
| FVS CSV | Simulated stand attributes | Stand identifier `MU_ID` |
| FVS shapefile | Stand boundaries | Join on `MU_ID` |
| TreeMap GeoTIFF and companions | Modeled pixels and profile attributes | FVS `TM_Value` matched to raster codes |

A TreeMap profile match is not an exact stand boundary or legal parcel.
Several stands can share a profile. See [FVS and TreeMap](./data/fvs-treemap.md)
for sample data, joins and limitations.

## Persistent storage and access limits

Application-managed data lives under `PANDA_STORAGE_DIR`. Railway should mount
a persistent volume at `/app/storage` and use that storage path. Without
persistent storage, redeploys can erase chats, uploads and usage counts.
Built-in datasets ship in the application image.

| Storage item | Contents |
| --- | --- |
| `canopy.sqlite` | Conversations, dataset query tables, answer flags |
| `library/` | Uploaded datasets and companions |
| `llm_usage.sqlite` | Usage counts and quota observations, not prompt text |

These application files are separate from Ollama's model volume on Irene.
See [dataset library and storage](./data/dataset-library.md).

:::warning Shared deployment limitation
The current chat schema associates saved conversations with datasets, not
authenticated users. It does not provide per-user privacy isolation.
Do not assume uploads, chats or answer flags are private to one visitor on a
shared deployment. Account access controls and server-enforced ownership checks
are needed before handling confidential landowner records.
:::

## Landowner plan drafting

The [landowner plan drafting proposal](./architecture/landowner-plan-drafting.md)
includes a separate, local-only questionnaire prototype for generating
Introduction and Property Location drafts with references to supplied facts.
It does not change the deployed dashboard. PDF ingestion, verified ownership,
and approval workflows are still proposals.
