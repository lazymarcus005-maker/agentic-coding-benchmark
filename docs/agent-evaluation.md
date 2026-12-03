# Coding agent evaluation (experimental)

## Mock end-to-end test

```bash
python3 -m unittest tests.test_agent_eval -v
python3 -m benchmark.runner.agent_eval --case BUG-002 --agent mock \
  --command 'python3 scripts/mock_agent.py {prompt_file}'
```

Expected: BUG-002 resolves; the mock agent is deterministic and **not** an LLM.

## Connect a trusted CLI

```bash
python3 -m benchmark.runner.agent_eval --case BUG-002 --agent my-agent \
  --command 'my-agent --task-file {prompt_file} --workdir {workspace}'
```

The command is split into argv with shlex, without a shell. The CLI must support a noninteractive invocation and write the repair into `{workspace}/applications/sample-api/app.py`. Placeholders: `{prompt_file}`, `{workspace}`, `{case_id}`. This is a generic adapter, not an assertion that Codex/OpenCode/ZCode use these exact flags.

## Evaluator behavior

- Each case uses fresh temporary directories.
- Agent sees application code and task, but not tests or dataset.
- Only the allowlisted application file is copied to evaluator.
- Evaluator checks build, defect-specific FAIL_TO_PASS, and regression PASS_TO_PASS.
- Nonzero agent exit or unchanged application counts as unresolved.
- Output JSON contains result and execution times.

## Security and benchmark validity

This is filesystem separation, **not a security sandbox**. A locally running agent process can access the host unless additionally restricted. Run only trusted agent CLIs. For untrusted agents, use an OS/container sandbox with network and mount restrictions.

Tests are still present in this public repository and are not truly hidden. Do not claim this is a leak-resistant blind benchmark. A future release should keep evaluator-owned tests in a private repository or service.

CLI usage and token/cost capture differ by provider; generic integration does not yet establish validated native Codex, OpenCode, or ZCode adapters.
