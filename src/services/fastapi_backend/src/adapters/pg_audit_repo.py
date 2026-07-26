"""PostgreSQL/TimescaleDB implementation of IAuditRepository."""
from __future__ import annotations

import json
from typing import Any

import asyncpg

from shared.ports.audit_repo import IAuditRepository
from shared.domain.exceptions import DatabaseConnectionError
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class PostgresAuditRepository(IAuditRepository):
    """TimescaleDB-backed repository for audit trails and control cycle logs."""

    def __init__(self, db_pool: asyncpg.Pool) -> None:
        self._db_pool = db_pool

    async def log_control_cycle(self, cycle_id: str, phase: str, data: dict[str, Any]) -> None:
        """Persist a control cycle phase execution audit record."""
        query = """
            INSERT INTO control_cycle_audit (cycle_id, phase, data, created_at)
            VALUES ($1, $2, $3::jsonb, NOW())
        """
        try:
            async with self._db_pool.acquire() as conn:
                await conn.execute(query, cycle_id, phase, json.dumps(data))
        except Exception as err:
            logger.error("pg_audit_log_cycle_failed cycle=%s error=%s", cycle_id, str(err))
            raise DatabaseConnectionError(
                message=f"Failed to log control cycle audit to database: {err}",
                error_code="DATABASE_WRITE_ERROR",
            ) from err

    async def log_actuation(self, plan_id: str, commands: list[dict[str, Any]], origin: str, outcome: str) -> None:
        """Persist an actuation dispatch audit record."""
        query = """
            INSERT INTO actuation_audit (plan_id, commands, origin, outcome, created_at)
            VALUES ($1, $2::jsonb, $3, $4, NOW())
        """
        try:
            async with self._db_pool.acquire() as conn:
                await conn.execute(query, plan_id, json.dumps(commands), origin, outcome)
        except Exception as err:
            logger.error("pg_audit_log_actuation_failed plan=%s error=%s", plan_id, str(err))
            raise DatabaseConnectionError(
                message=f"Failed to log actuation audit to database: {err}",
                error_code="DATABASE_WRITE_ERROR",
            ) from err

    async def get_audit_trail(self, cycle_id: str) -> list[dict[str, Any]]:
        """Retrieve complete audit trail for a specific control cycle."""
        query = """
            SELECT id, cycle_id, phase, data, created_at
            FROM control_cycle_audit
            WHERE cycle_id = $1
            ORDER BY created_at ASC
        """
        try:
            async with self._db_pool.acquire() as conn:
                rows = await conn.fetch(query, cycle_id)
                return [
                    {
                        "id": row["id"],
                        "cycle_id": row["cycle_id"],
                        "phase": row["phase"],
                        "data": json.loads(row["data"]) if isinstance(row["data"], str) else row["data"],
                        "created_at": row["created_at"].isoformat(),
                    }
                    for row in rows
                ]
        except Exception as err:
            logger.error("pg_audit_get_trail_failed cycle=%s error=%s", cycle_id, str(err))
            raise DatabaseConnectionError(
                message=f"Failed to query audit trail from database: {err}",
                error_code="DATABASE_QUERY_ERROR",
            ) from err


__all__ = ["PostgresAuditRepository"]
