import uuid
from fastapi import APIRouter, File, HTTPException, UploadFile
from langgraph.types import Command
from app.core.config import EXPECTED_PDF_COUNT
from app.graph.workflow import agent
from app.schemas.requests import CorrectionRequest,ProfileApproval,ValidationRequest
from app.services.browser_client import start_browser_agent
# from app.services.ai_extractor import extract_worker_details
from app.services.pdf_service import save_pdf_and_extract_name
from app.services.sarvam_extracter import extract_worker_document
from datetime import datetime

import traceback

router = APIRouter()


def _thread_config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def _format_result(result: dict) -> dict:
    pending = result.get("__interrupt__", [])
    if pending:
        return {
            "paused": True,
            "request": [item.value for item in pending],
        }

    return {
        "paused": False,
        "workflow_status": result.get("workflow_status"),
        "worker_profile": result.get("mapped_data") if result["mapped_data"] else result.get("worker_profile"),
        "portal_status": result.get("portal_status"),
    }

##upload documents- Router
@router.post("/validate-documents")
async def validate_documents(files:list[UploadFile] = File(...)):
    print("api called=",datetime.now())
    if len(files) != EXPECTED_PDF_COUNT:
        raise HTTPException(
            status_code=400,
            detail=f"Upload exactly {EXPECTED_PDF_COUNT} PDF files.",
        )
    thread_id = str(uuid.uuid4())
    documents = []
    records = []

    try:
        for upload in files:
            document = await save_pdf_and_extract_name(upload, thread_id)
            print("pdf saved",datetime.now())
            details =await extract_worker_document(document["path"],document["document_type"])
            print("ai doc extracted",datetime.now())

            record = {
                **details,
                "filename": document["filename"],
            }
            records.append(record)
            documents.append(document)
        print("loop ended ",datetime.now())
        print("ALL DOCUMENTS EXTRACTED")

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=(
                "AI extraction failed. Check the Gemini API key, model "
                "configuration, network connection, and API quota."
            ),
        ) from exc
    finally:
        for upload in files:
            await upload.close()

    initial_state = {
        "documents": documents,
        "extracted_details": records,
        "mismatches": [],
        "worker_profile": {},
        "corrections": {},
        "profile_confirmed": False,
        "workflow_status": "started",
        "portal_status": "not_started",
        "comparisons":[]
    }

    result = agent.invoke(initial_state, config=_thread_config(thread_id))
    return {"thread_id": thread_id, **_format_result(result)}


# ##resolve mismatches-router
@router.post("/resolve-mismatches/{thread_id}")
def submit_corrections(thread_id: str, request: CorrectionRequest):
    try:
        result = agent.invoke(
            Command(resume=request.corrections),
            config=_thread_config(thread_id),
        )

    except Exception as exc:
        print("ERROR:", repr(exc))
        traceback.print_exc()
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not apply corrections. Check the thread ID and "
                "outstanding mismatch fields."
            ),
        ) from exc

    return {"thread_id": thread_id, **_format_result(result)}
import traceback
#validatio review
@router.post("/validation-review/{thread_id}")
def approve_profile(thread_id: str, request: ValidationRequest):

    print(type(request.verified_fields))
    try:
        result = agent.invoke(
            Command(resume=request.verified_fields),
            config=_thread_config(thread_id),
        )
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not process validation review."
            ),
        ) from exc

    return {"thread_id": thread_id, **_format_result(result)}

##confirm router
@router.post("/confirm-profile/{thread_id}")
async def approve_profile(thread_id: str, request: ProfileApproval):
    try:
        result =agent.invoke(
            Command(resume={"approved": request.approved}),
            config=_thread_config(thread_id),
        )
        worker_profile = result["worker_profile"]

        # 3. Start Browser Agent
        # browser_result = await start_browser_agent(
        #     document_thread_id=thread_id,
        #     worker_profile=worker_profile
        # )
        # mantra_thread_id=browser_result["thread_id"]
        # print(mantra_thread_id)
    except Exception as exc:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not confirm profile. Check the thread ID and"
                "pending workflow stage."
            ),
        ) from exc

    return {"thread_id": thread_id, 
            # "mantra_thread_id":browser_result["thread_id"] if browser_result else None,
            # "portal_status":browser_result["portal_status"] if browser_result else "not_started",
             **_format_result(result)
           }
from app.models.user_model import document_workflow_thread
from app.core.database import db
# get result router
@router.post("/status/{thread_id}")
async def workflow_status(thread_id: str):
    snapshot =  agent.get_state(_thread_config(thread_id))

    if not snapshot.values and not snapshot.next:
        raise HTTPException(status_code=404, detail="Workflow thread not found.")
    existing_workflow = await db.document_threads.find_one({
            "thread_id": thread_id
        })
    
    if existing_workflow:
            raise HTTPException(
                status_code=409,
                detail="Thread-id already exist"
            )
    document_thread = document_workflow_thread(
        thread_id,
        snapshot.values,
        list(snapshot.next)
    )
    result = await db.document_threads.insert_one(document_thread)
    return {
        "message": "Workflow saved successfully",
        "thread_id": thread_id,

        "inserted_id": str(result.inserted_id),
    }
