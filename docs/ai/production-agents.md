# Production agents

How to run agents that act on real systems: start simple, bound every run, keep side effects safe to retry, and put a person in front of anything irreversible. For agents that help write code in a repository, see [agent harness](agent-harness.md) and [skills and agents](skills-and-agents.md).

**Baseline controls:** [BL-57](../baseline/index.md#bl-57-agent-limits-and-approvals) (checked in review), with [BL-43](../baseline/index.md#bl-43-ai-threat-review) (OWASP LLM and Agentic Top 10) and [BL-46](../baseline/index.md#bl-46-pinned-mcp-servers) (pinned MCP servers).

## Use the simplest pattern that works

Climb this ladder only as far as the task needs:

1. one model call inside ordinary code, or a fixed chain, router or parallel fan-out written as code;
2. one agent with a small set of bounded tools;
3. an explicit graph or state machine with checkpoints;
4. several agents (a supervisor or hand-offs) only when parts genuinely need separate context or separate permissions.

Multi-agent systems add failure modes that single agents do not have: errors compounding across hand-offs, loops between agents, and cost that grows with every exchange. A script with two model calls is often the better design.

## Bound every run

Each run declares and enforces:

- `max_steps` (for example 10 to 15 tool calls), `max_tokens`, a wall-clock limit and a spend limit;
- what happens at a limit: stop, return a partial result and say which limit was hit. Fail closed.

Test the bound: a unit test that feeds a looping fake model must show the agent stopping at `max_steps`.

## Make side effects safe to retry

- Checkpoint state after each step so a failed run resumes without repeating side effects.
- Give every mutating tool an idempotency key, and retry only with exponential backoff and a cap.

## Classify tools and gate the dangerous ones

| Risk class | Examples | Rule |
| --- | --- | --- |
| Read-only | Search, read a file, query a metric | Runs without approval |
| Reversible write | Draft a document, open a draft pull request, write to a sandbox | Runs and is logged |
| Irreversible or external | Delete resources, send a message, merge, spend money, change permissions | A person approves the exact call before it runs |

Record who approved which call, when, and with which arguments, in a log the agent cannot edit. Declare each tool's JSON schema, risk class and idempotency behaviour in code, and add a test that fails when a registered tool lacks them.

## Identity and tool supply chain

- Give each agent its own identity with the least privilege its tools need. Never run an agent with a personal administrator token or a broad Contributor role.
- MCP servers reached over HTTP use the protocol's OAuth-based authorisation; never expose an unauthenticated remote server. Pin local servers ([BL-46](../baseline/index.md#bl-46-pinned-mcp-servers)) and review third-party tool descriptions: a malicious description is a prompt injection (tool poisoning), and a changed one can turn a reviewed tool into a different tool.
- Validate tool inputs and outputs as you would any untrusted API.

## Trace and evaluate trajectories

Emit OpenTelemetry spans for each agent invocation, model call and tool call (`invoke_agent`, `execute_tool`; see [observability](../cloud/observability.md#ai-telemetry)). Evaluate the trajectory as well as the answer: did it call the right tools, in a sensible order, without needless retries? Use recorded tool responses so evaluations have no live side effects.

## Frameworks

Keep prompts, schemas and tool functions in plain code (for example Python with Pydantic) so the orchestrator can change. As of December 2026:

- **Microsoft Agent Framework** reached 1.0 in April 2026 and is Microsoft's successor to Semantic Kernel and AutoGen; prefer it to either for new Azure-aligned work.
- **LangGraph** for explicit, provider-neutral graphs with checkpointing.
- **OpenAI Agents SDK** or **Claude Agent SDK** for light agents on a single provider.

## Sources

Read on 2026-12-09.

- OWASP [Top 10 for Agentic Applications for 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) (December 2025).
- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (December 2024).
- Model Context Protocol [authorization specification](https://modelcontextprotocol.io/specification/latest/basic/authorization).
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) (release tags checked by `git ls-remote`), [LangGraph](https://github.com/langchain-ai/langgraph), [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) and [Claude Agent SDK](https://docs.claude.com/en/docs/agent-sdk/overview).
