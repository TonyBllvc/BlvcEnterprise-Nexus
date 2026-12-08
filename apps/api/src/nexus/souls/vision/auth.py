import hmac
from fastapi import Header, HTTPException
from nexus.core.config import get_settings


def require_vision_apply_operator(x_nexus_operator_secret: str | None = Header(default=None, alias="X-Nexus-Operator-Secret")) -> str:
    settings = get_settings()
    configured = settings.vision_operator_secret
    if not configured:
        raise HTTPException(status_code=503, detail={"code": "APPROVAL_REQUIRED", "message": "Canonical apply authorization is not configured"})
    if not x_nexus_operator_secret or not hmac.compare_digest(configured, x_nexus_operator_secret):
        raise HTTPException(status_code=401, detail={"code": "APPROVAL_REQUIRED", "message": "Valid local operator authorization is required"})
    return "local-operator"
