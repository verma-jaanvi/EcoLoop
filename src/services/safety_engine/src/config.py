from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class SafetySettings(BaseSettings):
    service_name: str = 'safety-engine'
    log_level: str = 'INFO'
    host: str = '0.0.0.0'
    port: int = 8003
    redis_url: str
    twin_service_url: str = 'http://digital-twin:8080'
    backend_url: str = 'http://fastapi-backend:8000'
    
    min_temp_c: float = 21.0
    max_temp_c: float = 25.0
    max_humidity_pct: float = 60.0
    max_co2_ppm: float = 1000.0
    
    min_chw_temp_c: float = 4.5
    max_hw_temp_c: float = 82.0
    min_supply_air_temp_c: float = 12.0
    
    max_zone_delta_per_cycle: float = 0.5
    max_equipment_delta_per_cycle: float = 2.0
    
    risk_score_threshold: float = 0.3
    
    pid_kp: float = 1.0
    pid_ki: float = 0.1
    pid_kd: float = 0.05
    
    max_cumulative_daily_change: float = 4.0

    model_config = SettingsConfigDict(env_prefix='SAFETY_')
