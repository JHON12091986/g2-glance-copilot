def to_hud_lines(text: str, max_lines: int = 5, max_chars: int = 42) -> list[str]:
    """Formatea texto a lineas breves para visor monocromatico 576x288."""
    cleaned = " ".join(text.split())
    if not cleaned:
        return []

    words = cleaned.split(" ")
    lines: list[str] = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
                if len(lines) >= max_lines:
                    return lines
            current = word[:max_chars]
            if len(lines) >= max_lines - 1 and len(words) > 1:
                lines.append(current)
                return lines

    if current and len(lines) < max_lines:
        lines.append(current)

    return lines[:max_lines]


def build_short_digest(message: str, max_words: int = 14) -> str:
    """Genera un resumen corto de un vistazo sin relleno."""
    words = " ".join(message.split()).split(" ")
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words]) + "..."


def build_draft_reply(sender: str, message: str, voice_instruction: str | None = None) -> str:
    """Construye un borrador rapido listo para confirmar con un toque o voz."""
    if voice_instruction and voice_instruction.strip():
        return " ".join(voice_instruction.split())[:120]

    lowered = message.lower()
    if any(k in lowered for k in ("error", "down", "alert", "latency", "fail", "caido")):
        return f"Got it {sender}, checking now and sending status in 5m."
    if any(k in lowered for k in ("price", "trade", "alert", "signal", "order")):
        return f"Noted {sender}, reviewing levels before any action."
    return f"Received {sender}, will follow up shortly."
