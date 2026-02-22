"""e-Stat API client (総務省統計局).

API docs: https://www.e-stat.go.jp/api/api-info/e-stat-manual3-0
"""

import httpx

BASE_URL = "https://api.e-stat.go.jp/rest/3.0/app"
TIMEOUT = 30.0


async def search_statistics(
    app_id: str,
    keyword: str,
    survey_year: str | None = None,
    limit: int = 10,
) -> list[dict]:
    """Search statistical tables by keyword."""
    params: dict[str, str | int] = {
        "appId": app_id,
        "searchWord": keyword,
        "limit": limit,
        "lang": "J",
    }
    if survey_year:
        params["surveyYears"] = survey_year

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{BASE_URL}/json/getStatsList",
            params=params,
        )
        resp.raise_for_status()
        data = resp.json()

    result = data.get("GET_STATS_LIST", {}).get("DATALIST_INF", {})
    tables = result.get("TABLE_INF", [])
    if isinstance(tables, dict):
        tables = [tables]

    return [
        {
            "table_id": t.get("@id"),
            "stat_name": _extract_text(t.get("STAT_NAME")),
            "title": _extract_text(t.get("TITLE")),
            "survey_date": t.get("SURVEY_DATE"),
            "overall_total_number": t.get("OVERALL_TOTAL_NUMBER"),
        }
        for t in tables
    ]


async def get_statistics_data(
    app_id: str,
    table_id: str,
    limit: int = 100,
) -> dict:
    """Get actual statistical data for a table."""
    params: dict[str, str | int] = {
        "appId": app_id,
        "statsDataId": table_id,
        "limit": limit,
        "lang": "J",
    }

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{BASE_URL}/json/getStatsData",
            params=params,
        )
        resp.raise_for_status()
        data = resp.json()

    stat_data = data.get("GET_STATS_DATA", {}).get("STATISTICAL_DATA", {})
    table_info = stat_data.get("TABLE_INF", {})
    values = stat_data.get("DATA_INF", {}).get("VALUE", [])

    return {
        "table_info": {
            "stat_name": _extract_text(table_info.get("STAT_NAME")),
            "title": _extract_text(table_info.get("TITLE")),
        },
        "total_count": len(values),
        "data": values[:limit],
    }


def _extract_text(obj: dict | str | None) -> str:
    """Extract text from e-Stat's nested {"$": "text"} format."""
    if obj is None:
        return ""
    if isinstance(obj, str):
        return obj
    return obj.get("$", str(obj))
