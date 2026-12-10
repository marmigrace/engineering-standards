# Threat model: <system or change>

Last reviewed: YYYY-MM-DD · Owner: <name> · Trigger: <new trust boundary | internet-facing endpoint | higher data classification | authentication change | third-party integration>

## 1. What are we working on?

<!-- Scope in two or three sentences, then a data flow diagram with trust boundaries.
     Draw it in draw.io and save it beside this file as an editable .drawio.svg
     (File > Export as > SVG, with "Include a copy of my diagram" ticked).
     Show each actor, process and data store and every flow with its protocol. Draw each
     trust boundary as a labelled box, then embed the drawing here:
     ![Data flow diagram with trust boundaries](threat-model-dfd.drawio.svg)
     See the draw.io guide in the engineering standard. -->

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
