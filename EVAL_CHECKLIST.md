# Kasparro Evaluator Checklist (Internal)

- [ ] Repo name format is correct: `kasparro-agentic-fb-analyst`
- [ ] README has quick start + exact commands
- [ ] Config exists (thresholds, seeds) in `config/config.yaml`
- [ ] Agents separated with clear I/O schema
- [ ] Prompts stored as files (not inline only) in `prompts/`
- [ ] reports/: report.md, insights.json, creatives.json present
- [ ] logs/ or Langfuse evidence present
- [ ] tests/: evaluator tests run and pass
- [ ] v1.0 release tag present
- [ ] PR "self-review" exists

## Additional Quality Checks

- [ ] All agents follow Think → Analyze → Conclude → Reflect pattern
- [ ] Confidence thresholds enforced (>= 0.6)
- [ ] Statistical validation methods documented
- [ ] Creative recommendations are data-grounded
- [ ] Logging captures full reasoning traces
- [ ] Code is modular and reproducible
- [ ] Documentation is complete and accurate
