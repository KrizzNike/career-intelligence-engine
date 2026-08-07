"""Read-only application queries and view models for the Streamlit UI."""
from __future__ import annotations

from dataclasses import dataclass

import mysql.connector

from src.agents.career_advisor import Guidance, advise
from src.config import get_env


def _connect():
    return mysql.connector.connect(
        host=get_env("DB_HOST", "localhost"), port=int(get_env("DB_PORT", "3306")),
        user=get_env("DB_USER", "root"), password=get_env("DB_PASSWORD", ""),
        database=get_env("DB_NAME", "career_intelligence"), charset="utf8mb4", use_pure=True,
    )


@dataclass(frozen=True)
class CandidateSnapshot:
    candidate_id: int
    name: str
    role: str
    readiness: float
    components: dict[str, float]
    skills: set[str]
    market_skills: list[str]


def list_candidates() -> list[tuple[int, str, str]]:
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, full_name, target_role_id FROM Candidates ORDER BY full_name")
        return [(int(row[0]), str(row[1]), str(row[2])) for row in cur.fetchall()]
    finally:
        conn.close()


def candidate_snapshot(candidate_id: int) -> CandidateSnapshot:
    conn = _connect()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """SELECT c.id, c.full_name, c.target_role_id, COALESCE(cr.readiness_score, 0) readiness,
                      COALESCE(cr.tech_score, 0) tech, COALESCE(cr.projects_score, 0) projects,
                      COALESCE(cr.experience_score, 0) experience, COALESCE(cr.education_score, 0) education,
                      COALESCE(cr.market_score, 0) market
               FROM Candidates c LEFT JOIN Career_Readiness cr ON cr.id = (
                    SELECT id FROM Career_Readiness WHERE candidate_id = c.id ORDER BY scored_at DESC LIMIT 1)
               WHERE c.id = %s""",
            (candidate_id,),
        )
        row = cur.fetchone()
        if not row:
            raise ValueError(f"Candidate {candidate_id} was not found")
        cur.execute(
            "SELECT s.canonical_name FROM Candidate_Skills cs JOIN Skills s ON s.id=cs.skill_id WHERE cs.candidate_id=%s",
            (candidate_id,),
        )
        skills = {str(item["canonical_name"]) for item in cur.fetchall()}
        cur.execute(
            """SELECT s.canonical_name, COUNT(*) demand FROM Job_Postings jp
               JOIN Job_Skills js ON js.job_id=jp.id JOIN Skills s ON s.id=js.skill_id
               WHERE jp.role_id=%s GROUP BY s.canonical_name ORDER BY demand DESC, s.canonical_name LIMIT 10""",
            (row["target_role_id"],),
        )
        market_skills = [str(item["canonical_name"]) for item in cur.fetchall()]
        return CandidateSnapshot(
            int(row["id"]), str(row["full_name"]), str(row["target_role_id"]), float(row["readiness"]),
            {"Technical": float(row["tech"]), "Projects": float(row["projects"]),
             "Experience": float(row["experience"]), "Education": float(row["education"]),
             "Market alignment": float(row["market"])}, skills, market_skills,
        )
    finally:
        conn.close()


def candidate_guidance(snapshot: CandidateSnapshot) -> Guidance:
    return advise(snapshot.readiness, snapshot.role.replace("_", " ").title(), snapshot.skills, snapshot.market_skills)
