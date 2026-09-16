# Embedding bake-off decision

- Date: 2026-08-28
- Pool size: 15

## Configurations compared

| Candidate | Model | Query instruction | Std | Top gap | Ties (top 10) | Floor separation | Pool NN mean | Ablation ρ |
|---|---|---|---|---|---|---|---|---|
| `default-bare` | BAAI/bge-base-en-v1.5 | bare | 0.0295 | 0.0161 | 7 | 0.3948 | 0.7082 | — |
| `default-instructed` | BAAI/bge-base-en-v1.5 | instructed | 0.0330 | 0.0079 | 7 | 0.3923 | 0.7082 | — |
| `alternative-bare` | sentence-transformers/all-MiniLM-L6-v2 | bare | 0.0683 | 0.0141 | 4 | 0.6000 | 0.6149 | — |

## Rule

winner = highest separation_above_floor (the real query's best match minus the off-domain null probe's best match); ties broken by fewer ties_in_top_10

## Winner

`alternative-bare` — model `sentence-transformers/all-MiniLM-L6-v2`, query-instruction policy: bare.


## Operator notes (Cowork field run 4, 2026-08-28)

- Measured over a stratified 15-of-35 subset of the live pool: the full-grid run exceeds the device shell's 180s ceiling on this VM (three candidates x 35 texts at ~2-3s/embed). Re-run over the full pool when a longer-lived runtime exists.
- The rendered script's null probe is the domain-neutral placeholder, not the register-matched one the in-match calibrate uses — absolute floor separations here are not comparable to in-match calibrate numbers; the cross-candidate comparison is.
- Adopted: embedding.json written with the winner; the full-pool match under MiniLM confirmed fewer top-tier ties (see field report 4).
