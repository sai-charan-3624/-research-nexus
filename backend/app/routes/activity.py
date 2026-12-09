from fastapi import APIRouter, HTTPException, status

from app.schemas import ActivityHeartbeatRequest, LiveActivityStatsResponse
from app.services.activity_service import (
    ActivityValidationError,
    get_live_activity_stats,
    record_visitor_heartbeat,
)

router = APIRouter(prefix='/api/activity', tags=['Live Activity'])


@router.post(
    '/heartbeat',
    response_model=LiveActivityStatsResponse,
    summary='Record anonymous visitor heartbeat',
)
def handle_visitor_heartbeat(payload: ActivityHeartbeatRequest):
    try:
        return record_visitor_heartbeat(payload.visitor_id)
    except ActivityValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get(
    '/stats',
    response_model=LiveActivityStatsResponse,
    summary='Retrieve anonymous aggregate live visitor counts',
)
def handle_live_activity_stats():
    return get_live_activity_stats()
