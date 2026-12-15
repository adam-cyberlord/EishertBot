"""
EISHERT BOT — Autonomous Research Engine
Fetches data from approved public sources, verifies quality,
generates structured research reports via the AI engine.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai import engine as ai_engine
from app.ai.prompts import SYSTEM_RESEARCH, build_research_prompt
from app.core.config import settings
from app.core.logging import get_logger
from app.database.models import ResearchReport, ResearchSource
from app.security.sanitise import sanitise_text, wrap_document_content

log = get_logger("research")

REQUEST_TIMEOUT = 15  # seconds


# ── HTTP client ───────────────────────────────────────────────

def _headers() -> dict:
    h = {"User-Agent": "EISHERT-BOT/2.0 (research engine; contact@eishertbot.io)"}
    if settings.COINGECKO_API_KEY:
        h["x-cg-pro-api-key"] = settings.COINGECKO_API_KEY
    return h


# ── CoinGecko data gathering ──────────────────────────────────

async def fetch_coingecko_coin(coin_id: str) -> dict:
    """Fetch full coin data from CoinGecko /coins/{id}."""
    url = f"{settings.COINGECKO_BASE_URL}/coins/{coin_id}"
    params = {
        "localization": "false",
        "tickers": "false",
        "market_data": "true",
        "community_data": "true",
        "developer_data": "true",
        "sparkline": "false",
    }
    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
        resp = await client.get(url, params=params, headers=_headers())
        resp.raise_for_status()
        return resp.json()


async def fetch_coingecko_market(symbol: str) -> dict:
    """Fetch market chart data for the last 30 days."""
    # Map ticker symbol to CoinGecko ID (simplified — extend as needed)
    id_map = {
        "BTC": "bitcoin", "ETH": "ethereum", "BNB": "binancecoin",
        "SOL": "solana", "XRP": "ripple", "ADA": "cardano",
        "DOT": "polkadot", "MATIC": "matic-network", "AVAX": "avalanche-2",
        "LINK": "chainlink",
    }
    coin_id = id_map.get(symbol.upper(), symbol.lower())
    url = f"{settings.COINGECKO_BASE_URL}/coins/{coin_id}/market_chart"
    params = {"vs_currency": "usd", "days": "30", "interval": "daily"}
    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
        resp = await client.get(url, params=params, headers=_headers())
        resp.raise_for_status()
        return resp.json()


async def fetch_news(query: str, max_articles: int = 5) -> list[dict]:
    """Fetch relevant news via NewsAPI (if key configured)."""
    if not settings.NEWS_API_KEY:
        return []
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "sortBy": "publishedAt",
        "pageSize": max_articles,
        "language": "en",
        "apiKey": settings.NEWS_API_KEY,
    }
    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            return data.get("articles", [])
    except Exception as e:
        log.warning("news_fetch_failed", query=query, error=str(e))
        return []


# ── Source quality classification ─────────────────────────────

def classify_source(url: str, source_name: str) -> tuple[str, int]:
    """
    Returns (source_type, quality_score 1-10).
    Types: primary_official | reputable_independent | secondary |
           community_discussion | unverified
    """
    url_lower = url.lower() if url else ""
    name_lower = source_name.lower() if source_name else ""

    official_domains = [
        "bitcoin.org", "ethereum.org", "coingecko.com", "coinmarketcap.com",
        "binance.com", "kraken.com", "sec.gov", "bis.org",
        "github.com", "whitepaper",
    ]
    reputable_domains = [
        "coindesk.com", "cointelegraph.com", "decrypt.co", "theblock.co",
        "bloomberg.com", "reuters.com", "ft.com",
    ]
    community_domains = ["reddit.com", "twitter.com", "x.com", "telegram"]

    for d in official_domains:
        if d in url_lower or d in name_lower:
            return "primary_official", 9

    for d in reputable_domains:
        if d in url_lower or d in name_lower:
            return "reputable_independent", 7

    for d in community_domains:
        if d in url_lower or d in name_lower:
            return "community_discussion", 3

    if url_lower:
        return "secondary", 5
    return "unverified", 2


# ── Report builder ────────────────────────────────────────────

def _summarise_market_data(coin_data: dict) -> str:
    """Convert raw CoinGecko coin data into a readable summary string."""
    md = coin_data.get("market_data", {})
    dd = coin_data.get("developer_data", {})
    lines = [
        f"Name: {coin_data.get('name', 'Unknown')}",
        f"Symbol: {coin_data.get('symbol', '?').upper()}",
        f"Current price (USD): {md.get('current_price', {}).get('usd', 'N/A')}",
        f"Market cap (USD): {md.get('market_cap', {}).get('usd', 'N/A')}",
        f"24h volume: {md.get('total_volume', {}).get('usd', 'N/A')}",
        f"24h change: {md.get('price_change_percentage_24h', 'N/A')}%",
        f"7d change: {md.get('price_change_percentage_7d', 'N/A')}%",
        f"30d change: {md.get('price_change_percentage_30d', 'N/A')}%",
        f"All-time high: {md.get('ath', {}).get('usd', 'N/A')}",
        f"Circulating supply: {md.get('circulating_supply', 'N/A')}",
        f"Total supply: {md.get('total_supply', 'N/A')}",
        f"Max supply: {md.get('max_supply', 'N/A')}",
        f"GitHub stars: {dd.get('stars', 'N/A')}",
        f"GitHub forks: {dd.get('forks', 'N/A')}",
        f"GitHub commits (4 weeks): {dd.get('commit_count_4_weeks', 'N/A')}",
        f"Description: {sanitise_text(coin_data.get('description', {}).get('en', ''), 1500)}",
    ]
    return "\n".join(lines)


async def run_research(
    db: AsyncSession,
    symbol: str,
    triggered_by: str = "scheduler",
    report_type: str = "full",
) -> ResearchReport:
    """
    Conduct full autonomous research on a cryptocurrency.
    Creates and returns a ResearchReport ORM object.
    """
    report = ResearchReport(
        symbol=symbol.upper(),
        report_type=report_type,
        status="running",
        triggered_by=triggered_by,
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)

    sources_to_save: list[ResearchSource] = []

    try:
        gathered_parts: list[str] = []

        # ── CoinGecko fundamental data ────────────────────────
        try:
            id_map = {
                "BTC": "bitcoin", "ETH": "ethereum", "BNB": "binancecoin",
                "SOL": "solana", "XRP": "ripple", "ADA": "cardano",
                "DOT": "polkadot", "MATIC": "matic-network",
                "AVAX": "avalanche-2", "LINK": "chainlink",
            }
            coin_id = id_map.get(symbol.upper(), symbol.lower())
            coin_data = await fetch_coingecko_coin(coin_id)
            summary = _summarise_market_data(coin_data)
            gathered_parts.append(f"=== CoinGecko Market Data ===\n{summary}")

            src_type, quality = classify_source("coingecko.com", "CoinGecko")
            sources_to_save.append(ResearchSource(
                report_id=report.id,
                url=f"https://www.coingecko.com/en/coins/{coin_id}",
                title="CoinGecko — Market & Fundamental Data",
                source_type=src_type,
                quality_score=quality,
                retrieved_at=datetime.now(tz=timezone.utc),
                summary=f"Market cap, price, volume, supply, dev activity for {symbol}",
            ))
        except Exception as e:
            log.warning("coingecko_fetch_failed", symbol=symbol, error=str(e))
            gathered_parts.append(f"CoinGecko data unavailable: {e}")

        # ── News articles ─────────────────────────────────────
        articles = await fetch_news(f"{symbol} cryptocurrency")
        if articles:
            news_text = "\n".join(
                f"- [{a.get('publishedAt', '')[:10]}] {a.get('title', '')} "
                f"(source: {a.get('source', {}).get('name', 'unknown')})"
                for a in articles[:5]
            )
            gathered_parts.append(f"=== Recent News ===\n{news_text}")
            for article in articles[:5]:
                src_type, quality = classify_source(
                    article.get("url", ""), article.get("source", {}).get("name", "")
                )
                sources_to_save.append(ResearchSource(
                    report_id=report.id,
                    url=article.get("url"),
                    title=sanitise_text(article.get("title", ""), 500),
                    source_type=src_type,
                    quality_score=quality,
                    publication_date=None,
                    summary=sanitise_text(article.get("description", ""), 300),
                ))

        # ── Conflict detection ────────────────────────────────
        # Mark sources that contradict each other by quality
        # (simplified — full conflict detection handled by AI reasoning)

        # ── AI analysis ───────────────────────────────────────
        gathered_text = "\n\n".join(gathered_parts)
        wrapped = wrap_document_content(gathered_text, source="external APIs")
        prompt = build_research_prompt(symbol, wrapped)

        ai_result = await ai_engine.structured_chat(
            system_prompt=SYSTEM_RESEARCH,
            user_prompt=prompt,
            max_tokens=4096,
        )

        # Map AI JSON response to report fields
        report.project_overview        = sanitise_text(ai_result.get("project_overview", ""), 5000)
        report.fundamental_assessment  = sanitise_text(ai_result.get("fundamental_assessment", ""), 5000)
        report.tokenomics_assessment   = sanitise_text(ai_result.get("tokenomics_assessment", ""), 3000)
        report.technical_assessment    = sanitise_text(ai_result.get("technical_assessment", ""), 3000)
        report.liquidity_assessment    = sanitise_text(ai_result.get("liquidity_assessment", ""), 2000)
        report.dev_activity_assessment = sanitise_text(ai_result.get("dev_activity_assessment", ""), 2000)
        report.security_assessment     = sanitise_text(ai_result.get("security_assessment", ""), 2000)
        report.sentiment_assessment    = sanitise_text(ai_result.get("sentiment_assessment", ""), 2000)
        report.regulatory_assessment   = sanitise_text(ai_result.get("regulatory_assessment", ""), 2000)
        report.positive_findings       = ai_result.get("positive_findings", [])
        report.negative_findings       = ai_result.get("negative_findings", [])
        report.unverified_claims       = ai_result.get("unverified_claims", [])
        report.missing_information     = ai_result.get("missing_information", [])
        report.conflicting_evidence    = ai_result.get("conflicting_evidence", [])
        report.final_assessment        = ai_result.get("final_assessment", "WAIT")
        report.confidence_score        = min(10.0, max(0.0, float(ai_result.get("confidence_score", 5.0))))
        report.ai_explanation          = sanitise_text(ai_result.get("ai_explanation", ""), 5000)
        report.status                  = "completed"
        report.source_references       = [
            {"title": s.title, "url": s.url, "type": s.source_type, "quality": s.quality_score}
            for s in sources_to_save
        ]

        # Save sources
        for src in sources_to_save:
            db.add(src)

        await db.commit()
        await db.refresh(report)
        log.info("research_complete", symbol=symbol, assessment=report.final_assessment)
        return report

    except Exception as exc:
        report.status = "failed"
        report.error_message = str(exc)
        await db.commit()
        log.error("research_failed", symbol=symbol, error=str(exc))
        raise
