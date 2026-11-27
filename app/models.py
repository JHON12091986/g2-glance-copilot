from pydantic import BaseModel, Field


class TelegramMessageInput(BaseModel):
    chat_name: str = Field(..., min_length=1, max_length=60, examples=["DevOps Perú"])
    sender: str = Field(..., min_length=1, max_length=60, examples=["Carlos"])
    message: str = Field(..., min_length=1, max_length=600)
    voice_instruction: str | None = Field(
        default=None,
        max_length=160,
        examples=["Tell him we are checking logs and ETA is 5 min"],
    )


class MarketAlertInput(BaseModel):
    venue: str = Field(..., min_length=1, max_length=50, examples=["Hyperliquid Testnet"])
    symbol: str = Field(..., min_length=1, max_length=30, examples=["ETH-PERP"])
    change_pct: float = Field(..., ge=-100.0, le=100.0, examples=[-2.4])
    note: str = Field(default="Testnet read-only alert", max_length=160)


class GlanceBriefResponse(BaseModel):
    action_id: str
    track: str
    screen_title: str
    lines: list[str]
    draft_reply: str
    confirm_prompt: str


class ActionConfirmRequest(BaseModel):
    action_id: str = Field(..., min_length=1)
    confirmed: bool
    custom_reply: str | None = Field(default=None, max_length=240)


class ActionConfirmResponse(BaseModel):
    action_id: str
    status: str
    final_reply: str | None
    hud_lines: list[str]


class ActionLogEntry(BaseModel):
    action_id: str
    track: str
    target: str
    status: str
    final_reply: str | None
