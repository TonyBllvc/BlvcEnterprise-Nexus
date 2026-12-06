from pydantic import BaseModel, Field


class NotificationAudioSettings(BaseModel):
    enabled: bool = False
    volume: int = Field(default=50, ge=0, le=100)
    asset: str | None = None


DEFAULT_NOTIFICATION_AUDIO_SETTINGS = {
    "complete": NotificationAudioSettings(asset="complete.wav"),
    "critical": NotificationAudioSettings(asset="critical.wav"),
    "error": NotificationAudioSettings(asset="error.wav"),
    "info": NotificationAudioSettings(asset="info.wav"),
    "pending": NotificationAudioSettings(asset="pending.wav"),
    "recovery": NotificationAudioSettings(asset="recovery.wav"),
    "success": NotificationAudioSettings(asset="success.wav"),
    "warning": NotificationAudioSettings(asset="warning.wav"),
}
