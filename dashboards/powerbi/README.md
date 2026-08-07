# Power BI dashboard guide

Connect Power BI Desktop to MySQL, then import these views only:

- `v_fact_candidate_match`
- `v_dim_candidate`
- `v_dim_role`
- `v_dim_skill`
- `v_dim_date`

The fact view is already denormalized at candidate × skill × role × scoring
date. It therefore supports the dashboard without raw-table joins.

## Pages

1. **Readiness overview** — card for average readiness, distribution by target
   role, and component breakdown.
2. **Skill-gap heatmap** — rows: `skill_name`; columns: `role_id`; value:
   `Gap Count`.
3. **Market alignment** — demand (`is_required_by_market`) vs candidate
   coverage (`has_skill`) by skill category.

Copy the measures from [measures.dax](./measures.dax). Refresh after running
`python scripts/run_scoring.py`.
