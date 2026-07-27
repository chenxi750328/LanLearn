from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, UploadFile

from es_app.errors import AppError
from es_app.speech.models import PronunciationResult
from es_app.speech.service import SpeechService

router = APIRouter(prefix="/speech", tags=["speech"])


def get_speech_service() -> SpeechService:
    raise RuntimeError("speech service not configured")


@router.post("/evaluate", response_model=PronunciationResult)
async def evaluate(
    word_id: int = Form(...),
    audio: UploadFile = File(...),
    svc: SpeechService = Depends(get_speech_service),
) -> PronunciationResult:
    data = await audio.read()
    if not data:
        raise AppError(
            "invalid_speech_request",
            "请上传音频文件",
            status_code=400,
        )
    return svc.evaluate(word_id=word_id, audio_bytes=data)
