# Idea Friction & Feasibility Auditor

A universal `/consult` prompt and Agent Skill to help decide whether an idea deserves a commitment, not just whether it could work.

**Works with ChatGPT, Claude, Gemini, Codex, Claude Code, Gemini CLI, and local models.** Native Agent Skills support is optional: every model can use the full behavior through `PROMPT.md`.

It is designed to resist two common model failures:

1. reflexive enthusiasm that validates weak ideas; and
2. performative skepticism that rejects ideas without helping improve them.

The auditor first states the strongest faithful idea and goal, then asks: Is it sound? Is it worth doing, including benefit, learning, and enjoyment versus cost? Is it worth doing now versus current commitments and alternatives? It retains technical depth, evidence ledgers, steelman reasoning, and conditional verdicts. Clearly flawed or low-value ideas can be dropped, and wrong-time ideas parked, without obligatory experiments.

## Recommended model and effort

For a consequential audit, use the strongest reasoning model available for the task at its highest supported reasoning effort, within your time and cost limits. A lighter model is fine for initial triage. Examples, not a ranking:

- **Anthropic:** [Claude Opus](https://www.anthropic.com/claude/opus) or [Claude Fable](https://www.anthropic.com/claude/fable).
- **Google:** Gemini 4 Neon, Carbon, or Argon ([Google DeepMind model cards](https://deepmind.google/models/model-cards/)).
- **OpenAI:** GPT-6.3 Astra or a supported Sol model ([OpenAI model selection guide](https://developers.openai.com/api/docs/guides/model-selection)). Choose Astra for the most demanding analysis and Sol for a more efficient pass.

Select the model and effort in your client before invoking the skill. Availability and controls vary by client, plan, and version. The skill does not switch models, and stronger reasoning does not make an unsupported claim evidence.

## What it audits

- Software and AI systems
- Products and businesses
- Career and education decisions
- Consequential personal decisions
- Operations and processes
- Research and knowledge systems

## Activation

The mode is explicit-only. Invoke it with:

```text
/consult [your idea or decision]
```

You can also use `@consult`, `use consult`, or `$idea-friction-feasibility-auditor` in environments that support named skills.

## Source-backed PDF report

Ask `/consult <decision> — include a PDF report`. The report shows the verdict, what would change it, the metrics, and what each source actually supports. If a number cannot be verified or responsibly estimated, it is marked Unknown rather than scored.

With Python 3.10+ and the optional PDF dependency installed:

```sh
python3 -m pip install -r requirements-pdf.txt  # use a virtual environment
python3 scripts/render_report.py examples/auditor-review.json feasibility-report.pdf
python3 -m unittest discover -s tests -p 'test_*.py'
```

Start from [the example JSON](examples/auditor-review.json) for a fresh audit. See the [evidence/report contract](references/evidence-and-report.md) and [accuracy evaluation guide](references/accuracy-evaluation.md). Copy-paste-only hosts can provide Markdown if PDF creation is unavailable. The PDF validates structure, not truth.

## Repository contents

| File | Purpose |
| --- | --- |
| `SKILL.md` | Installable Agent Skills-compatible instruction file |
| `PROMPT.md` | Full model-agnostic meta-prompt |
| `QUICK_PROMPT.md` | Compact prompt for small context windows |
| `INSTALL.md` | Platform-specific installation guide |
| `references/domain-modules.md` | Conditional domain-specific audit checks |
| `references/examples.md` | Behavioral examples and edge cases |
| `tests/behavioral-scenarios.md` | Portable manual evaluation suite |
| `agents/openai.yaml` | OpenAI/Codex UI metadata and explicit-only policy |

## Installation

Choose your platform:

| Platform | Fastest setup |
| --- | --- |
| ChatGPT / custom GPT | Paste [`PROMPT.md`](PROMPT.md) into Project or GPT instructions |
| Claude.ai | Paste [`PROMPT.md`](PROMPT.md) into Claude Project instructions |
| Gemini Apps | Create a Gem and paste [`PROMPT.md`](PROMPT.md) into its instructions |
| Claude Code | Clone the repository to `~/.claude/skills/idea-friction-feasibility-auditor` |
| Gemini CLI | Run `gemini skills install https://github.com/SilvereWolf/idea-friction-feasibility-auditor` |
| Codex and compatible agents | Clone the repository to `~/.agents/skills/idea-friction-feasibility-auditor` |
| Local or other models | Use [`PROMPT.md`](PROMPT.md) as the system prompt |

See [`INSTALL.md`](INSTALL.md) for complete instructions, alternatives, verification steps, and uninstall commands.

## Example

```text
/consult I want to build an AI operating system in Obsidian that shares long-term memory across GPT, Claude, and local models. It should learn from outcomes and eventually think like a human.
```

If a missing answer would materially change the verdict, the auditor asks one decisive question and waits. Otherwise, it gives a proportionate assessment, links decision-changing claims to checkable evidence, labels what it could not verify, and gives one verdict and a useful next action. It recommends bounded validation with success/kill criteria only when resolving uncertainty could change the decision and is worth the cost.

## Design principles

- Truth over reassurance
- Decisions over commentary
- Evidence over confidence
- Constructive friction over hostility
- Validation only when its decision value justifies its cost
- Technical rigor proportionate to commitment and downside
- Explicit activation over unwanted interruption

## License

MIT. See [`LICENSE`](LICENSE).
