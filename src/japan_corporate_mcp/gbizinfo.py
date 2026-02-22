"""gBizINFO API client (経済産業省).

API docs: https://info.gbiz.go.jp/hojin/swagger-ui.html
"""

import httpx

BASE_URL = "https://info.gbiz.go.jp/hojin/v1"
TIMEOUT = 30.0


def _headers(token: str) -> dict[str, str]:
    return {"X-hojinInfo-api-token": token, "Accept": "application/json"}


async def search_companies(
    token: str,
    name: str,
    prefecture: str | None = None,
    page: int = 1,
) -> dict:
    """Search companies by name."""
    params: dict[str, str | int] = {"name": name, "page": page}
    if prefecture:
        params["prefecture"] = prefecture

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{BASE_URL}/hojin",
            headers=_headers(token),
            params=params,
        )
        resp.raise_for_status()
        return resp.json()


async def get_company_info(token: str, corporate_number: str) -> dict:
    """Get basic company information."""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{BASE_URL}/hojin/{corporate_number}",
            headers=_headers(token),
        )
        resp.raise_for_status()
        return resp.json()


async def get_company_finance(token: str, corporate_number: str) -> dict:
    """Get company financial information."""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{BASE_URL}/hojin/{corporate_number}/finance",
            headers=_headers(token),
        )
        resp.raise_for_status()
        return resp.json()


async def get_company_patents(token: str, corporate_number: str) -> dict:
    """Get company patent information."""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{BASE_URL}/hojin/{corporate_number}/patent",
            headers=_headers(token),
        )
        resp.raise_for_status()
        return resp.json()


async def get_company_subsidies(token: str, corporate_number: str) -> dict:
    """Get company subsidy/grant information."""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{BASE_URL}/hojin/{corporate_number}/subsidy",
            headers=_headers(token),
        )
        resp.raise_for_status()
        return resp.json()


async def get_company_procurement(token: str, corporate_number: str) -> dict:
    """Get company government procurement records."""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.get(
            f"{BASE_URL}/hojin/{corporate_number}/procurement",
            headers=_headers(token),
        )
        resp.raise_for_status()
        return resp.json()
