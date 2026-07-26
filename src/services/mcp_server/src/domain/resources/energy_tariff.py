from __future__ import annotations


class EnergyTariffResource:
    async def get_current_tariff(self) -> dict:
        pass

    async def get_tariff_schedule(self, hours_ahead: int = 24) -> list[dict]:
        pass
