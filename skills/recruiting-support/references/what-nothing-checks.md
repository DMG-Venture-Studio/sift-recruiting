# What nothing checks for you

The retired hand-built script validated a JD against this practice's field vocabulary. Nothing
rendered does (dmg-sift #465). Until that comes back, these are yours to check by reading, and to
say out loud when you have not:

- **The structured enums** (`company_type`, `company_stage`, `seniority`, `remote_posture`) and the
  required narrative fields — against `jd-input-contract.md`.
- **A role's `requirements`** — the gates a role states about a candidate. `rank` does not mark
  them: the matching contract is per-corpus and a requirement is per-record, so a credential gate
  only one role states cannot be expressed as a dimension (dmg-sift #464). **Read every top row's `requirements`
  off the record and say what they demand and whether this candidate can answer.** The sharpest
  failure the 2026-08-28 field run found was a role that looked like the best fit and was the one
  role the candidate could not hold.
