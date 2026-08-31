"""
REST API endpoints for Phase 8 Logic Intelligence Engine (LIE).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.repositories.logic_repository import LogicRepository

router = APIRouter()


@router.get("/scans/{scan_id}/logic/summary", summary="Get Logic Intelligence aggregate summary metrics")
async def get_logic_summary(scan_id: str, db: AsyncSession = Depends(get_db)):
    repo = LogicRepository(db)
    metrics = await repo.get_summary_metrics(scan_id)
    if not metrics:
        return {
            "scan_id": scan_id,
            "total_findings": 0,
            "critical_findings": 0,
            "high_findings": 0,
            "medium_findings": 0,
            "low_findings": 0,
            "info_findings": 0,
            "confirmed_findings": 0,
            "probable_findings": 0,
            "possible_findings": 0,
            "heuristic_findings": 0,
            "metrics_data": {},
        }
    return {
        "scan_id": metrics.scan_id,
        "total_findings": metrics.total_findings,
        "critical_findings": metrics.critical_findings,
        "high_findings": metrics.high_findings,
        "medium_findings": metrics.medium_findings,
        "low_findings": metrics.low_findings,
        "info_findings": metrics.info_findings,
        "confirmed_findings": metrics.confirmed_findings,
        "probable_findings": metrics.probable_findings,
        "possible_findings": metrics.possible_findings,
        "heuristic_findings": metrics.heuristic_findings,
        "metrics_data": metrics.metrics_data,
    }


@router.get("/scans/{scan_id}/logic/findings", summary="Query logic findings for a scan")
async def get_logic_findings(
    scan_id: str,
    severity: Optional[str] = Query(None),
    confidence: Optional[float] = Query(None),
    category: Optional[str] = Query(None),
    finding_type: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    repo = LogicRepository(db)
    items, total = await repo.get_findings(
        scan_id,
        severity=severity,
        confidence=confidence,
        category=category,
        finding_type=finding_type,
        status=status_filter,
        limit=limit,
        offset=offset,
    )
    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/scans/{scan_id}/logic/findings/{finding_id}", summary="Get specific logic finding details")
async def get_logic_finding_detail(scan_id: str, finding_id: str, db: AsyncSession = Depends(get_db)):
    repo = LogicRepository(db)
    finding = await repo.get_finding_by_id(finding_id)
    if not finding or finding.scan_id != scan_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Logic finding {finding_id} not found")
    return finding


@router.get("/logic/findings/{finding_id}/why", summary="Get 'Why' deterministic explanation chain for a finding")
async def get_logic_finding_why(finding_id: str, db: AsyncSession = Depends(get_db)):
    repo = LogicRepository(db)
    finding = await repo.get_finding_by_id(finding_id)
    if not finding:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Logic finding {finding_id} not found")
    
    explanation_chain = [
        {"step": 1, "phase": "STATIC_FACT", "description": f"Target entity '{finding.title}' identified in source AST/CFG."},
        {"step": 2, "phase": "RULE_EVALUATION", "description": f"Rule {finding.rule_id} evaluated condition constraints with confidence {finding.confidence}."},
        {"step": 3, "phase": "DETERMINISTIC_REASON", "description": finding.reason},
    ]

    return {
        "finding_id": finding_id,
        "title": finding.title,
        "rule_id": finding.rule_id,
        "severity": finding.severity,
        "confidence": finding.confidence,
        "status": finding.status,
        "reason": finding.reason,
        "explanation_chain": explanation_chain,
        "evidence": finding.evidence,
        "conditions": finding.conditions,
        "path": finding.path,
    }


@router.get("/scans/{scan_id}/logic/rules", summary="List registered logic analysis rules")
async def get_logic_rules(scan_id: str, db: AsyncSession = Depends(get_db)):
    from app.analysis.logic.rule import LogicRuleRegistry
    rules = LogicRuleRegistry.list_rules()
    return {
        "rules": [
            {
                "rule_id": r.rule_id,
                "rule_name": r.rule_name,
                "category": r.category,
                "description": r.description,
                "severity": r.severity,
                "version": r.version,
                "enabled": r.enabled,
                "language": r.language,
            }
            for r in rules
        ]
    }


@router.get("/scans/{scan_id}/logic/conditions", summary="Get normalized logic conditions")
async def get_logic_conditions(scan_id: str, db: AsyncSession = Depends(get_db)):
    repo = LogicRepository(db)
    items = await repo.get_conditions(scan_id)
    return {"items": items, "total": len(items)}


@router.get("/scans/{scan_id}/logic/contracts", summary="Get program contracts")
async def get_logic_contracts(scan_id: str, db: AsyncSession = Depends(get_db)):
    repo = LogicRepository(db)
    items = await repo.get_contracts(scan_id)
    return {"items": items, "total": len(items)}


@router.get("/scans/{scan_id}/logic/state-machines", summary="Get state machine models")
async def get_logic_state_machines(scan_id: str, db: AsyncSession = Depends(get_db)):
    repo = LogicRepository(db)
    items = await repo.get_state_machines(scan_id)
    return {"items": items, "total": len(items)}


@router.get("/scans/{scan_id}/logic/resources", summary="Get resource contracts")
async def get_logic_resources(scan_id: str, db: AsyncSession = Depends(get_db)):
    repo = LogicRepository(db)
    items = await repo.get_resources(scan_id)
    return {"items": items, "total": len(items)}


@router.get("/symbols/{symbol_id}/logic", summary="Get logic findings for a specific symbol")
async def get_symbol_logic_findings(symbol_id: str, db: AsyncSession = Depends(get_db)):
    repo = LogicRepository(db)
    findings = await repo.get_symbol_findings(symbol_id)
    return {"symbol_id": symbol_id, "findings": findings, "total": len(findings)}
