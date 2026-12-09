# AI gateways and guardrails

Put one controlled layer between applications and model providers, check inputs and outputs deterministically before relying on probabilistic filters, and keep prompts out of logs by default.

**Baseline controls:** [BL-56](../baseline/index.md#bl-56-gateway-limits-and-prompt-logging) (checked in review) and [BL-45](../baseline/index.md#bl-45-ai-spend-limits) (spend limits).

## One way out to the models

Route model calls through one gateway, or for a single small app one client module, never provider keys and endpoints scattered through the code ([BL-41](../baseline/index.md#bl-41-pinned-model-ids)). The layer provides:

1. caller authentication, with Entra ID or managed identity where the provider supports it;
2. per-caller token rate limits and budgets;
3. model routing with fallback on 429 and 5xx responses;
4. caching only where it is safe (see below);
5. structured, redacted logs and token metrics.

## Choosing a gateway on a small budget

| Option | Fits | Watch for |
| --- | --- | --- |
| Azure API Management **Consumption** | Low-volume routing, authentication and call-rate limits; it includes a free monthly call allowance | The `llm-token-limit` and `llm-emit-token-metric` policies are **not** available on Consumption; they need a classic or v2 tier, which bills by the hour even with no traffic |
| [LiteLLM](https://docs.litellm.ai/) proxy (MIT) | Many providers, per-key budgets, fallbacks and OpenTelemetry, in one container (for example Azure Container Apps scaled to zero) | You run and patch it; pin the image by digest |
| [Envoy AI Gateway](https://aigateway.envoyproxy.io/) (Apache 2.0) | Kubernetes estates and reference designs | Needs Kubernetes and Envoy Gateway; heavy for a small runtime |

Keep API Management GenAI policy designs as infrastructure code you can deploy for a demo and destroy afterwards; do not leave a v2 or Developer instance running.

## Guardrails: deterministic first, then classifiers

1. **Deterministic checks first** (cheap and testable): input length limits, JSON schema validation of structured output, allow-lists of tools and parameters, and PII detection with [Microsoft Presidio](https://github.com/microsoft/presidio).
2. **Model-based filters second**, for user-facing apps: Azure AI Content Safety categories and Prompt Shields for jailbreak and document attacks. API Management's `llm-content-safety` policy can apply them at the gateway, including on the Consumption tier.
3. **Know the limits.** Filters catch obvious jailbreaks, known injection patterns and harmful content. They do not reliably stop business-logic abuse, domain-specific errors, encoded attacks or an over-privileged tool call. Permissions and approval gates ([production agents](production-agents.md)) are the real boundary. Test thresholds on your own prompts before switching a filter to block mode; false positives on ordinary technical text are common.

Exercise guardrails with a red-team suite such as `promptfoo redteam` or Microsoft [PyRIT](https://github.com/Azure/PyRIT); both are free tools, but the model calls they make are not.

## Logging and caching

- **Log metadata by default:** request ID, caller, model, input and output token counts, latency, status and the guardrail decision. Not the prompt or completion.
- **Full prompt logging is opt-in:** scrub personal data and secrets first, send it to a restricted store, and keep it for 7 to 30 days.
- **Partition any cache** (exact or semantic) by tenant and permission scope. A semantic cache shared across users can return one user's answer to another.

## Spend caps at two levels

Set a budget or hard limit on every provider account and a per-key token or dollar limit in the gateway. Together they turn runaway loops and abuse (OWASP LLM10:2025, unbounded consumption) into a refused request instead of a bill. See [FinOps](../cloud/finops.md#ai-workloads).

## Sources

Read on 2026-12-09, Microsoft pages through Microsoft Learn.

- Microsoft [AI gateway in Azure API Management](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities), [policy reference](https://learn.microsoft.com/en-us/azure/api-management/api-management-policies#ai-gateway) (tier support) and [gateway feature comparison](https://learn.microsoft.com/en-us/azure/api-management/api-management-gateways-overview) (token limits not on Consumption).
- Microsoft [Azure AI Content Safety](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/overview).
- OWASP [Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/); NIST [AI 600-1 Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) (July 2024).
- [LiteLLM](https://docs.litellm.ai/), [Envoy AI Gateway](https://aigateway.envoyproxy.io/) and [Presidio](https://github.com/microsoft/presidio) documentation.
