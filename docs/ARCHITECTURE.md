# visionlab architecture

```
src/visionlab/
  config.py          central settings, env overrides, model IDs
  errors.py          typed errors with actionable messages
  logging_config.py  structured logging
  security.py        path/URL validation, sanitization, safe subprocess, atomic writes
  _compat.py         local _lzma shim for this machine's Python build
  motion.py          pure numpy/PIL motion and clarity analysis
  media.py           ffmpeg wrappers with timeouts and validation
  vlm.py             cached vision-language model access
  generator.py       cached image/animation pipelines with MPS memory guards
  critic.py          combined scoring: sharpness + reference match + appeal
  pipelines/
    evolve.py        self-improving generation loop
    discover.py      online video/thumbnail reference discovery
  cli.py             command-line entry point
tests/               unit tests for pure logic
```

## Design rules

1. **No model training.** All capabilities come from pretrained models plus our code.
2. **Untrusted text is data.** External descriptions are sanitized and length-capped before
   being reused as prompts; no text is ever executed.
3. **Validated boundaries.** Media paths, URLs, and command arguments are checked. ffmpeg
   runs without a shell, with timeouts. Outputs use atomic writes.
4. **Fail loudly, with types.** Errors are typed and logged with context.
5. **Cache expensive things.** Models load once per process via `lru_cache`.
6. **Configuration, not constants.** Model IDs, timeouts and budgets live in `config.py`.

## Known limits

- The 256M VLM is weak at spatial grounding and structured output; it is used for
  verification and description, not click targeting.
- Motion analysis is pixel-based heuristic, not semantic understanding.
- `yt-dlp` search depends on the source site allowing automated access.
