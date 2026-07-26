from __future__ import annotations

from typing import Dict


class ServiceStatusIndicator:
    def render(self, services: Dict[str, bool]) -> None:
        pass


def render_status(services: Dict[str, bool]) -> None:
        pass


__all__ = ["ServiceStatusIndicator", "render_status"]
