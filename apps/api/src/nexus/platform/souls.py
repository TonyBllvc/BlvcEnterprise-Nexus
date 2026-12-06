from typing import Literal

from pydantic import BaseModel


SoulStatus = Literal["active", "coming_soon", "reserved"]


class SoulManifest(BaseModel):
    id: str
    name: str
    status: SoulStatus
    engine: str | None = None
    domain: str


SOUL_REGISTRY: tuple[SoulManifest, ...] = (
    SoulManifest(id="blvc-trader", name="BLVCTrader", status="coming_soon", domain="Stock-exchange trading"),
    SoulManifest(id="blvc-vision", name="BLVCVision", status="active", engine="CourtVision", domain="Basketball analytics"),
    SoulManifest(id="blvc-scope", name="BLVCScope", status="coming_soon", domain="Future football analytics"),
    SoulManifest(id="soul-04", name="Soul 04", status="reserved", domain="Reserved"),
    SoulManifest(id="soul-05", name="Soul 05", status="reserved", domain="Reserved"),
)
