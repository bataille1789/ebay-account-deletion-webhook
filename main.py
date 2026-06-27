import hashlib
import os
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse

app = FastAPI(
    title="eBay Marketplace Account Deletion Webhook",
    version="1.0.0",
)

VERIFICATION_TOKEN = os.getenv("EBAY_VERIFICATION_TOKEN", "")
PUBLIC_ENDPOINT = os.getenv("EBAY_DELETION_ENDPOINT", "")


@app.get("/")
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "ebay-account-deletion-webhook",
    }


@app.get("/webhooks/ebay/account-deletion")
async def verify_endpoint(
    challenge_code: str = Query(..., min_length=1),
) -> JSONResponse:
    """
    eBay endpoint ownership challenge.

    SHA-256 input order must be:
    challengeCode + verificationToken + endpoint
    """
    if not VERIFICATION_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="EBAY_VERIFICATION_TOKEN is not configured",
        )

    if not PUBLIC_ENDPOINT:
        raise HTTPException(
            status_code=500,
            detail="EBAY_DELETION_ENDPOINT is not configured",
        )

    source = challenge_code + VERIFICATION_TOKEN + PUBLIC_ENDPOINT
    challenge_response = hashlib.sha256(source.encode("utf-8")).hexdigest()

    return JSONResponse(
        status_code=200,
        content={"challengeResponse": challenge_response},
    )


@app.post("/webhooks/ebay/account-deletion", status_code=204)
async def receive_deletion_notification(request: Request) -> Response:
    """
    Receives eBay Marketplace Account Deletion notifications.

    This starter acknowledges the event and writes minimal metadata to
    Vercel runtime logs. Connect a durable database or queue before using
    it as a full production deletion-processing system.
    """
    try:
        payload: dict[str, Any] = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid JSON") from exc

    metadata = payload.get("metadata") or {}
    notification = payload.get("notification") or {}
    data = notification.get("data") or {}

    if metadata.get("topic") not in (None, "MARKETPLACE_ACCOUNT_DELETION"):
        raise HTTPException(status_code=400, detail="Unexpected topic")

    # Do not print the complete payload because it can contain user identifiers.
    print(
        {
            "event": "ebay_account_deletion_received",
            "notification_id": notification.get("notificationId"),
            "user_id": data.get("userId"),
            "publish_attempt_count": notification.get("publishAttemptCount"),
            "has_signature": bool(request.headers.get("x-ebay-signature")),
        }
    )

    return Response(status_code=204)
