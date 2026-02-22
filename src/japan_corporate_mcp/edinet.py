"""EDINET API client (金融庁).

API docs: https://disclosure2dl.edinet-fsa.go.jp/guide/static/disclosure/WZEK0110.html
"""

from datetime import date, timedelta

import httpx

BASE_URL = "https://api.edinet-fsa.go.jp/api/v2"
TIMEOUT = 30.0


async def search_reports(
    subscription_key: str,
    company_name: str,
    doc_type: str | None = None,
    days_back: int = 30,
) -> list[dict]:
    """Search EDINET filings by company name.

    Args:
        subscription_key: EDINET API subscription key.
        company_name: Company name to search for.
        doc_type: Filter by document type code (e.g. "120" for 有価証券報告書).
        days_back: Number of days to look back (max 90).
    """
    results: list[dict] = []
    today = date.today()
    days_back = min(days_back, 90)

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        # EDINET requires querying one day at a time
        for i in range(days_back):
            target_date = today - timedelta(days=i)
            params = {
                "date": target_date.isoformat(),
                "type": 2,  # 2 = メタデータ + 書類一覧
                "Subscription-Key": subscription_key,
            }
            resp = await client.get(
                f"{BASE_URL}/documents.json",
                params=params,
            )
            if resp.status_code != 200:
                continue

            data = resp.json()
            documents = data.get("results", [])

            for doc in documents:
                filer_name = doc.get("filerName", "")
                if company_name.lower() not in filer_name.lower():
                    continue
                if doc_type and doc.get("docTypeCode") != doc_type:
                    continue
                results.append({
                    "doc_id": doc.get("docID"),
                    "filer_name": filer_name,
                    "doc_description": doc.get("docDescription"),
                    "doc_type_code": doc.get("docTypeCode"),
                    "submit_date": doc.get("submitDateTime"),
                    "period_start": doc.get("periodStart"),
                    "period_end": doc.get("periodEnd"),
                })

            if len(results) >= 20:
                break

    return results
