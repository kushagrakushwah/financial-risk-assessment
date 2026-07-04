"""
Financial Risk Assessment & Process Automation Platform – Backend
"""
import time
import uuid
import random
from typing import List

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sklearn.ensemble import IsolationForest

app = FastAPI(title="Financial Risk Assessment Platform")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

# In-memory record store (replace with DB in production)
_records: dict = {}

# Pre-trained anomaly detector (trained on startup)
_detector: IsolationForest = None


def _get_detector() -> IsolationForest:
    global _detector
    if _detector is None:
        rng  = np.random.default_rng(42)
        data = rng.normal(loc=[1_000, 0.05, 30], scale=[500, 0.02, 10], size=(1000, 3))
        _detector = IsolationForest(contamination=0.05, random_state=42)
        _detector.fit(data)
    return _detector


# ── Schemas ──────────────────────────────────────────────────────────────────

class FinancialRecord(BaseModel):
    amount: float
    interest_rate: float
    days_outstanding: int
    category: str = "general"


class RiskReport(BaseModel):
    record_id:   str
    risk_score:  float          # 0 (low) – 1 (high)
    anomaly:     bool
    risk_level:  str            # low | medium | high
    flags:       List[str]


# ── Helpers ──────────────────────────────────────────────────────────────────

def _compute_risk(record: FinancialRecord) -> RiskReport:
    detector   = _get_detector()
    features   = np.array([[record.amount, record.interest_rate, record.days_outstanding]])
    anomaly    = detector.predict(features)[0] == -1
    score_raw  = -detector.score_samples(features)[0]           # higher = more anomalous
    risk_score = float(np.clip(score_raw / 2, 0, 1))

    flags = []
    if record.amount > 5_000:
        flags.append("HIGH_VALUE_TRANSACTION")
    if record.interest_rate > 0.10:
        flags.append("ELEVATED_INTEREST_RATE")
    if record.days_outstanding > 60:
        flags.append("OVERDUE_PAYMENT")
    if anomaly:
        flags.append("ANOMALY_DETECTED")

    risk_level = "low" if risk_score < 0.4 else ("medium" if risk_score < 0.7 else "high")
    record_id  = str(uuid.uuid4())
    report     = RiskReport(
        record_id=record_id,
        risk_score=round(risk_score, 4),
        anomaly=anomaly,
        risk_level=risk_level,
        flags=flags,
    )
    _records[record_id] = report
    return report


# ── Routes ───────────────────────────────────────────────────────────────────

@app.post("/api/process", response_model=RiskReport)
def process_record(record: FinancialRecord):
    return _compute_risk(record)


@app.get("/api/risk/{record_id}", response_model=RiskReport)
def get_risk_report(record_id: str):
    report = _records.get(record_id)
    if not report:
        raise HTTPException(status_code=404, detail="Record not found")
    return report


@app.get("/api/dashboard")
def dashboard():
    total = len(_records)
    high  = sum(1 for r in _records.values() if r.risk_level == "high")
    med   = sum(1 for r in _records.values() if r.risk_level == "medium")
    low   = total - high - med
    return {
        "total_records":   total,
        "high_risk":       high,
        "medium_risk":     med,
        "low_risk":        low,
        "system_health":   "healthy",
        "uptime_seconds":  int(time.time()),
        "anomalies_found": sum(1 for r in _records.values() if r.anomaly),
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}
