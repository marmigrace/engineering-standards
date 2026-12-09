# Resilience, backup and recovery

Decide how much loss and downtime each workload can take, back up what cannot be recreated, and prove a restore works. Redundancy is not a backup: replication copies deletions and corruption as faithfully as good data.

**Baseline controls:** [BL-37](../baseline/index.md#bl-37-recoverable-state-and-data) (this page) and [BL-52](../baseline/index.md#bl-52-rollback-and-incident-review) (rollback), both checked in review.

## Give each workload a recovery tier

| Tier | For | Recovery point (RPO) | Recovery time (RTO) | Pattern |
| --- | --- | --- | --- | --- |
| 1 | Reference designs that must show high availability | Minutes | Under an hour | Warm standby or active-active across zones or regions; describe it in the design, do not run it on a small budget |
| 2 | An app people rely on | 1 hour | 4 hours | Pilot light: IaC ready, data replicated, compute started on failover |
| 3 | Labs, demos, documentation sites | 24 hours | 1 to 7 days | Backup and restore: redeploy from Git and IaC, restore the latest backup |

Record the tier and its RPO and RTO in the README or the operations runbook.

## Back up what Git and IaC cannot recreate

- **GitHub is not a backup of itself.** Keep an off-GitHub copy of every repository you would miss: a scheduled script on your own machine that runs `git clone --mirror` for each repository (listed with `gh repo list --limit 200 --json nameWithOwner`) and exports issues with `gh api`. Store the archive encrypted. Running it locally keeps Actions cost flat; a workstation clone plus a monthly mirror covers most failures.
- **Terraform state** lives in a storage account with blob versioning, blob soft delete and container soft delete (14 days or more), never in Git ([BL-35](../baseline/index.md#bl-35-no-committed-state-and-pinned-module-sources)). Every write creates a new version and versions stay until deleted, so add a lifecycle management rule that deletes previous versions after about 90 days, and keep fewer than 1,000 versions per blob ([versioning](https://learn.microsoft.com/azure/storage/blobs/versioning-overview)). With that rule the cost for small state files is negligible.
- **Data stores** use the service's point-in-time restore or backup where the tier offers it. Use locally redundant storage for disposable labs; pay for zone- or geo-redundancy only for state and data you cannot recreate.

## Test the restore, not just the backup

At least once a year, and quarterly for live data, restore one repository mirror to a fresh directory and one state or database backup to a throwaway target. Record how long it took against the RTO. An untested backup is an assumption.

## Practise failure cheaply

Test retries, timeouts and circuit breakers locally before paying for fault injection:

- unit-level fakes that return HTTP 429 and 503 or time out;
- [Toxiproxy](https://github.com/Shopify/toxiproxy) in Docker Compose to add latency or cut connections between the app and its dependencies.

Azure Chaos Studio bills per action-minute while an experiment's actions run ([pricing](https://azure.microsoft.com/pricing/details/chaos-studio/), checked 2026-12-09); price it before using it on a budget subscription.

## A ten-line recovery runbook

Every deployable repository has a short section, in the README or `docs/runbook.md`, with the exact commands to:

1. roll back to the previous release;
2. restore state and data from backup;
3. check health after recovery;
4. find the logs and dashboards that confirm it.

## Sources

Read on 2026-12-09.

- Microsoft [Well-Architected Framework reliability pillar](https://learn.microsoft.com/en-us/azure/well-architected/reliability/) and [Azure Storage soft delete and versioning](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview).
- AWS whitepaper [Disaster recovery of workloads on AWS](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html): the backup and restore, pilot light, warm standby and multi-site taxonomy.
- [Toxiproxy](https://github.com/Shopify/toxiproxy) (MIT).
