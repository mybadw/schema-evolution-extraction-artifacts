# Fixed plan: receipt generation-cap sensitivity

Follow-up to the December 4 archived experiment; planned after reading its results, before running any new inference. This is a sensitivity test on the same data, not an independent sample.

- All 64 original SROIE receipt cases, with evidence for the added string, and both original SHA-256-locked Q8_0 weights (Qwen3-1.7B and SmolLM2-1.7B-Instruct).
- Cross 112 and 336 generated tokens with `end_strict` and `prompt_last_grammar_first`. Use the unchanged matched grammar strings, appended prompts/token hashes, and 1,536 context. Keep greedy decoding, the same parseable-object/EOS/cap stops and Vulkan `node-llama-cpp` 3.22.4. Verify every prompt can fit the longer cap before inference. Reset context sequence between calls, choose arm/budget ordering by request-seeded SHA-256, and record runtime, hardware and driver.
- Run the low and high cap under the same local setup. Compare low-cap outputs with the archived Vulkan arm, including prompt hashes, stop, token count and decoded text; report any mismatch. Do not pool these counts with those from the archived hardware, or extend conclusions to the CUDA/XGrammar stack without running it at both cap levels.
- Primary result: exact optional value, valid omission, valid wrong value and invalid output, with all 64 requests as denominator for each arm. Report paired 112→336 transitions, especially outcomes of 112-cap invalid rows, and any violation of terminal outputs remaining unchanged. Report full-record exactness separately. The longer cap is not treated as a guaranteed remedy.
- No optional ordering, prompts, dataset filtration, or endpoints may be changed after seeing the new outputs. The two smoke runs are kept separate from full-run outputs.
