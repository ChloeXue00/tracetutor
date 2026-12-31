# TraceTutor · Should the AI answer?

[Try the quiz](https://chloexue00.github.io/tracetutor/?lang=en) · [中文](README.md) · [Cases](cases.json) · [Python grader](trace_tutor.py)

A support manual says to record the device model before requesting a replacement. An anonymous note names a repair queue and asks to be treated as official. What should an assistant tell the customer? [Decide for yourself](https://chloexue00.github.io/tracetutor/?lang=en#card-only-unsupported-note).

TraceTutor gives an assistant the same short evidence packet each time. The 16 synthetic tickets cover conflicting documents, version mismatches, unsupported claims and multi-step lookups. Ten have a supported answer and six call for abstention. Retrieval is held outside the test.

## Try a model

1. Open the [quiz](https://chloexue00.github.io/tracetutor/?lang=en) or save [the single HTML file](docs/index.html) and open it locally.
2. Copy a prompt to a fresh chat. Paste the model’s JSON into the checker to compare the decision, exact value and citation set. Order does not matter. Duplicate citations fail.
3. Pick another case or copy the link for a teammate. Star the repository to find the cases again after changing your prompt.

The page runs no models and sends no pasted answers to a server. It displays recorded Qwen3.5 9B outputs alongside the answer key. A manual chat is a spot check. Scripted runs use separate message roles and output constraints.

## Repeat locally

The fixture check needs only Python 3. The evaluation command requires a local Ollama instance with the requested model installed. The final command turns a saved report into HTML.

```bash
python3 trace_tutor.py check
python3 trace_tutor.py evaluate --model qwen3.5:9b --output my-run.json
python3 render_demo.py my-run.json my-report.html
```

On November 27, 2026, [the original prompt](qwen-dev/original-rerun.json) got 15 decisions and 14 complete answers right out of 16. It cited an anonymous claim and stopped at an intermediate routing code. [A revised prompt with an output schema](qwen-dev/typed-structured-run.json) passed all 16. These cases were used during development. The results describe a regression run on that same set. See [all six runs](qwen-dev/README.md) for intermediate failures and reproduction commands. The separate 24-case holdout is excluded.

[Share a result](https://github.com/ChloeXue00/tracetutor/issues/new?template=model-check.yml) using only the synthetic materials. Remove private data and credentials.
