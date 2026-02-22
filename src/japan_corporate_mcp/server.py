"""Japan Corporate MCP Server.

Provides tools to search and retrieve Japanese corporate data from
government APIs (gBizINFO, EDINET, e-Stat).
"""

import json
import os

from mcp.server.fastmcp import FastMCP

from . import gbizinfo, edinet, estat

mcp = FastMCP(
    "japan-corporate-mcp",
    instructions="Japanese corporate data: search companies, financials, patents, subsidies, and government statistics",
)


def _get_env(key: str) -> str:
    """Get required environment variable or return helpful error."""
    value = os.environ.get(key, "")
    if not value:
        raise ValueError(
            f"Environment variable {key} is not set. "
            f"Please set it in your MCP server configuration."
        )
    return value


def _format_result(data: dict | list) -> str:
    """Format API result as readable JSON string."""
    return json.dumps(data, ensure_ascii=False, indent=2)


# ── gBizINFO Tools ──────────────────────────────────────────────


@mcp.tool()
async def search_company(name: str, prefecture: str | None = None) -> str:
    """Search Japanese companies by name.

    Args:
        name: Company name to search for (Japanese or English).
        prefecture: Optional prefecture filter (e.g. "東京都", "大阪府").

    Returns:
        List of matching companies with corporate numbers and basic info.
    """
    try:
        token = _get_env("GBIZINFO_API_TOKEN")
        result = await gbizinfo.search_companies(token, name, prefecture)
    except Exception as e:
        return f"Error searching companies: {e}"

    corporations = result.get("hojin-infos", [])
    if not corporations:
        return f"No companies found for '{name}'."

    items = []
    for corp in corporations[:20]:
        items.append({
            "corporate_number": corp.get("corporate_number"),
            "name": corp.get("name"),
            "location": corp.get("location"),
            "status": corp.get("status"),
            "update_date": corp.get("update_date"),
        })

    return _format_result({
        "total": result.get("totalCount", len(items)),
        "companies": items,
    })


@mcp.tool()
async def get_company_info(corporate_number: str) -> str:
    """Get detailed company information by corporate number (法人番号).

    Args:
        corporate_number: 13-digit corporate number (法人番号).

    Returns:
        Company details: address, representative, capital, employees, etc.
    """
    try:
        token = _get_env("GBIZINFO_API_TOKEN")
        result = await gbizinfo.get_company_info(token, corporate_number)
    except Exception as e:
        return f"Error fetching company info: {e}"

    infos = result.get("hojin-infos", [])
    if not infos:
        return f"No company found for corporate number '{corporate_number}'."

    corp = infos[0]
    return _format_result({
        "corporate_number": corp.get("corporate_number"),
        "name": corp.get("name"),
        "name_en": corp.get("name_en"),
        "location": corp.get("location"),
        "representative_name": corp.get("representative_name"),
        "capital_stock": corp.get("capital_stock"),
        "employee_number": corp.get("employee_number"),
        "company_url": corp.get("company_url"),
        "date_of_establishment": corp.get("date_of_establishment"),
        "business_summary": corp.get("business_summary"),
        "business_items": corp.get("business_items"),
        "status": corp.get("status"),
        "update_date": corp.get("update_date"),
    })


@mcp.tool()
async def get_company_finance(corporate_number: str) -> str:
    """Get company financial information.

    Args:
        corporate_number: 13-digit corporate number (法人番号).

    Returns:
        Financial data: revenue, profit, fiscal year, etc.
    """
    try:
        token = _get_env("GBIZINFO_API_TOKEN")
        result = await gbizinfo.get_company_finance(token, corporate_number)
    except Exception as e:
        return f"Error fetching financial data: {e}"

    infos = result.get("hojin-infos", [])
    if not infos:
        return f"No financial data found for '{corporate_number}'."

    corp = infos[0]
    finance_list = corp.get("finance", [])
    if not finance_list:
        return f"No financial records available for '{corporate_number}'."

    records = []
    for f in finance_list:
        records.append({
            "fiscal_year_cover_page": f.get("fiscal_year_cover_page"),
            "net_sales": f.get("net_sales"),
            "operating_revenue": f.get("operating_revenue"),
            "ordinary_income": f.get("ordinary_income"),
            "net_income": f.get("net_income"),
            "total_assets": f.get("total_assets"),
            "net_assets": f.get("net_assets"),
            "capital_stock": f.get("capital_stock"),
            "number_of_employees": f.get("number_of_employees"),
        })

    return _format_result({
        "corporate_number": corporate_number,
        "name": corp.get("name"),
        "finance": records,
    })


@mcp.tool()
async def get_company_patents(corporate_number: str) -> str:
    """Get company patent information.

    Args:
        corporate_number: 13-digit corporate number (法人番号).

    Returns:
        List of patents held by the company.
    """
    try:
        token = _get_env("GBIZINFO_API_TOKEN")
        result = await gbizinfo.get_company_patents(token, corporate_number)
    except Exception as e:
        return f"Error fetching patent data: {e}"

    infos = result.get("hojin-infos", [])
    if not infos:
        return f"No patent data found for '{corporate_number}'."

    corp = infos[0]
    patents = corp.get("patent", [])
    if not patents:
        return f"No patents found for '{corporate_number}'."

    records = []
    for p in patents[:50]:
        records.append({
            "patent_title": p.get("patent_title"),
            "patent_number": p.get("patent_number"),
            "patent_type": p.get("patent_type"),
            "application_date": p.get("application_date"),
            "classification": p.get("patent_classification"),
        })

    return _format_result({
        "corporate_number": corporate_number,
        "name": corp.get("name"),
        "total_patents": len(patents),
        "patents": records,
    })


@mcp.tool()
async def get_company_subsidies(corporate_number: str) -> str:
    """Get subsidy/grant information for a company.

    Args:
        corporate_number: 13-digit corporate number (法人番号).

    Returns:
        List of subsidies and grants received by the company.
    """
    try:
        token = _get_env("GBIZINFO_API_TOKEN")
        result = await gbizinfo.get_company_subsidies(token, corporate_number)
    except Exception as e:
        return f"Error fetching subsidy data: {e}"

    infos = result.get("hojin-infos", [])
    if not infos:
        return f"No subsidy data found for '{corporate_number}'."

    corp = infos[0]
    subsidies = corp.get("subsidy", [])
    if not subsidies:
        return f"No subsidies found for '{corporate_number}'."

    records = []
    for s in subsidies[:50]:
        records.append({
            "title": s.get("title"),
            "amount": s.get("subsidy_amount"),
            "date_of_approval": s.get("date_of_approval"),
            "target": s.get("target"),
            "government_department": s.get("government_departments"),
            "note": s.get("note"),
        })

    return _format_result({
        "corporate_number": corporate_number,
        "name": corp.get("name"),
        "total_subsidies": len(subsidies),
        "subsidies": records,
    })


@mcp.tool()
async def get_company_procurement(corporate_number: str) -> str:
    """Get government procurement records for a company.

    Args:
        corporate_number: 13-digit corporate number (法人番号).

    Returns:
        List of government procurement contracts awarded to the company.
    """
    try:
        token = _get_env("GBIZINFO_API_TOKEN")
        result = await gbizinfo.get_company_procurement(token, corporate_number)
    except Exception as e:
        return f"Error fetching procurement data: {e}"

    infos = result.get("hojin-infos", [])
    if not infos:
        return f"No procurement data found for '{corporate_number}'."

    corp = infos[0]
    procurements = corp.get("procurement", [])
    if not procurements:
        return f"No procurement records found for '{corporate_number}'."

    records = []
    for p in procurements[:50]:
        records.append({
            "title": p.get("title"),
            "amount": p.get("amount"),
            "date_of_order": p.get("date_of_order"),
            "government_department": p.get("government_departments"),
            "ministry": p.get("ministry"),
        })

    return _format_result({
        "corporate_number": corporate_number,
        "name": corp.get("name"),
        "total_procurements": len(procurements),
        "procurements": records,
    })


# ── EDINET Tool ──────────────────────────────────────────────────


@mcp.tool()
async def get_edinet_reports(
    company_name: str,
    doc_type: str | None = None,
    days_back: int = 30,
) -> str:
    """Search EDINET for securities reports (有価証券報告書) of listed companies.

    Args:
        company_name: Company name to search for.
        doc_type: Document type code filter. Common codes:
            - "120": 有価証券報告書 (Annual securities report)
            - "130": 半期報告書 (Semi-annual report)
            - "140": 四半期報告書 (Quarterly report)
            - "150": 臨時報告書 (Extraordinary report)
            Leave empty to search all types.
        days_back: Number of days to look back (default 30, max 90).

    Returns:
        List of matching EDINET filings.
    """
    try:
        key = _get_env("EDINET_SUBSCRIPTION_KEY")
        results = await edinet.search_reports(key, company_name, doc_type, days_back)
    except Exception as e:
        return f"Error searching EDINET: {e}"

    if not results:
        return f"No EDINET reports found for '{company_name}' in the last {days_back} days."

    return _format_result({
        "total": len(results),
        "reports": results,
    })


# ── e-Stat Tool ──────────────────────────────────────────────────


@mcp.tool()
async def get_statistics(
    keyword: str,
    survey_year: str | None = None,
) -> str:
    """Search Japanese government statistics (e-Stat).

    Args:
        keyword: Search keyword for statistics (e.g. "人口", "GDP", "製造業").
        survey_year: Optional year filter (e.g. "2023", "2024").

    Returns:
        List of matching statistical tables with IDs for further queries.
    """
    try:
        app_id = _get_env("ESTAT_APP_ID")
        results = await estat.search_statistics(app_id, keyword, survey_year)
    except Exception as e:
        return f"Error searching e-Stat: {e}"

    if not results:
        return f"No statistics found for '{keyword}'."

    return _format_result({
        "total": len(results),
        "tables": results,
    })


def main():
    """Run the MCP server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
