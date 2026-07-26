from __future__ import annotations

from typing import Any

from domain.comfort_evaluator import IComfortEvaluator
from domain.equipment_guard import IEquipmentGuard
from domain.ramp_limiter import IRampLimiter


class EvaluatePlanUseCase:
    def __init__(
        self,
        comfort_evaluator: IComfortEvaluator,
        equipment_guard: IEquipmentGuard,
        ramp_limiter: IRampLimiter,
        twin_service: Any,
        cache: Any,
    ) -> None:
        self.comfort_evaluator = comfort_evaluator
        self.equipment_guard = equipment_guard
        self.ramp_limiter = ramp_limiter
        self.twin_service = twin_service
        self.cache = cache

    async def execute(self, plan: Any) -> Any:
        pass
