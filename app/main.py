from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.database import get_connection, init_db
from app.schemas import (
    AuditResponse,
    EventCreate,
    EventResponse,
    UserStateResponse,
)
from app.services.ingestion import (
    DuplicateEventError,
    ingest_event,
)


app = FastAPI(
    title="CP Analytics",
    version="1.0.0",
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Invalid event data",
            "errors": exc.errors(),
        },
    )

@app.on_event("startup")
def startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post(
    "/events",
    response_model=EventResponse,
    status_code=200,
)
def create_event(event: EventCreate):

    try:
        ingest_event(event)

    except DuplicateEventError:
        raise HTTPException(
            status_code=409,
            detail="Duplicate event_id",
        )

    return {
        "status": "accepted",
        "event_id": event.event_id,
    }


@app.get(
    "/users/{user_id}/topics/{topic}/state",
    response_model=UserStateResponse,
)
def user_state(
    user_id: str,
    topic: str,
):

    with get_connection() as conn:

        from app.services.reconstruction import get_user_state

        return get_user_state(
            conn,
            user_id,
            topic,
        )


@app.get(
    "/users/{user_id}/topics/{topic}/audit",
    response_model=list[AuditResponse],
)
def audit_log(
    user_id: str,
    topic: str,
):

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT
                audit_id,
                event_id,
                user_id,
                topic,
                timestamp,
                old_skill_score,
                new_skill_score,
                reason_for_change,
                created_at
            FROM audit_log
            WHERE user_id = ?
            AND topic = ?
            ORDER BY timestamp, audit_id
            """,
            (user_id, topic),
        ).fetchall()

        return [dict(row) for row in rows]
    
    