import uuid
from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException

from api.models import RunRequest, RunStatus

router = APIRouter(prefix="/api/v1/orchestrate", tags=["Orchestration"])

# In-memory run store — replace with Redis or Supabase for multi-worker deployments
_runs: dict[str, dict[str, Any]] = {}


async def _execute_run(run_id: str, initial_state: dict[str, Any]) -> None:
    _runs[run_id]["status"] = "running"
    try:
        from main import build_graph
        graph = build_graph()
        result = await graph.ainvoke(initial_state)
        _runs[run_id].update({
            "status": "completed",
            "phase": result.get("phase", "done"),
            "result": {
                "fund_config": result.get("fund_config", {}),
                "startups_count": len(result.get("startups", [])),
                "scored_count": len(result.get("scored_startups", [])),
                "pipeline_count": len(result.get("pipeline", [])),
                "demo_day_complete": result.get("demo_day_complete", False),
                "phase": result.get("phase", "done"),
            },
        })
    except Exception as exc:
        _runs[run_id].update({"status": "failed", "error": str(exc)})


@router.post("", response_model=RunStatus, status_code=202,
             summary="Start a full orchestration run",
             description="Kicks off the complete 4-phase LangGraph pipeline in the background. "
                         "Returns a run_id to poll for status.")
async def start_orchestration(req: RunRequest, background_tasks: BackgroundTasks):
    run_id = str(uuid.uuid4())
    initial_state = {
        "fund_config": req.fund_config.model_dump(),
        "user_role": req.user_role,
        "startups": [],
        "scored_startups": [],
        "pipeline": [],
        "phase": "onboarding",
        "demo_day_complete": req.demo_day_complete,
        "messages": [],
    }
    _runs[run_id] = {"status": "pending", "phase": "onboarding", "result": None, "error": None}
    background_tasks.add_task(_execute_run, run_id, initial_state)
    return RunStatus(run_id=run_id, status="pending", phase="onboarding")


@router.get("", response_model=list[RunStatus],
            summary="List all orchestration runs")
async def list_runs():
    return [RunStatus(run_id=rid, **data) for rid, data in _runs.items()]


@router.get("/{run_id}", response_model=RunStatus,
            summary="Get status of a specific run")
async def get_run_status(run_id: str):
    run = _runs.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
    return RunStatus(run_id=run_id, **run)


@router.delete("/{run_id}", status_code=204,
               summary="Remove a run record")
async def delete_run(run_id: str):
    if run_id not in _runs:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
    if _runs[run_id]["status"] == "running":
        raise HTTPException(status_code=409, detail="Cannot delete a run that is still running")
    del _runs[run_id]
