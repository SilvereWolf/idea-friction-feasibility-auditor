# Installation Guide

The project has two equivalent delivery formats:

- `PROMPT.md` works with any model that accepts persistent or system instructions.
- `SKILL.md` works with agents that support the Agent Skills format.

You do not need native skill support to use `/consult`. Before a consequential audit, see [recommended models and reasoning effort](README.md#recommended-model-and-effort).

## ChatGPT

### Project or custom GPT

1. Open [`PROMPT.md`](PROMPT.md).
2. Copy everything inside its `text` code block.
3. Paste it into the Project instructions or custom GPT instructions.
4. Start a chat with `/consult`, followed by the idea or decision.

Use [`QUICK_PROMPT.md`](QUICK_PROMPT.md) if the instruction field is too small.

## Claude.ai

### Claude Project

1. Create or open a Claude Project.
2. Open its Project Instructions.
3. Paste the contents of the `text` block in [`PROMPT.md`](PROMPT.md).
4. Invoke it with `/consult`, `@consult`, or `use consult`.

Project instructions reproduce the full behavior even if the Claude interface does not expose a native skill installer.

## Claude Code

Install as a personal skill:

```bash
git clone https://github.com/SilvereWolf/idea-friction-feasibility-auditor.git ~/.claude/skills/idea-friction-feasibility-auditor
```

Then invoke it explicitly:

```text
$idea-friction-feasibility-auditor Review this proposal: ...
```

To update:

```bash
git -C ~/.claude/skills/idea-friction-feasibility-auditor pull
```

To uninstall, remove only the cloned `idea-friction-feasibility-auditor` directory.

## Gemini Apps

### Gem

1. Create a Gem in Gemini Apps.
2. Name it `Idea Friction & Feasibility Auditor` or `Consult`.
3. Paste the `text` block from [`PROMPT.md`](PROMPT.md) into the Gem instructions.
4. Save it and start prompts with `/consult`.

If custom response instructions are available in your Gemini account, you may paste the compact version from [`QUICK_PROMPT.md`](QUICK_PROMPT.md) there instead.

## Gemini CLI

Gemini CLI supports installing Agent Skills from a Git repository:

```bash
gemini skills install https://github.com/SilvereWolf/idea-friction-feasibility-auditor
```

Verify discovery:

```bash
gemini skills list
```

If Gemini CLI was already running, reload discovered skills:

```text
/skills reload
```

To uninstall:

```bash
gemini skills uninstall idea-friction-feasibility-auditor
```

## Codex and other Agent Skills-compatible tools

### Make `@consult` selectable

A skill description alone does not register a plugin. In a Codex client with plugin support, install this repository as a marketplace and enable its single plugin:

```bash
codex plugin marketplace add SilvereWolf/idea-friction-feasibility-auditor
codex plugin add consult@feasibility-auditor
codex plugin list --marketplace feasibility-auditor --json
```

For a branch or pinned version, add `--ref <branch-or-commit>` to the first command. Check that the selected revision contains [the marketplace](.agents/plugins/marketplace.json). Install from a clean source: the repository root is the package, so a local working copy could include untracked files.

Start a new chat. Type `@`, choose **consult**, and add your decision. The plugin exposes one skill, `consult:feasibility-audit`, which loads the [original auditor](SKILL.md). Select that skill directly if your client shows skills rather than plugins. The CLI and some editors use `$` or `/skills` for direct skill selection. An existing explicit mapping to a custom installation still takes precedence; do not run two audits.

If you only have plain text, use the [full prompt](PROMPT.md) in your project instructions. Typing `@consult` in an unconfigured chat does not install anything. A local plugin does not automatically register in every account or on other devices.

To remove only this plugin and its dedicated marketplace:

```bash
codex plugin remove consult@feasibility-auditor
codex plugin marketplace remove feasibility-auditor
```

### Standalone skill

Use the shared Agent Skills directory when supported:

```bash
git clone https://github.com/SilvereWolf/idea-friction-feasibility-auditor.git ~/.agents/skills/idea-friction-feasibility-auditor
```

For a Codex-specific installation, use:

```bash
git clone https://github.com/SilvereWolf/idea-friction-feasibility-auditor.git ~/.codex/skills/idea-friction-feasibility-auditor
```

Invoke it as `$idea-friction-feasibility-auditor` or with the configured `/consult` wording.

## Local models and other AI clients

1. Open [`PROMPT.md`](PROMPT.md).
2. Copy the content inside the `text` code block.
3. Use it as the system prompt, assistant definition, character instruction, preset, or persistent workspace instruction.

For small context windows, use [`QUICK_PROMPT.md`](QUICK_PROMPT.md). If the client has no persistent-instruction feature, paste the compact prompt at the beginning of a chat.

Evidence checks degrade safely when a model has no browsing or file tools: it must label unsupported claims as assumptions or unknowns rather than fabricate verification.

## Quick verification

### Check the shortcut

Send `@consult Should I spend €40 on a two-week pilot? No browsing or testing.` with **consult** selected. Expect one audit or one decisive question, preserving the budget and restrictions. Sending only `@consult` in a new chat should ask what to assess. “How do I install @consult?”, `me@consult.example`, `@consultant`, and a quoted example should not trigger an audit.

Run `python3 tests/test_consult_plugin.py` to check the package and its link to the original auditor. When Codex CLI is available this also checks a fresh installation in a temporary profile. These checks do not evaluate model behavior.

### Check the standalone prompt

After installation, send:

```text
/consult I want to replace our customer support team with an AI agent.
```

The first response should ask exactly one decisive question, recommend an answer, and wait. It should not immediately produce a large roadmap.
