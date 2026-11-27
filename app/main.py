from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from app.formatter import build_draft_reply, build_short_digest, to_hud_lines
from app.models import (
    ActionConfirmRequest,
    ActionConfirmResponse,
    GlanceBriefResponse,
    MarketAlertInput,
    TelegramMessageInput,
)

app = FastAPI(
    title="G2 Glance Copilot API",
    version="0.3.0",
    description="Backend en Python para lectura rapida y confirmacion de respuestas en Even G2.",
)

PENDING_ACTIONS: dict[str, dict[str, str]] = {}
WEB_INDEX = Path(__file__).resolve().parent.parent / "web" / "index.html"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "g2-glance-copilot"}


@app.get("/sim", response_class=FileResponse)
def simulator() -> FileResponse:
    return FileResponse(WEB_INDEX)


@app.post("/hud/telegram-brief", response_model=GlanceBriefResponse)
def telegram_brief(payload: TelegramMessageInput) -> GlanceBriefResponse:
    action_id = str(uuid4())[:8]
    digest = build_short_digest(payload.message)
    draft = build_draft_reply(payload.sender, payload.message, payload.voice_instruction)

    PENDING_ACTIONS[action_id] = {
        "chat_name": payload.chat_name,
        "sender": payload.sender,
        "draft": draft,
    }

    hud_text = f"{payload.chat_name} | {payload.sender}: {digest} -> Draft: {draft}"
    return GlanceBriefResponse(
        action_id=action_id,
        screen_title="G2 TELEGRAM BRIEF",
        lines=to_hud_lines(hud_text),
        draft_reply=draft,
        confirm_prompt="Tap / Ring: Send draft? (YES / NO)",
    )


@app.post("/hud/market-brief", response_model=GlanceBriefResponse)
def market_brief(payload: MarketAlertInput) -> GlanceBriefResponse:
    action_id = str(uuid4())[:8]
    sign = "+" if payload.change_pct >= 0 else ""
    draft = f"Log note on {payload.symbol} ({sign}{payload.change_pct}%)"

    PENDING_ACTIONS[action_id] = {
        "chat_name": payload.venue,
        "sender": payload.symbol,
        "draft": draft,
    }

    hud_text = f"[{payload.venue}] {payload.symbol} {sign}{payload.change_pct}% · {payload.note}"
    return GlanceBriefResponse(
        action_id=action_id,
        screen_title="G2 MARKET TESTNET",
        lines=to_hud_lines(hud_text),
        draft_reply=draft,
        confirm_prompt="Tap / Ring: Log alert ack? (YES / NO)",
    )


@app.post("/hud/confirm", response_model=ActionConfirmResponse)
def confirm_action(request: ActionConfirmRequest) -> ActionConfirmResponse:
    item = PENDING_ACTIONS.get(request.action_id)
    if not item:
        raise HTTPException(status_code=404, detail="Pending action not found")

    if not request.confirmed:
        PENDING_ACTIONS.pop(request.action_id, None)
        return ActionConfirmResponse(
            action_id=request.action_id,
            status="cancelled",
            final_reply=None,
            hud_lines=to_hud_lines(f"Cancelled reply to {item['sender']}."),
        )

    final_text = (
        request.custom_reply.strip()
        if request.custom_reply and request.custom_reply.strip()
        else item["draft"]
    )
    PENDING_ACTIONS.pop(request.action_id, None)

    return ActionConfirmResponse(
        action_id=request.action_id,
        status="queued_for_send",
        final_reply=final_text,
        hud_lines=to_hud_lines(f"Sent to {item['sender']}: {final_text}"),
    )
