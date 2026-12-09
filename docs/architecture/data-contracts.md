# Data contracts, lineage and quality

Treat a shared dataset like a public API: describe it in a versioned contract, check it in CI, record where it came from, and test its quality where it is produced.

**Baseline control:** [BL-58](../baseline/index.md#bl-58-versioned-interface-contracts) (checked in review). For APIs and events, see [events and API versioning](events-and-apis.md).

## One contract format: ODCS

Use Bitol's **Open Data Contract Standard** (ODCS), an Apache 2.0 project of the Linux Foundation's LF AI & Data. Version 3.2.0 is current. One YAML file per dataset (`contracts/<dataset>.odcs.yaml`) holds the schema, meaning, owner, data quality rules, service levels and classification.

The older Data Contract Specification (datacontract.com) still exists, but its tooling, `datacontract-cli`, now reads ODCS, so ODCS is the safer long-term choice.

## Version contracts like APIs

| Change | Version |
| --- | --- |
| Add an optional field with a default; clarify a description | Minor |
| Remove or rename a field; tighten a type; change what an enum value means | Major, with a deprecation window and a migration note |

Validate the schema part with JSON Schema (draft 2020-12) or Avro where the pipeline uses them. Never rename a column silently: downstream consumers break on the next run.

## Check contracts in CI

Run these in the check command ([BL-04](../baseline/index.md#bl-04-one-check-command)):

```sh
datacontract lint contracts/orders.odcs.yaml
# or validate against the published ODCS JSON Schema
check-jsonschema --schemafile odcs-json-schema-v3.2.0.json contracts/*.odcs.yaml
```

Add a breaking-change comparison against `main` when the tooling for your format supports it.

## Lineage: emit OpenLineage events

Each pipeline run emits OpenLineage `RunEvent`s: `START`, then `COMPLETE` or `FAIL`, with the job (namespace and name), a run UUID, and the input and output datasets with their schema facets. To see the graph locally, run [Marquez](https://marquezproject.ai/) in Docker Compose rather than paying for a hosted catalogue.

## Data quality where the data is made

Pick one tool per pipeline:

| Tool | Use when |
| --- | --- |
| **dbt tests** (Apache 2.0) | Transformations are SQL in dbt: `not_null`, `unique`, `accepted_values`, `relationships` |
| **Soda Core** (Apache 2.0) | YAML checks run from CI or Python against a warehouse or files |
| **Pandera** (MIT) | Validating pandas or Polars DataFrames inside Python code and unit tests |
| **Great Expectations GX Core** (Apache 2.0) | You already use it. GX Cloud left public availability on 1 June 2026; GX Core continues as open source with Fivetran as steward. Heavier to set up than the others |

## A catalogue in Git

For a small estate, skip paid catalogues such as Microsoft Purview, which bill continuously for scanning. The folder of ODCS files *is* the catalogue: each records the owner, [classification](../security/sensitive-data.md#classify-before-you-commit), source, retention in days and deletion method.

## Sources

Read on 2026-12-09.

- Bitol [Open Data Contract Standard](https://github.com/bitol-io/open-data-contract-standard) (tag v3.2.0 checked by `git ls-remote`) and [datacontract-cli](https://github.com/datacontract/datacontract-cli).
- [OpenLineage object model](https://openlineage.io/docs/spec/object-model) and [Marquez](https://marquezproject.ai/).
- Great Expectations, [An update for the Great Expectations community](https://greatexpectations.io/blog/an-update-from-great-expectations/), and Fivetran's [stewardship announcement](https://www.fivetran.com/press/fivetran-to-become-steward-of-the-great-expectations-open-source-community-and-gx-core-project).
- [dbt data tests](https://docs.getdbt.com/docs/build/data-tests), [Soda Core](https://github.com/sodadata/soda-core) and [Pandera](https://pandera.readthedocs.io/).
