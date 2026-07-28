from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    data_dir: Path = Field(
        default_factory=lambda: Path.home() / ".es_app",
        validation_alias="ES_DATA_DIR",
    )
    ollama_host: str = Field(
        default="http://127.0.0.1:11434",
        validation_alias="OLLAMA_HOST",
    )
    speech_timeout_sec: float = Field(
        default=30.0,
        validation_alias="SPEECH_TIMEOUT_SEC",
    )
    speech_fake: bool = Field(
        default=False,
        validation_alias="ES_SPEECH_FAKE",
    )
    speech_engine: str = Field(
        default="auto",
        validation_alias="SPEECH_ENGINE",
    )
    whisper_model: str = Field(
        default="large-v3",
        validation_alias="WHISPER_MODEL",
    )
    whisper_device: str = Field(
        default="cuda",
        validation_alias="WHISPER_DEVICE",
    )
    speech_azure_speech_key: str | None = Field(
        default=None,
        validation_alias="SPEECH_AZURE_SPEECH_KEY",
    )
    bind_host: str = Field(default="127.0.0.1", validation_alias="ES_BIND")


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    s.data_dir.mkdir(parents=True, exist_ok=True)
    return s
