from fastapi import APIRouter, Depends
from app.database import get_db

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
async def dashboard(db=Depends(get_db)):
    async with db.execute("SELECT COUNT(*) as n FROM incidents") as cur:
        total_incidents = (await cur.fetchone())["n"]

    async with db.execute("SELECT COUNT(*) as n FROM indicators WHERE is_active=1") as cur:
        total_indicators = (await cur.fetchone())["n"]

    async with db.execute("SELECT COUNT(*) as n FROM schemes") as cur:
        total_schemes = (await cur.fetchone())["n"]

    async with db.execute("SELECT SUM(loss_rub) as s FROM incidents") as cur:
        total_loss = (await cur.fetchone())["s"] or 0

    # Monthly trend (last 24 months)
    async with db.execute("""
        SELECT strftime('%Y-%m', detected_at) as ym, COUNT(*) as cnt
        FROM incidents
        WHERE detected_at >= date('now', '-24 months')
        GROUP BY ym ORDER BY ym
    """) as cur:
        monthly_trend = [{"month": r["ym"], "count": r["cnt"]} async for r in cur]

    # Severity breakdown
    async with db.execute("""
        SELECT severity, COUNT(*) as cnt FROM incidents GROUP BY severity
    """) as cur:
        severity_breakdown = {r["severity"]: r["cnt"] async for r in cur}

    # Sector breakdown
    async with db.execute("""
        SELECT victim_sector, COUNT(*) as cnt FROM incidents
        WHERE victim_sector IS NOT NULL
        GROUP BY victim_sector ORDER BY cnt DESC LIMIT 8
    """) as cur:
        sector_breakdown = [{"sector": r["victim_sector"], "count": r["cnt"]} async for r in cur]

    # Top-5 schemes
    async with db.execute("""
        SELECT s.name_ru, COUNT(i.id) as cnt, COALESCE(SUM(i.loss_rub),0) as loss
        FROM incidents i JOIN schemes s ON s.id=i.scheme_id
        GROUP BY s.id ORDER BY cnt DESC LIMIT 5
    """) as cur:
        scheme_top5 = [{"name": r["name_ru"], "count": r["cnt"], "loss": r["loss"]} async for r in cur]

    # Critical incidents count
    async with db.execute(
        "SELECT COUNT(*) as n FROM incidents WHERE severity='critical'"
    ) as cur:
        critical = (await cur.fetchone())["n"]

    # Recent news count
    async with db.execute(
        "SELECT COUNT(*) as n FROM news_items WHERE date(created_at) >= date('now','-7 days')"
    ) as cur:
        recent_news = (await cur.fetchone())["n"]

    return {
        "total_incidents": total_incidents,
        "total_indicators": total_indicators,
        "total_schemes": total_schemes,
        "total_loss_rub": round(total_loss),
        "critical_incidents": critical,
        "recent_news": recent_news,
        "monthly_trend": monthly_trend,
        "severity_breakdown": severity_breakdown,
        "sector_breakdown": sector_breakdown,
        "scheme_top5": scheme_top5,
    }
