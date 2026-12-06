# Schema evolution in structured extraction

This research supplement contains the regression checks, a synthetic example, aggregate results, and an index of official public-notice sources.

## Run the regression check

Use Python 3.10 or later. The scripts use the standard library.

```text
python migration_release_gate.py examples/synthetic_pairs.jsonl
```

The four synthetic requests exercise three outcomes. Among the two requests with a known value for the added field, the candidate drops the value once and returns an invalid object once. Among the two requests without a known value, it inserts an unsupported value once. Each rate increases by 50 percentage points. The command prints a JSON report and exits with status 2 because the default deterioration budgets are zero.

`migration_release_gate.py` compares paired outputs against the same expanded contract. `contract_gate.py` can compare outputs from the original and expanded contracts with `evaluate`. Both checks are limited to closed flat JSON objects with string values and a single optional addition. The score helpers use the same decoding and normalization as the study.

## Results and source records

| Path | Contents |
| --- | --- |
| `results/heldout_arms.csv` and `results/heldout_paired_contrasts.csv` | Per-arm counts and paired contrasts for the held-out dialogue and receipt cases. |
| `results/matched_grammar_summary.csv` and `results/reference_compiler_*.csv` | Grammar and reference-compiler comparisons. |
| `results/inference_stack_arms.csv` | Per-arm counts from the inference-stack comparison. |
| `results/public_notice_arms.csv` and `results/public_notice_source_index.csv` | Counts for the notices and links to their official sources. |
| `results/receipt_cap/` | Protocol, per-arm counts and paired transitions for the 112- and 336-token receipt runs. |

The synthetic example can be run locally. The aggregate tables support checks of the reported counts. A full inference rerun requires the original per-case inputs, prompts, and model artifacts. See the receipt protocol for the runtime and design constraints. Original source data and model artifacts remain subject to their upstream terms.

## License

The Python source code is available under the [MIT License](LICENSE). This license does not apply to the experimental data, results tables, or linked third-party materials. Refer to the original sources and their terms for third-party materials.
