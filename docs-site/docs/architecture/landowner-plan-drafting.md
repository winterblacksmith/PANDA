---
id: landowner-plan-drafting
title: Landowner plan drafting proposal
description: Proposed evidence-first workflow for introductions and property-location sections.
last_update:
  date: 2026-12-04
---

# Landowner plan drafting proposal

**Status: local questionnaire prototype implemented.** It drafts two
reviewable sections, not a complete management plan or treatment prescription.
PDF ingestion, private project storage, GIS lookups and approval are future work.

## Run the prototype

From the repository root with the existing PANDA dependencies installed:

```sh
python -m streamlit run landowner_prototype.py --server.address 127.0.0.1 --server.port 8504 --browser.gatherUsageStats false
```

1. Open the local address in the terminal and select **Load fictional example**.
2. Select **Review fact sheet**. The submitted facts have reference IDs;
   unknown values appear separately for follow-up.
3. Select **Confirm facts and generate draft**. Read both sections and check
   their references against the fact sheet. This confirms the questionnaire
   snapshot, not the truth of a claim about the property.
4. Edit the sections if needed and download the plain-text draft and fact
   sheet. Manual edits are not verified. Resubmitting the questionnaire
   invalidates the previous draft. Clearing the form also clears the draft.

The prototype uses templates by default. If enabled, local `qwen2.5:3b`
chooses from predefined wording and ordering options via the
[Ollama chat API](https://docs.ollama.com/api/chat). Only field availability and
counts are sent to loopback Ollama; model text is never inserted as a property
claim. Missing or invalid model responses fall back to the template with a
visible notice. Neither the main app's provider chain nor any hosted service
is used. The prototype stores only session state and refuses to run on
Railway or on a non-loopback Streamlit listener. Use synthetic or approved
redacted inputs only.

The rest of this page describes the proposed full workflow. It does not claim
that the prototype provides private accounts, source-PDF provenance, independent
fact verification, approved report exports or parcel mapping.

## Intended output

1. **Introduction:** plan purpose/scope, owner-confirmed goals, brief property
   overview, and source/assessment dates.
2. **Property Location and Description:** confirmed town/county/state, supplied
   parcel reference or legal description, distinct acreage scopes, confirmed
   access information and supported landscape context.

The model writes prose. It does not establish ownership, legal boundaries,
access rights, present ecological conditions or regulatory compliance.

## Lessons from the supervisor's examples

Historical examples were reviewed locally. No PDFs, owner contact details or
copied narrative passages are included in this repository. References below
use physical PDF page numbers.

| Example | Relevant sections | Design lesson |
| --- | --- | --- |
| Washington tree-farm plan (2010) | Objectives / Property Description, pp. 4-5 | Total property and plan/certification areas differ. Keep each acreage with its meaning. |
| Ogle plan (2012) | Goals / Property Location and Description, p. 2 | Supplied filename says Indiana, but body says Illinois. Flag conflicts; do not trust filenames as property evidence. |
| Vermont plan (2019) | Property Summary / Overview, pp. 2-3 | Separate whole parcel, proposed lot, forest area, building envelope and conservation area; preserve proposed versus established status. |

Use the examples for structure, not as facts about a new property. Never copy
another owner's goals, access routes, observations or legal statements. Old
plans describe historical conditions, not necessarily present conditions.

## Phase 0: privacy gate

Before uploading real private landowner records:

- Add authentication and server-enforced ownership to chats, uploaded files,
  projects, facts, drafts, exports and answer flags. Dataset-keyed chats are not
  user isolation. Test cross-user access by object ID, not only UI hiding.
- Agree with UGA/the supervisor on permitted storage, retention/deletion,
  backup access and model providers. Minimize personal contact information.
- Enforce provider policy per approved workspace/project. Local-only projects
  must never fall back to Groq/Gemini, even when Irene fails. A prompt saying
  "keep private" cannot enforce this.
- Prototype privately with synthetic or approved redacted facts until these
  controls exist. Public PANDA is not yet a confidential owner workspace.

## Phase 1: structured intake before PDF automation

Start with a form; a vector database and model fine-tuning are not required.
The form is the canonical input and should work without any PDF.

| Inputs | Required handling |
| --- | --- |
| Project label, optional owner display name, town/county/state | Confirm jurisdiction; historic names do not prove current ownership. |
| Total acres, plan acres, forest acres | Store unit, scope, source and date separately; unknown is not zero. |
| Owner goals and priorities | Explicit owner confirmation, not model invention. |
| Supplied parcel/legal description and boundary, if available | Preserve exact identifiers/fractions; do not invent a legal description. |
| Confirmed access information | Nearby road does not imply access rights. |
| Source/observation dates | Distinguish historic, proposed and currently confirmed facts. |

Ask targeted questions about missing fields. Geometry is optional for a simple
owner-confirmed location paragraph, but required before computed spatial claims.

The prototype implements validated inputs in `property_profile.py`, bounded
drafting in `plan_drafting.py`, and review in `landowner_prototype.py`. For any
future shared deployment, reuse the shared model client only through the
approved provider-policy boundary.

## Phase 2: supporting PDFs and evidence confirmation

1. Upload authorized PDFs to a private project with type, size and page limits.
   Treat text as data, never instructions; ignore executable attachments and
   do not follow embedded links automatically.
2. Extract page-aware text; use OCR only for scanned pages. Record file hash,
   page, extraction method/version and uncertain OCR, especially legal fractions.
3. Propose candidate facts, each with its exact supporting excerpt and page.
4. Display conflicts/missing facts for confirmation. Multiple acreage scopes
   are not necessarily contradictions; the system must preserve their labels.
5. Forester/owner accepts or edits the fact sheet; record provenance for edits.

Three example PDFs do not justify training a new model. Page-aware extraction
and structured facts are sufficient initially. Add project-scoped retrieval
only when a larger approved document corpus needs it.

## Data contract and storage

Each fact needs a typed value plus provenance, rather than an unstructured note:

```json
{
  "field": "plan_acres",
  "value": 57.5,
  "unit": "acre",
  "scope": "plan_area",
  "source_id": "source-record-id",
  "page": 2,
  "source_date": "2025-01-15",
  "status": "needs_confirmation",
  "confirmed_by": null
}
```

Illustrative value only, not a default acreage. Source records additionally
store the supporting excerpt, hash, extraction method and owner/project key.
Proposed tables: `property_projects`, `property_sources`, `property_facts`,
`plan_drafts`, `plan_reviews`. Finalize schema/migrations during implementation.
Every record needs access ownership. Drafts retain a versioned fact snapshot,
model/provider, generation settings and reviewer/approval status. Changing facts
makes prior approvals stale. No API keys belong in these tables.

## Phase 3: draft -> validate -> human review

1. Generate only the two requested sections from confirmed facts and a neutral
   outline. Explicitly date historical source statements.
2. Request structured paragraphs/claims with supporting fact IDs. Reject
   references outside the current project's confirmed fact snapshot.
3. Validate acreage scopes/units, jurisdiction, names, dates, and qualifiers.
   Do not strip words such as proposed, approximate or reported.
4. Show unresolved claims instead of inventing prose to fill gaps. Current
   approximate number checking is not sufficient: it exempts small values and
   does not verify legal meaning or relationships between facts.
5. Present draft and evidence side by side. Let a forester edit, regenerate or
   approve each section; record reviewer edits without pretending they are
   automatically source-verified.
6. Mark output as a draft until review is recorded. Do not generate approval
   signatures, certifications or assertions that a survey/site visit occurred.

Never infer the absence of easements, wetlands, protected species, restrictions
or hazards from silence in a source. Exclude treatment/harvest prescriptions
and legal/compliance determinations from this first feature.

## Phase 4: optional GIS enrichment

Only after intake/drafting is reliable:

- Confirm the actual parcel boundary or approved source, CRS and date.
  Address geocodes and TreeMap profiles are not surveyed boundaries.
- Spatially intersect that boundary with relevant stand/raster layers. Current
  MU_ID/TM_Value matching does not automatically create a parcel inventory;
  regional FVS totals cannot be presented as that owner's totals.
- Record area calculation method, source year, resolution and NoData handling.
  Keep computed area separate from deed/owner-supplied acreage.
- Roads, administrative areas and water features need approved sources; PANDA
  does not currently fetch these automatically. Label modeled attributes as
  modeled, not field observations or proof of legal status/access.

## Phase 5: exports and acceptance tests

Reuse appropriate PDF formatting utilities, but create a separate plan-section
export rather than renaming a chat transcript. Include reviewed sections,
sources, dates, unresolved limitations and draft/review status. Editable Word
export can follow later.

Required pilot tests:

- Complete intake produces two fact-supported sections; missing inputs trigger
  questions rather than invention.
- Conflicting location, multiple acreage scopes and legal-description fractions
  survive extraction and require appropriate confirmation.
- Old/proposed conditions are not rewritten as current/approved conditions.
- Claims cite evidence from the correct project; unsupported legal/ecological
  assertions are blocked or flagged.
- Embedded prompt instructions cannot override the system or provider policy.
- One user cannot access another's sources, chats, drafts, flags or exports.
- Local-only policy survives provider failure; changed facts invalidate approval.
- Exported PDF preserves citations/caveats; model failure never yields an
  apparently approved plan. Logs omit personal text and secrets.

Have the supervisor/forester score factual correctness, completeness, missing-data
handling and editing effort against manual drafts. Require zero invented property
facts in the reviewed pilot set; this is a release gate, not a statistical
guarantee for unseen properties.

## Delivery order

1. Supervisor approves outline, required fields and privacy policy.
2. Private synthetic-data prototype: intake -> confirmed facts -> draft -> review.
3. Add authorized PDF extraction and conflict handling.
4. Run forester-reviewed pilot, then add reviewed exports.
5. Consider GIS enrichment and additional sections only after the pilot passes.

Irene connectivity is a separate workstream. No network/port changes are needed
to design this workflow or prototype it with approved non-sensitive data.
