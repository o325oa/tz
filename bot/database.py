import asyncpg
from datetime import date
from .intents import IntentType

class Database:
    def __init__(self, dsn: str):
        self.dsn = dsn

    async def execute_query(self, sql: str, params: tuple):
        conn = await asyncpg.connect(self.dsn)
        try:
            result = await conn.fetchval(sql, *params)
            return int(result) if result is not None else 0
        finally:
            await conn.close()

    async def process_intent(self, intent_data: dict) -> int:
        intent_type = intent_data['intent_type']
        creator_id = intent_data.get('creator_id')
        date_filter = intent_data.get('date_filter') or {}
        date_from = date_filter.get('date_from')
        date_to = date_filter.get('date_to')
        threshold = intent_data.get('threshold')

        # строки вместо date, если нужно
        if date_from and not isinstance(date_from, str):
            date_from = date_from.strftime('%Y-%m-%d')
        if date_to and not isinstance(date_to, str):
            date_to = date_to.strftime('%Y-%m-%d')

        if intent_type == IntentType.COUNT_TOTAL_VIDEOS:
            return await self.execute_query("SELECT COUNT(*) FROM videos", ())

        if intent_type == IntentType.COUNT_VIDEOS_BY_CREATOR_DATE:
            return await self.execute_query("""
                SELECT COUNT(*)
                FROM videos
                WHERE creator_id = $1
                  AND video_created_at::date BETWEEN $2 AND $3
            """, (creator_id, date_from, date_to))

        if intent_type == IntentType.COUNT_VIDEOS_VIEWS_GT:
            params = [threshold]
            where_clause = "WHERE views_count > $1"
            if date_from and date_to:
                params.extend([date_from, date_to])
                where_clause += " AND video_created_at::date BETWEEN $2 AND $3"
            elif date_from:
                params.append(date_from)
                where_clause += " AND video_created_at::date >= $2"
            elif date_to:
                params.append(date_to)
                where_clause += " AND video_created_at::date <= $2"

            sql = f"SELECT COUNT(*) FROM videos {where_clause}"
            return await self.execute_query(sql, tuple(params))

        if intent_type == IntentType.SUM_DELTA_VIEWS_DATE:
            return await self.execute_query("""
                SELECT COALESCE(SUM(delta_views_count), 0)
                FROM video_snapshots
                WHERE created_at::date = $1
            """, (date_from,))

        if intent_type == IntentType.COUNT_VIDEOS_NEW_VIEWS_DATE:
            return await self.execute_query("""
                SELECT COUNT(DISTINCT video_id)
                FROM video_snapshots
                WHERE created_at::date = $1
                  AND delta_views_count > 0
            """, (date_from,))

        raise ValueError(f"Неизвестный тип интента: {intent_type}")
