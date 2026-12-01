# HR Gate Pass Agent

FastAPI service that extracts worker information from PDF documents with Sarvam Document AI, compares values across documents, and pauses for HR review before mapping an approved profile to Mantra-style field names.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/) for dependency and environment management
- A Sarvam API key with access to Document AI
- Network access to the Sarvam API while extracting documents

The application uses FastAPI, LangGraph, and a local SQLite database for workflow checkpoints. Uploaded PDFs are saved under `uploads/`.

## Setup and run

From the project directory in PowerShell:

```powershell
uv sync
```

Set `SARVAM_API_KEY` in the project-root `.env` file:

```env
SARVAM_API_KEY=your_sarvam_api_key
```

Do not commit `.env` or share its contents. The application raises an error at startup if `SARVAM_API_KEY` is missing.

Start the development server:

```powershell
uv run uvicorn main:app --reload
```

- Interactive API documentation: <http://127.0.0.1:8000/docs>
- OpenAPI schema: <http://127.0.0.1:8000/openapi.json>

## Workflow chart

```mermaid
flowchart TD
    A[POST /validate-documents] --> B{Exactly 5 uploads?}
    B -- No --> E[Return HTTP 400]
    B -- Yes --> C[Check PDF extension and 10 MB per-file limit]
    C --> D[Identify document type from filename]
    D --> F[Save PDF and extract fields with Sarvam Document AI]
    F --> G[Compare matching fields across documents]
    G --> H{Any mismatches?}
    H -- Yes --> I[Pause: mismatch_review]
    I --> J[POST /resolve-mismatches/thread_id]
    J --> G
    H -- No --> K[Validate required fields and formats]
    K --> L{Profile valid?}
    L -- No --> M[Pause: validation_review]
    M --> N[POST /validation-review/thread_id]
    N --> K
    L -- Yes --> O[Pause: profile_confirmation]
    O --> P[POST /confirm-profile/thread_id]
    P --> Q{Approved?}
    Q -- No --> R[End: profile_not_confirmed]
    Q -- Yes --> S[Map worker fields to portal field names]
    S --> T[End: mapping_completed]
    U[GET /status/thread_id] -. inspect saved state at any stage .-> I
    U -.-> M
    U -.-> O
```

The workflow does **not** log in to Mantra, fill a portal form, upload documents to a portal, or submit a gate pass. Approval only advances the local workflow to field mapping.

## Documents and upload requirements

`POST /validate-documents` expects exactly five files in a `multipart/form-data` field named `files`. Each file must have a `.pdf` filename and be no larger than 10 MB. The document type is inferred from the filename:

| Document type | Filename keywords |
|---|---|
| Aadhaar | `aadhaar`, `aadhar`, `uidai`, `adhar` |
| Bank passbook | `bank`, `passbook`, `bank_statement` |
| ESIC | `esic`, `esi`, `insurance` |
| PF/UAN | `uan`, `pf`, `epfo`, `provident_fund` |
| Offer letter | `offer_letter`, `offer`, `appointment_letter`, `off` |

Use filenames that clearly identify the document type (for example, `worker_aadhaar.pdf`). The service checks the number of files but does not enforce one file of each type. It saves files under `uploads/<thread_id>/` and retains workflow checkpoints in `checkpoints.sqlite`.

Sarvam Document AI performs extraction. The extracted fields depend on the recognized document type. The workflow compares common fields such as name, father name, dates, UAN, ESIC number, Aadhaar number, and bank information where the source documents provide them. Identifiers are masked in comparison values shown for review.

## API reference

All routes are available at the server root (no additional API prefix).

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/validate-documents` | Upload five PDFs, extract and compare values, and start the workflow |
| `POST` | `/resolve-mismatches/{thread_id}` | Submit HR corrections for document mismatches |
| `POST` | `/validation-review/{thread_id}` | Provide or verify values flagged as missing, invalid, or unverified |
| `POST` | `/confirm-profile/{thread_id}` | Approve or reject a valid worker profile |
| `GET` | `/status/{thread_id}` | Read the saved workflow state and next graph steps |

### `GET /`

Returns:

```json
{
  "message": "HR Gate Pass Agent is running."
}
```

### `POST /validate-documents`

Send exactly five PDF files as multipart form-data, all under the `files` field. In Swagger UI, use **Try it out** and add all five files.

The response contains a generated `thread_id`. Save it for the review, approval, and status requests. Workflows paused for HR return `paused: true` and a `request` array. The request's `type` identifies the next action:

- `mismatch_review`: inspect `mismatches` and `worker_profile`; then submit corrections.
- `validation_review`: inspect `validation_errors` and `worker_profile`; then submit verified values.
- `profile_confirmation`: review `worker_profile` and `validation_result`; then approve or reject.

Example paused response:

```json
{
  "thread_id": "generated-thread-id",
  "paused": true,
  "request": [
    {
      "type": "mismatch_review",
      "message": "Review mismatches and enter corrections.",
      "mismatches": [],
      "worker_profile": {}
    }
  ]
}
```

### `POST /resolve-mismatches/{thread_id}`

Resume a `mismatch_review` pause. Send corrected values keyed by the field names shown in the mismatch details:

```json
{
  "corrections": {
    "name": "Correct worker name"
  }
}
```

The workflow compares the documents again after applying the corrections. A corrected value does not change the original extracted document data.

### `POST /validation-review/{thread_id}`

Resume a `validation_review` pause. Supply HR-verified values in `verified_fields`, keyed by the fields listed in the validation request:

```json
{
  "verified_fields": {
    "date_of_birth": "31/12/1990",
    "uan_number": "123456789012"
  }
}
```

The accepted keys are limited to fields currently reported as missing, invalid, or requiring verification. Values must be non-empty strings. The workflow validates the profile again after review.

### `POST /confirm-profile/{thread_id}`

Resume a `profile_confirmation` pause after reviewing the complete profile:

```json
{
  "approved": true
}
```

Use `false` to reject. An approved profile proceeds to field mapping; a rejected profile ends with `profile_not_confirmed`.

### `GET /status/{thread_id}`

Returns the current saved state and LangGraph next steps:

```json
{
  "thread_id": "generated-thread-id",
  "values": {
    "workflow_status": "comparison_completed"
  },
  "next_steps": ["resolve"]
}
```

An unknown thread ID returns HTTP 404.

### Common errors

- HTTP 400: wrong number of files, invalid file type or size, unrecognized filename, or invalid/pending workflow input.
- HTTP 500: document extraction or other server-side runtime failure.
- HTTP 502: extraction request failed; check Sarvam API configuration, connectivity, and quota.

The exact error response may vary by which workflow step failed. Use `/docs` for the live OpenAPI request schemas.

## Profile validation and mapping

The current validation step requires these fields:

- `name`
- `father_name`
- `date_of_birth`
- `date_of_joining`
- `uan_number`
- `esic_number`
- `aadhaar_number`

Dates must be in `DD/MM/YYYY` format. UAN and Aadhaar values must contain 12 digits; ESIC values must contain 10–17 digits. The service also blocks approval while document mismatches or unverified HR corrections remain.

After approval, the mapper translates available worker-profile fields to portal-style names (for example, `name` to `employee_name` and `uan_number` to `uan`). Mapping currently expects every configured mapped field to be present; the seven validation-required fields alone may not be sufficient for mapping to complete. Mantra portal automation is not implemented.

## Project layout

```text
main.py                         FastAPI app and health route
app/api/routes.py               Workflow API endpoints
app/core/config.py              Upload limits, paths, and environment loading
app/core/database.py            SQLite LangGraph checkpointer
app/schemas/                    Request and document extraction schemas
app/services/                   PDF handling, extraction, comparison, validation, mapping
app/graph/                      Workflow state, nodes, routing, and graph
uploads/                        Uploaded PDF files, created at runtime
checkpoints.sqlite              Workflow checkpoints, created at runtime
```

## Data handling note

Worker documents and extracted personal information are sensitive. Before using real records, ensure access controls, secure storage, retention/deletion rules, audit logging, and applicable privacy requirements are addressed. Uploaded files and the local checkpoint database are not automatically described here as encrypted or access-controlled.
