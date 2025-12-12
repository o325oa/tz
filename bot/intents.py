from pydantic import BaseModel
from typing import Optional, Tuple
from datetime import date
from enum import Enum
import re
import dateparser


class IntentType(str, Enum):
    COUNT_TOTAL_VIDEOS = "count_total_videos"
    COUNT_VIDEOS_BY_CREATOR_DATE = "count_videos_by_creator_date"
    COUNT_VIDEOS_VIEWS_GT = "count_videos_views_gt"
    SUM_DELTA_VIEWS_DATE = "sum_delta_views_date"
    COUNT_VIDEOS_NEW_VIEWS_DATE = "count_videos_new_views_date"


class DateFilter(BaseModel):
    date_from: Optional[date] = None
    date_to: Optional[date] = None


class Intent(BaseModel):
    intent_type: IntentType
    creator_id: Optional[str] = None    # строка, как в JSON
    date_filter: Optional[DateFilter] = None
    threshold: Optional[int] = None


MONTH_PATTERN = (
    r'(?:январ[яь]|феврал[яь]|март[а]?|апрел[яь]|ма[яй]|июн[яь]|июл[яь]|'
    r'август[а]?|сентябр[яь]|октябр[яь]|ноябр[яь]|декабр[яь])'
)


def _parse_dates(q: str) -> Tuple[Optional[date], Optional[date]]:
    q = q.lower()

    # Диапазон: "с 1 по 5 ноября 2025"
    rng = re.search(
        rf'с\s+(\d{{1,2}})\s+по\s+(\d{{1,2}})\s+({MONTH_PATTERN})\s+(\d{{4}})',
        q,
    )
    if rng:
        d1, d2, month_str, year = rng.groups()
        t1 = f"{d1} {month_str} {year}"
        t2 = f"{d2} {month_str} {year}"
        p1 = dateparser.parse(t1, languages=["ru"])
        p2 = dateparser.parse(t2, languages=["ru"])
        return (p1.date() if p1 else None, p2.date() if p2 else None)

    # Одиночная дата: "28 ноября 2025"
    single = re.search(rf'(\d{{1,2}}\s+{MONTH_PATTERN}\s+\d{{4}})', q)
    if single:
        p = dateparser.parse(single.group(1), languages=["ru"])
        if p:
            return p.date(), p.date()

    return None, None


def parse_intent(query: str) -> Intent:
    q = query.strip()
    low = q.lower().replace("?", "").replace("!", "").replace(".", "")

    # 1. Сколько всего видео есть в системе?
    if "сколько" in low and "видео" in low and "всего" in low:
        return Intent(intent_type=IntentType.COUNT_TOTAL_VIDEOS)

    # Даты сразу
    date_from, date_to = _parse_dates(low)

    # 2. Сколько видео у креатора с id ... вышло с 1 ноября 2025 по 5 ноября 2025 включительно?
    if "сколько" in low and "видео" in low and "креатор" in low:
        # ловим:
        # - "креатора с id 2dade264da8a4bf4bd9cf3bd025678e7"
        # - "креатора 2dade264da8a4bf4bd9cf3bd025678e7"
        creator_match = re.search(
            r'креатор[а-я]*\s*(?:с\s*id|id)?\s*[:=]?\s*([a-z0-9-]{6,})',
            low,
        )
        creator_id = creator_match.group(1) if creator_match else None

        return Intent(
            intent_type=IntentType.COUNT_VIDEOS_BY_CREATOR_DATE,
            creator_id=creator_id,
            date_filter=DateFilter(date_from=date_from, date_to=date_to),
        )

    # 3. Сколько видео набрало больше 100 000 просмотров за всё время?
    if "сколько" in low and "видео" in low and "просмотр" in low:
        # ищем "больше 100 000" / "более 50000"
        num_match = re.search(
            r'(?:больше|более|выше)\s+([\d\s\u00A0]+)',
            low,
        )
        if num_match:
            num_str = re.sub(r'[\s\u00A0]', "", num_match.group(1))
            if num_str.isdigit():
                threshold = int(num_str)
                return Intent(
                    intent_type=IntentType.COUNT_VIDEOS_VIEWS_GT,
                    threshold=threshold,
                )

        # fallback: любое число в запросе
        for word in low.split():
            digits = "".join(ch for ch in word if ch.isdigit())
            if digits:
                threshold = int(digits)
                return Intent(
                    intent_type=IntentType.COUNT_VIDEOS_VIEWS_GT,
                    threshold=threshold,
                )

        # если вообще нет числа – просто интент без порога
        return Intent(
            intent_type=IntentType.COUNT_VIDEOS_VIEWS_GT,
            threshold=None,
        )

    # 4. На сколько просмотров в сумме выросли все видео 28 ноября 2025?
    if "выросл" in low and "просмотр" in low and date_from:
        return Intent(
            intent_type=IntentType.SUM_DELTA_VIEWS_DATE,
            date_filter=DateFilter(date_from=date_from, date_to=date_from),
        )

    # 5. Сколько разных видео получали новые просмотры 27 ноября 2025?
    if (
        "новые просмотры" in low
        and "сколько" in low
        and "видео" in low
        and date_from
    ):
        return Intent(
            intent_type=IntentType.COUNT_VIDEOS_NEW_VIEWS_DATE,
            date_filter=DateFilter(date_from=date_from, date_to=date_from),
        )

    # Подсказка по формату
    examples = [
        "• Сколько всего видео есть в системе?",
        "• Сколько видео у креатора с id ... вышло с 1 ноября 2025 по 5 ноября 2025 включительно?",
        "• Сколько видео набрало больше 100 000 просмотров за всё время?",
        "• На сколько просмотров в сумме выросли все видео 28 ноября 2025?",
        "• Сколько разных видео получали новые просмотры 27 ноября 2025?",
    ]
    raise ValueError(f"Не понял запрос: {query}\n\nПримеры:\n" + "\n".join(examples))
A