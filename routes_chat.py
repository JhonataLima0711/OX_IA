"""Endpoint de chat público, sem cadastro, login ou persistência de conversas."""
from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator
import assistant, config

router=APIRouter(prefix="/api", tags=["chat"])
class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=config.MAX_MESSAGE_CHARS)
    history: list[dict] = Field(default_factory=list, max_length=16)
    @field_validator("message")
    @classmethod
    def not_blank(cls, value):
        if not value.strip(): raise ValueError("mensagem vazia")
        return value.strip()

@router.post("/chat")
def chat(data: ChatIn):
    result=assistant.answer(data.message, data.history)
    return {"reply":result.reply,"source":result.source,"safety":result.safety}
