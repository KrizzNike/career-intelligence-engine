"""
Week 6 — Candidate-Job Matching Engine. Skill overlap, embedding, hybrid.
"""
from __future__ import annotations
import time
from dataclasses import dataclass, field
import os
import mysql.connector
import numpy as np
from dotenv import load_dotenv
from sklearn.metrics.pairwise import cosine_similarity
from src.config import get_env, PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class MatchResult:
    candidate_id: int
    job_id: int
    compatibility_score: float
    skill_overlap_pct: float
    missing_skill_count: int
    match_method: str
    details: dict = field(default_factory=dict)


def _connect():
    return mysql.connector.connect(
        host=get_env("DB_HOST", "localhost"),
        port=int(get_env("DB_PORT", "3306")),
        user=get_env("DB_USER", "root"),
        password=get_env("DB_PASSWORD", ""),
        database=get_env("DB_NAME", "career_intelligence"),
        charset="utf8mb4", use_pure=True)


def _load_skills(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT cs.candidate_id, cs.skill_id, s.canonical_name, cs.evidence FROM Candidate_Skills cs JOIN Skills s ON cs.skill_id = s.id")
    cs = cur.fetchall()
    cur.execute("SELECT js.job_id, js.skill_id, s.canonical_name, js.is_required FROM Job_Skills js JOIN Skills s ON js.skill_id = s.id")
    js = cur.fetchall()
    cur.close()
    return cs, js


def _build_maps(cs, js):
    cand = {}
    for r in cs:
        cand.setdefault(r["candidate_id"], set()).add(r["skill_id"])
    job = {}
    for r in js:
        job.setdefault(r["job_id"], {})[r["skill_id"]] = r["is_required"]
    names = {}
    for r in cs:
        names[r["skill_id"]] = r["canonical_name"]
    for r in js:
        names[r["skill_id"]] = r["canonical_name"]
    return cand, job, names


def _overlap(cid, jid, cand, job, names):
    c = cand.get(cid, set())
    j = job.get(jid, {})
    req = {s for s, r in j.items() if r}
    pref = {s for s, r in j.items() if not r}
    ro = c & req
    nr = len(req)
    op = (len(ro) / nr * 100) if nr else 100.0
    miss = req - c
    po = c & pref
    rs = (len(ro) / nr * 80) if nr else 80.0
    npf = len(pref)
    ps = (len(po) / npf * 20) if npf else 20.0
    compat = min(rs + ps, 100.0)
    return MatchResult(cid, jid, round(compat, 2), round(op, 2), len(miss),
                       "skill_overlap",
                       {"missing": sorted([names[s] for s in miss]),
                        "n_required": nr, "n_preferred": npf})


_MODEL = None
def _model():
    global _MODEL
    if _MODEL is None:
        from sentence_transformers import SentenceTransformer
        _MODEL = SentenceTransformer("all-MiniLM-L6-v2")
    return _MODEL


def _load_texts(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT c.id,
               COALESCE(GROUP_CONCAT(DISTINCT e.degree,' in ',e.field,' ',COALESCE(e.institution,'') SEPARATOR '; '),'') AS e1,
               COALESCE(GROUP_CONCAT(DISTINCT ex.title,' at ',COALESCE(ex.company,''),' ',COALESCE(ex.description,'') SEPARATOR '; '),'') AS e2,
               COALESCE(GROUP_CONCAT(DISTINCT p.title,' ',COALESCE(p.description,'') SEPARATOR '; '),'') AS e3,
               COALESCE(GROUP_CONCAT(DISTINCT s.canonical_name SEPARATOR ', '),'') AS e4
        FROM Candidates c
        LEFT JOIN Education e ON e.candidate_id=c.id
        LEFT JOIN Experience ex ON ex.candidate_id=c.id
        LEFT JOIN Projects p ON p.candidate_id=c.id
        LEFT JOIN Candidate_Skills cs ON cs.candidate_id=c.id
        LEFT JOIN Skills s ON cs.skill_id=s.id GROUP BY c.id
    """)
    ct = {r["id"]: f"Education: {r['e1']}. Experience: {r['e2']}. Projects: {r['e3']}. Skills: {r['e4']}." for r in cur.fetchall()}
    cur.execute("""
        SELECT jp.id, jp.job_title, jp.description,
               COALESCE(GROUP_CONCAT(DISTINCT s.canonical_name SEPARATOR ', '),'') AS e1
        FROM Job_Postings jp LEFT JOIN Job_Skills js ON js.job_id=jp.id
        LEFT JOIN Skills s ON js.skill_id=s.id GROUP BY jp.id
    """)
    jt = {r["id"]: f"Job Title: {r['job_title']}. Description: {r['description']}. Required Skills: {r['e1']}." for r in cur.fetchall()}
    cur.close()
    return ct, jt


def _embed(cid, jid, ct, jt, cand, job, names):
    m = _model()
    ct_ = ct.get(cid, "")
    jt_ = jt.get(jid, "")
    if not ct_ or not jt_:
        return MatchResult(cid, jid, 0.0, 0.0, 0, "embedding", {"error": "no text"})
    e = m.encode([ct_, jt_])
    sim = float(cosine_similarity([e[0]], [e[1]])[0][0])
    compat = round(max(0.0, min(sim * 100, 100.0)), 2)
    c = cand.get(cid, set())
    j = job.get(jid, {})
    req = {s for s, r in j.items() if r}
    miss = req - c
    op = len(c & req) / len(req) * 100 if req else 100.0
    return MatchResult(cid, jid, compat, round(op, 2), len(miss), "embedding",
                       {"cosine_sim": round(sim, 4), "n_required": len(req),
                        "missing": sorted([names[s] for s in miss])})


def _hybrid(ov, emb, w=0.4):
    c = w * ov.compatibility_score + (1 - w) * emb.compatibility_score
    return MatchResult(ov.candidate_id, ov.job_id, round(c, 2),
                       ov.skill_overlap_pct, ov.missing_skill_count, "hybrid",
                       {"overlap_score": ov.compatibility_score,
                        "embedding_score": emb.compatibility_score, "weight": w})


def persist(conn, results):
    cur = conn.cursor()
    n = 0
    for r in results:
        try:
            cur.execute("""
                INSERT INTO Match_Results (candidate_id, job_id, compatibility_score, skill_overlap_pct, missing_skill_count, match_method, scored_at)
                VALUES (%s, %s, %s, %s, %s, %s, NOW(3))
                ON DUPLICATE KEY UPDATE
                    compatibility_score=VALUES(compatibility_score),
                    skill_overlap_pct=VALUES(skill_overlap_pct),
                    missing_skill_count=VALUES(missing_skill_count),
                    match_method=VALUES(match_method),
                    scored_at=NOW(3)
            """, (r.candidate_id, r.job_id, r.compatibility_score,
                  r.skill_overlap_pct, r.missing_skill_count, r.match_method))
            n += 1
        except Exception:
            pass
    conn.commit()
    cur.close()
    return n


def run(method="hybrid", cids=None, jids=None, limit=None):
    conn = _connect()
    try:
        cs, js = _load_skills(conn)
        cand, job, names = _build_maps(cs, js)
        ac = sorted(cand.keys())
        aj = sorted(job.keys())
        if cids:
            ac = [c for c in ac if c in cids]
        if jids:
            aj = [j for j in aj if j in jids]
        ct, jt = {}, {}
        if method in ("embedding", "hybrid"):
            ct, jt = _load_texts(conn)
        results = []
        count = 0
        for cid in ac:
            for jid in aj:
                ov = _overlap(cid, jid, cand, job, names)
                if method == "skill_overlap":
                    results.append(ov)
                elif method == "embedding":
                    results.append(_embed(cid, jid, ct, jt, cand, job, names))
                else:
                    results.append(_hybrid(ov, _embed(cid, jid, ct, jt, cand, job, names)))
                count += 1
                if limit and count >= limit:
                    break
            if limit and count >= limit:
                break
        persist(conn, results)
        return results
    finally:
        conn.close()


def summarize(method="hybrid", cids=None, jids=None, limit=None):
    t0 = time.time()
    results = run(method=method, cids=cids, jids=jids, limit=limit)
    el = time.time() - t0
    sc = [r.compatibility_score for r in results]
    ov = [r.skill_overlap_pct for r in results]
    mi = [r.missing_skill_count for r in results]
    return {"method": method, "pairs": len(results),
            "mean_compat": round(np.mean(sc), 2) if sc else 0,
            "median_compat": round(np.median(sc), 2) if sc else 0,
            "min_compat": round(min(sc), 2) if sc else 0,
            "max_compat": round(max(sc), 2) if sc else 0,
            "mean_overlap": round(np.mean(ov), 2) if ov else 0,
            "mean_missing": round(np.mean(mi), 1) if mi else 0,
            "elapsed": round(el, 2)}