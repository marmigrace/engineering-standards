# Threat model: <system or change>

Last reviewed: YYYY-MM-DD · Owner: <name> · Trigger: <new trust boundary | internet-facing endpoint | higher data classification | authentication change | third-party integration>

## 1. What are we working on?

<!-- Scope in two or three sentences, then a data flow diagram with trust boundaries. -->

```mermaid
flowchart LR
  user([User]) -->|HTTPS| api[API]
  subgraph boundary [Cloud subscription]
    api -->|managed identity| store[(Storage)]
  end
```

## 2. Assets and data classification

| Asset | Classification | Where it lives |
| --- | --- | --- |
| <asset> | Public / Internal / Confidential / Restricted | <store> |

## 3. What can go wrong, and what are we doing about it?

| ID | Element or flow | STRIDE | Threat | Mitigation | Status | Verified by |
| --- | --- | --- | --- | --- | --- | --- |
| T-01 | User → API | S | <threat> | <control> | Open / Mitigated / Accepted | <link to test, policy, IaC or check> |

A threat is **Mitigated** only when "Verified by" links to a test, policy, IaC resource or CI check. Otherwise it stays **Open**.

## 4. Accepted risks

| ID | Why accepted | Review by |
| --- | --- | --- |

## 5. Did we do a good enough job?

<!-- What was not examined, who reviewed it, and when it is next due. -->
