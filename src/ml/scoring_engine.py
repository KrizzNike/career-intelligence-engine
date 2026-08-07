"""
Week 7 — Career Readiness Scoring Engine.

Computes an explainable Readiness Score based on:
- Technical Skills (35%): Candidate skills vs Role canonical skills.
- Projects (25%): Quality/quantity of projects and skills inferred from them.
- Experience (20%): Relevant experience, seniority mapping.
- Education (10%): Degree match vs role norms.
- Market Alignment (10%): Overlap with high-demand skills in current Job Postings for that role.

Persists to `Career_Readiness` MySQL table.
"""
from __future__ import annotations

import time
import os
from dataclasses import dataclass
import mysql.connector
import numpy as np
from dotenv import load_dotenv

from src.config import get_env, PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class ReadinessScore:
    candidate_id: int
    target_role_id: str
    readiness_score: float
    tech_score: float
    projects_score: float
    experience_score: float
    education_score: float
    market_score: float
    model_version: str = "v1.0"


def _connect():
    return mysql.connector.connect(
        host=get_env("DB_HOST", "localhost"),
        port=int(get_env("DB_PORT", "3306")),
        user=get_env("DB_USER", "root"),
        password=get_env("DB_PASSWORD", ""),
        database=get_env("DB_NAME", "career_intelligence"),
        charset="utf8mb4", use_pure=True)


def _load_data_for_scoring(conn):
    """Load all necessary features for all candidates."""
    cur = conn.cursor(dictionary=True)

    # 1. Candidates & target roles
    cur.execute("SELECT id, target_role_id FROM Candidates")
    candidates = cur.fetchall()

    # 2. Education (degree levels)
    cur.execute("SELECT candidate_id, degree FROM Education")
    edus = cur.fetchall()

    # 3. Experience (months/years)
    # Using a rough heuristic on string parsing for this demo,
    # but normally we'd parse dates. Let's just count entries as proxy.
    cur.execute("SELECT candidate_id, title FROM Experience")
    exps = cur.fetchall()

    # 4. Projects (count)
    cur.execute("SELECT candidate_id, name FROM Projects")
    projs = cur.fetchall()

    # 5. Candidate Skills (evidence)
    cur.execute("SELECT candidate_id, skill_id, evidence FROM Candidate_Skills")
    cand_skills = cur.fetchall()

    # 6. Taxonomy (Role -> Skills map to know what the role requires conceptually)
    # Actually, we can just use the job market (Job_Skills) to define what a role needs
    cur.execute("""
        SELECT jp.role_id, js.skill_id, COUNT(*) as freq
        FROM Job_Postings jp
        JOIN Job_Skills js ON jp.id = js.job_id
        GROUP BY jp.role_id, js.skill_id
    """)
    market_skills = cur.fetchall()

    cur.close()

    # Restructure into maps
    cand_map = {}
    for c in candidates:
        cid = c["id"]
        cand_map[cid] = {
            "target_role_id": c["target_role_id"],
            "edu_count": 0, "has_bachelors": False, "has_masters": False,
            "exp_count": 0, "proj_count": 0,
            "skills": set(), "inferred_skills": set()
        }

    for e in edus:
        cid = e["candidate_id"]
        if cid in cand_map:
            cand_map[cid]["edu_count"] += 1
            deg = str(e["degree"]).lower()
            if "bachelor" in deg or "bs" in deg or "ba" in deg or "b.s" in deg:
                cand_map[cid]["has_bachelors"] = True
            if "master" in deg or "ms" in deg or "m.s" in deg or "phd" in deg:
                cand_map[cid]["has_masters"] = True

    for ex in exps:
        cid = ex["candidate_id"]
        if cid in cand_map:
            cand_map[cid]["exp_count"] += 1

    for p in projs:
        cid = p["candidate_id"]
        if cid in cand_map:
            cand_map[cid]["proj_count"] += 1

    for cs in cand_skills:
        cid = cs["candidate_id"]
        if cid in cand_map:
            cand_map[cid]["skills"].add(cs["skill_id"])
            if cs["evidence"] == "inferred":
                cand_map[cid]["inferred_skills"].add(cs["skill_id"])

    # Market model: Top skills per role
    role_market = {}
    for ms in market_skills:
        rid = ms["role_id"]
        role_market.setdefault(rid, {})[ms["skill_id"]] = ms["freq"]

    return cand_map, role_market


def _score_candidate(cid: int, features: dict, role_market: dict) -> ReadinessScore:
    """Calculate the 5 explainable components."""
    role = features["target_role_id"]

    # 1. Tech Score (35%)
    # How many of the top 20 market skills for this role does the candidate have?
    market = role_market.get(role, {})
    if not market:
        tech_score = 70.0  # Fallback
    else:
        # Top 20 skills by frequency
        top_skills = sorted(market.keys(), key=lambda k: market[k], reverse=True)[:20]
        overlap = features["skills"].intersection(set(top_skills))
        tech_score = min(100.0, (len(overlap) / max(1, len(top_skills))) * 120)  # scale up slightly

    # 2. Projects Score (25%)
    # Having projects is good. Having skills INFERRED from projects is better.
    proj_score = min(100.0, features["proj_count"] * 25 + len(features["inferred_skills"]) * 10)

    # 3. Experience Score (20%)
    # More experience entries = higher score (proxy for tenure)
    exp_score = min(100.0, features["exp_count"] * 35)

    # 4. Education Score (10%)
    if features["has_masters"]:
        edu_score = 100.0
    elif features["has_bachelors"]:
        edu_score = 85.0
    elif features["edu_count"] > 0:
        edu_score = 60.0
    else:
        edu_score = 40.0

    # 5. Market Alignment Score (10%)
    # Does the candidate have the #1 and #2 most demanded skills?
    market_score = 50.0
    if market:
        top3 = sorted(market.keys(), key=lambda k: market[k], reverse=True)[:3]
        has_top = sum(1 for s in top3 if s in features["skills"])
        market_score = 50.0 + (has_top * 16.6)

    # Composite weighting
    overall = (
        (tech_score * 0.35) +
        (proj_score * 0.25) +
        (exp_score * 0.20) +
        (edu_score * 0.10) +
        (market_score * 0.10)
    )

    return ReadinessScore(
        candidate_id=cid,
        target_role_id=role,
        readiness_score=round(overall, 2),
        tech_score=round(tech_score, 2),
        projects_score=round(proj_score, 2),
        experience_score=round(exp_score, 2),
        education_score=round(edu_score, 2),
        market_score=round(market_score, 2)
    )


def persist_scores(conn, scores: list[ReadinessScore]) -> int:
    cur = conn.cursor()
    n = 0
    for s in scores:
        try:
            cur.execute("""
                INSERT INTO Career_Readiness
                    (candidate_id, target_role_id, readiness_score, tech_score,
                     projects_score, experience_score, education_score, market_score,
                     model_version, scored_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(3))
            """, (s.candidate_id, s.target_role_id, s.readiness_score, s.tech_score,
                  s.projects_score, s.experience_score, s.education_score,
                  s.market_score, s.model_version))
            n += 1
        except Exception:
            pass
    conn.commit()
    cur.close()
    return n


def run_scoring(candidate_ids: list[int] | None = None) -> dict:
    t0 = time.time()
    conn = _connect()
    try:
        cand_map, role_market = _load_data_for_scoring(conn)

        cids = sorted(cand_map.keys())
        if candidate_ids:
            cids = [c for c in cids if c in candidate_ids]

        scores = []
        for cid in cids:
            score = _score_candidate(cid, cand_map[cid], role_market)
            scores.append(score)

        # Clear existing scores for these candidates to avoid duplicate history during testing
        if scores:
            id_list = ','.join(str(s.candidate_id) for s in scores)
            cur = conn.cursor()
            cur.execute(f"DELETE FROM Career_Readiness WHERE candidate_id IN ({id_list})")
            conn.commit()
            cur.close()

        inserted = persist_scores(conn, scores)

        overall = [s.readiness_score for s in scores]

        return {
            "scored": len(scores),
            "persisted": inserted,
            "mean_score": round(np.mean(overall), 2) if overall else 0,
            "min_score": round(min(overall), 2) if overall else 0,
            "max_score": round(max(overall), 2) if overall else 0,
            "elapsed": round(time.time() - t0, 2)
        }
    finally:
        conn.close()
