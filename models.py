from pydantic import BaseModel, Field
from typing import Dict, List, Optional

class User(BaseModel):
    id: str
    ref_code: str
    created_at: int
    
    username: str = "unknown"
    nickname: str = "Игрок"
    first_name: str | None = None
    
    coin: int = 100
    leaves: int = 0
    
    slots: List[Dict[str, str | int] | None] = Field(default_factory=lambda: [None] * 8)
    
    seeds: Dict[str, int] = Field(default_factory=dict)
    
    stats: Dict[str, float | str | None] = Field(default_factory=lambda: {
        "best_harvest": 0, "best_crop": None, "best_mutation": None, "best_weight": 0.0
    })
    
    upgrades: Dict[str, int] = Field(default_factory=lambda: {
        "genetics": 0, "selection": 0, "agronomy": 0, "land": 0
    })
    upgrade_cooldowns: Dict[str, int] = Field(default_factory=lambda: {
        "genetics": 0, "selection": 0, "agronomy": 0, "land": 0
    })
    
    remind_enabled: bool = True
    remind_next_at: int = 0
    remind_count: int = 0
    
    streak_days: int = 0
    streak_best: int = 0
    streak_last_claim: int = 0
    last_collection: int = 0
    
    referred_by: Optional[str] = None
    referral_count: int = 0
    vip_until: int = 0
    used_promos: List[str] = Field(default_factory=list)
    straw_hat: bool = False
    owned_titles: List[str] = Field(default_factory=list)
    active_title: str | None = None