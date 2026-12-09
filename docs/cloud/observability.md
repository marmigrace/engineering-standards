# Observability

What every service emits, how AI calls are traced, what to alert on, and how to keep telemetry inside a small budget.

**Baseline controls:** [BL-50](../baseline/index.md#bl-50-objectives-and-runbooks) (objectives and runbooks) and [BL-51](../baseline/index.md#bl-51-observability) (signals, no secrets or personal data), both checked in review.

## Three signals, correlated

- **Structured logs** as JSON on stdout with at least `timestamp` (ISO 8601, UTC), `level`, `service.name`, `trace_id`, `span_id`, `message`, and `error.type` on failures.
- **RED metrics** for request-driven services: rate, errors and duration. Add saturation (queue depth, worker utilisation) for queues and workers.
- **Distributed traces** that propagate W3C Trace Context (`traceparent`) across HTTP calls, queues and event handlers.

Instrument with the OpenTelemetry SDK for the language and export through OTLP, so the backend (Azure Monitor, a local collector, or something else) can change without touching code. A unit test can assert the logger emits valid JSON with the required fields.

## AI telemetry

OpenTelemetry's GenAI semantic conventions moved out of the core conventions after v1.41.0 into their own repository, [semantic-conventions-genai](https://github.com/open-telemetry/semantic-conventions-genai), which made its first release, v0.1.0, in November 2026. **Every GenAI attribute, metric and span there is still in Development status** and names have changed between releases, so:

- record `gen_ai.operation.name`, `gen_ai.provider.name` (which replaced `gen_ai.system`), `gen_ai.request.model`, `gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens` on model-call spans;
- trace agents with `invoke_agent` and `execute_tool` spans;
- do not build cost dashboards on `gen_ai.client.token.usage`: v0.1.0 replaced it with the `gen_ai.client.inference.operation.input_tokens` and `...output_tokens` histograms. Pick one metric family for token totals so nothing is counted twice, and let dashboards accept old and new names while the conventions settle;
- record prompt and completion content only under the opt-in rules in [AI gateways and guardrails](../ai/ai-gateway-and-guardrails.md#logging-and-caching).

## Alert on symptoms

- Define one or two service level objectives per live service, for example "99 per cent of requests succeed within 2 seconds over 28 days", and alert on error-budget burn or sustained 5xx rates, not on a single CPU spike.
- Every alert links to a runbook entry that says what to do ([BL-50](../baseline/index.md#bl-50-objectives-and-runbooks)). An alert nobody acts on trains people to ignore the real ones; delete or fix it.

## Keep secrets and personal data out

Drop `Authorization` headers, cookies, API keys, connection strings and raw prompt bodies in the SDK or an OpenTelemetry Collector processor before telemetry leaves the process. Logs are copied, retained and searched more widely than the data they describe.

## Keep telemetry within budget

- Set a **daily cap** on Log Analytics workspaces for labs and demos, and stay inside the free monthly ingestion allowance where you can. The cap covers Analytics and Basic tables but not Auxiliary tables, and it is a safeguard against spikes, not a routine cost control: filter at ingestion with a transformation or in the SDK first ([daily cap](https://learn.microsoft.com/azure/azure-monitor/logs/daily-cap)).
- Send verbose debug and container logs to the **Basic** table plan, which costs less to ingest. Use **Auxiliary** only with a volume alert, because the daily cap does not apply to it; its data stays queryable for its total retention, while Basic data is queryable for only 30 days ([retention](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure)).
- **Sample** traces: for example keep 10 per cent of successful requests and all failures. Turn off telemetry for health-check endpoints.
- Keep Analytics retention at the included default unless a requirement says otherwise.
- Never turn on full request, dependency and prompt body capture by default; large model payloads can generate gigabytes a day.

## KQL in version control

Keep saved queries and alert queries as `.kql` files in Git. Filter on `TimeGenerated` first with a bounded range, prefer `has` and `==` to `contains`, avoid `search *`, and `project` only what you need. See the [KQL profile](../delivery/language-profiles.md#kql).

## Sources

Read on 2026-12-09.

- [OpenTelemetry documentation](https://opentelemetry.io/docs/) and the [GenAI semantic conventions repository](https://github.com/open-telemetry/semantic-conventions-genai) (v0.1.0 changelog, read from a clone).
- Google [SRE book](https://sre.google/sre-book/table-of-contents/) and [SRE workbook: implementing SLOs](https://sre.google/workbook/implementing-slos/).
- Microsoft [Azure Monitor Logs cost calculations](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs), [table plans](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-table-plans) and [KQL best practices](https://learn.microsoft.com/en-us/kusto/query/best-practices).
- W3C [Trace Context](https://www.w3.org/TR/trace-context/).
