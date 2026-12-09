# Events and API versioning

Describe every interface in a machine-readable contract before implementing it, use one event envelope, design consumers for at-least-once delivery, and make breaking changes visible. This extends [API and infrastructure design](api-and-infrastructure.md).

**Baseline control:** [BL-58](../baseline/index.md#bl-58-versioned-interface-contracts) (checked in review).

## Contracts first

- Synchronous HTTP APIs: **OpenAPI 3.1** in `specs/openapi.yaml`.
- Messages and events: **AsyncAPI 3.0** in `specs/asyncapi.yaml`. Version 3 separates channels from operations (`send` and `receive`), which maps cleanly to queues, topics and subscriptions.
- Return errors as **RFC 9457** Problem Details (`application/problem+json`).

Lint both specifications in the check command with [Spectral](https://github.com/stoplightio/spectral), using a small ruleset for naming, descriptions, error shape, pagination and security schemes:

```sh
npx @stoplight/spectral-cli lint specs/*.yaml
npx @asyncapi/cli validate specs/asyncapi.yaml
```

Pin the tool versions (`@stoplight/spectral-cli@<version>`) in the project's `package.json` rather than fetching the latest each run.

## One event envelope: CloudEvents

Wrap every event in **CloudEvents 1.0** (a graduated CNCF project, native to Azure Event Grid): `id`, `source`, `type`, `specversion`, `time` and `datacontenttype`, plus the `traceparent` extension to carry the trace ([observability](../cloud/observability.md)). Publish versioned domain events (`com.example.order.placed.v1`), never internal database rows, so a table refactor does not break every consumer.

## Design for at-least-once delivery

No broker gives exactly-once processing end to end; a consumer that crashes after acting but before acknowledging will see the message again.

- **Idempotent consumers:** deduplicate on the event `id` (or a business key) in a durable store. Broker duplicate detection helps but is not enough on its own.
- **Bounded retries, then a dead-letter queue:** exponential backoff with jitter, a retry limit, an alert on the dead-letter queue and a documented replay procedure.
- **Transactional outbox:** when a change updates the database and publishes an event, write both in one local transaction (an outbox table) and relay the outbox to the broker, so state and events cannot diverge.
- **Ordering only when required:** strict ordering (for example Service Bus sessions) limits concurrency; use it only where the business rule needs it.

## Versioning and deprecation

- Pick one style across the portfolio and enforce it with Spectral: a major version in the path (`/v1/`) or an `api-version=YYYY-MM-DD` parameter, as Microsoft's REST guidelines use.
- Never make a breaking change inside a released major version.
- Block accidental breaks in CI by comparing with `main`: `oasdiff breaking origin/main:specs/openapi.yaml specs/openapi.yaml --fail-on ERR`. The oasdiff CLI is Apache 2.0.
- Announce removal with the `Deprecation` header (RFC 9745) and the `Sunset` header (RFC 8594), and link to the migration notes.

## Sources

Read on 2026-12-09.

- [OpenAPI Specification](https://spec.openapis.org/oas/latest.html) and [AsyncAPI 3.0](https://www.asyncapi.com/docs/reference/specification/v3.0.0).
- [CloudEvents](https://cloudevents.io/) and Azure Event Grid [CloudEvents support](https://learn.microsoft.com/en-us/azure/event-grid/cloud-event-schema).
- IETF [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) (Problem Details), [RFC 9745](https://www.rfc-editor.org/rfc/rfc9745) (Deprecation header) and [RFC 8594](https://www.rfc-editor.org/rfc/rfc8594) (Sunset header).
- Microsoft [REST API guidelines](https://github.com/microsoft/api-guidelines) and [asynchronous messaging options](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/messaging); [Zalando RESTful API guidelines](https://opensource.zalando.com/restful-api-guidelines/).
- [Spectral](https://github.com/stoplightio/spectral) and [oasdiff](https://github.com/oasdiff/oasdiff).
