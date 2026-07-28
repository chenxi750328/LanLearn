from __future__ import annotations

import shutil
import subprocess

from es_app.errors import AppError


def to_wav_bytes(audio_bytes: bytes, filename_hint: str = "audio.webm") -> bytes:
    if not audio_bytes:
        raise AppError(
            "invalid_speech_request",
            "请上传音频文件",
            status_code=400,
        )
    # RIFF WAVE passthrough
    if len(audio_bytes) >= 12 and audio_bytes[:4] == b"RIFF" and audio_bytes[8:12] == b"WAVE":
        return audio_bytes

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise AppError(
            "speech_engine_unavailable",
            "发音评测不可用：未找到 ffmpeg",
            status_code=503,
        )
    hint = (filename_hint or "audio.webm").lower()
    try:
        proc = subprocess.run(
            [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                "pipe:0",
                "-f",
                "wav",
                "pipe:1",
            ],
            input=audio_bytes,
            capture_output=True,
            check=False,
            timeout=30,
        )
    except Exception as exc:  # noqa: BLE001
        raise AppError(
            "speech_engine_unavailable",
            "音频解码失败",
            status_code=503,
            details=str(exc),
        ) from exc
    if proc.returncode != 0 or not proc.stdout:
        err = (proc.stderr or b"").decode("utf-8", errors="replace")[:200]
        raise AppError(
            "speech_engine_unavailable",
            f"音频解码失败（{hint}）",
            status_code=503,
            details=err or None,
        )
    return proc.stdout
