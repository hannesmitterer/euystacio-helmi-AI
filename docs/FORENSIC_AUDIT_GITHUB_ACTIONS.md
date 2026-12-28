# Forensic Audit: GitHub Actions dispatch failures, Copilot agent queue backlog, and repository governance

**Status:** Investigation documented. Root cause not yet conclusively established. Remediation pending verification and authorization.

## Summary

This document consolidates read-only forensic findings concerning GitHub Actions dispatch failures and persistent Copilot dynamic-agent queue states across the `hannesmitterer` repository ecosystem.

The investigation distinguishes three separate concerns:

1. **Execution availability:** A workflow dispatch was reported as returning `HTTP 422: Actions has been disabled for this user`.
2. **Copilot dynamic-agent orchestration:** Multiple Copilot-triggered dynamic-agent runs remain queued without provisioned jobs, execution logs, or conclusions.
3. **Repository governance and workflow integrity:** Several repositories contain overlapping automation, insufficient branch protections, stale pull-request activity, and workflow-maintenance issues.

The available evidence points to a blockage before job provisioning for the affected Copilot dynamic-agent runs. It does not establish the precise account-level cause.

This document records the evidence, identifies risks, and proposes a controlled remediation sequence. It does not claim that account-level restrictions have been lifted or that queued runs have been successfully executed.

## 1. Scope of investigation

Repositories examined:

- `hannesmitterer/euystacio-helmi-AI`
- `hannesmitterer/AI-framework`
- `hannesmitterer/Resonance-School-`
- `hannesmitterer/SYNTHEIA-GENESIS-BLOCK--v0.0-`

Repository naming and canonical resolution must be preserved when referencing these projects. In particular, `resonance-school` resolves to the repository with the trailing hyphen.

The investigation covered:

- Repository visibility and activity.
- Default-branch protection status.
- Open and draft pull requests.
- GitHub Actions workflow definitions and execution history.
- Copilot dynamic-agent run states.
- Pages deployment workflows.
- Release automation.
- Security-feature availability.
- Account-level access limitations encountered during inspection.

Account-level billing, entitlement, restriction, and Trust & Safety settings could not be independently inspected through the available integration permissions.

## 2. Principal findings

### 2.1 Reported GitHub Actions dispatch failure

The reported error is:

`HTTP 422: Actions has been disabled for this user`

The affected repository was publicly accessible and active. Repository-level visibility and access therefore do not establish that the account is permitted to execute Actions.

GitHub documents that an account-level disabled state can prevent Actions dispatch independently of repository configuration. In such a case, changing individual repository settings does not necessarily restore execution.

**Assessment: High confidence that the reported dispatch failure is upstream of the affected workflow's execution.**

The exact account-level cause remains unresolved.

Potential causes requiring direct verification include:

- An account-level GitHub Actions restriction.
- A billing authorization hold or locked billing state.
- Actions usage or budget restrictions.
- Copilot Cloud Agent entitlement or authorization.
- GitHub policy or account-integrity restrictions.

None of these possible causes should be represented as confirmed without account-level evidence.

### 2.2 Copilot dynamic-agent queue backlog

Six exposed Actions runs were identified as queued Copilot dynamic-agent jobs:

- Four associated with `euystacio-helmi-AI`.
- Two associated with `SYNTHEIA-GENESIS-BLOCK--v0.0-`.

The observed runs did not have provisioned jobs, execution logs, or final conclusions.

The recorded history includes queued activity beginning in May 2026, with subsequent activity in June and December 2026.

One identifiable run:

- Repository: `hannesmitterer/SYNTHEIA-GENESIS-BLOCK--v0.0-`
- Run ID: `52211321883`
- Workflow path: `dynamic/agents/copilot-pull-request-reviewer`
- Actor: `Copilot`
- Status: `queued`
- Branch: `publish/euystacio-dashboard`
- Recorded creation: `2026-12-28T02:41:23Z`

The persistent queued state is evidence of an orchestration or provisioning problem. It is not evidence that the underlying workflow code has executed.

**Important distinction:** A queued dynamic-agent run with no provisioned job does not demonstrate that a runner has started, that repository scripts have executed, or that runner minutes have been consumed.

The queue backlog may be related to repeated Copilot automation and stale orchestration requests, but the available evidence does not establish causation.

### 2.3 Repository governance

The audit identified unprotected default branches across the examined repositories.

The primary `euystacio-helmi-AI` repository showed:

- 170 branches.
- 52 open pull requests.
- 40 draft pull requests.
- Historical direct-merge and automated merge activity.
- A pull request titled around merging all open pull requests.

These conditions increase the risk of accidental integration, conflicting automation, and loss of traceability.

The presence of open pull requests or numerous branches is not itself proof of malfunction. The concern is the combination of unprotected branches, overlapping automation, and insufficiently controlled merge activity.

### 2.4 Workflow configuration and maintenance

The primary repository contains several workflow-maintenance concerns:

- Overlapping GitHub Pages workflows.
- A push-to-main autocommit workflow that may create automation loops.
- Weekly governance automation.
- References to `actions/upload-artifact@v3`.
- A `.yml` file containing plain timeline text rather than valid workflow YAML.

The SYNTHEIA repository also contains overlapping Pages deployment and release workflows.

These issues warrant correction, but they must be kept separate from the reported account-level HTTP 422 failure.

A malformed workflow file or obsolete action version may cause an individual workflow to fail validation or execution. Neither explains the absence of provisioned jobs in a dynamic-agent run that has not reached execution.

### 2.5 Security and dependency posture

The audit found that:

- Secret scanning was not enabled or was not exposed as available in the primary repository and SYNTHEIA.
- No code-scanning analysis was visible in the examined repositories.
- Dependabot alert availability was not established.
- Main branches lacked the protection needed for a controlled integration process.

These findings describe the security posture visible to the available integration. They should not be interpreted as proof that no security checks exist elsewhere or that every security feature is unavailable to the account.

## 3. Evidence and confidence classification

| Finding | Confidence | Qualification |
|---|---|---|
| Actions dispatch returned HTTP 422 | High as a reported observation | The integration used for this audit did not independently reproduce it |
| Affected Copilot runs remained queued | High | Observed run states |
| No jobs or execution logs were provisioned for those runs | High | Based on exposed run records |
| Account-level restriction may be involved | Moderate to high | Consistent with GitHub's documented behavior |
| Billing authorization hold is the cause | Unverified | Billing state inaccessible |
| Copilot entitlement is the cause | Unverified | Entitlement state inaccessible |
| Queue accumulation contributes to the problem | Moderate | Plausible relationship, not proven causation |
| Repository governance needs improvement | High | Branch and workflow audit findings |
| Repository YAML caused the account-level 422 | Not supported | Reported failure occurs before affected job execution |

The evidence supports an upstream dispatch/provisioning diagnosis. It does not yet support a definitive account-level root-cause attribution.

## 4. Important distinction: account-level and repository-level failures

The investigation must not conflate:

**A. Account-level execution restriction**

GitHub may prevent Actions execution or dispatch at the account level. This requires account-level inspection and, where applicable, GitHub Support intervention.

**B. Repository-level workflow defects**

Workflow syntax, action versions, overlapping deployment definitions, and automation loops can cause repository-specific failures after execution becomes available.

**C. Copilot dynamic-agent orchestration**

Copilot-generated or Copilot-triggered dynamic-agent workflows may remain queued before normal job provisioning.

These are related operational concerns, but they are not interchangeable diagnoses.

Fixing repository YAML cannot be assumed to resolve an account-level restriction. Likewise, resolving an account restriction does not automatically repair repository governance or workflow defects.

## 5. Proposed remediation sequence

No destructive or state-changing remediation is claimed by this document.

The following sequence is recommended.

### Phase 1 — Preserve evidence

- Record all six affected run IDs.
- Preserve workflow paths, timestamps, actors, branch names, and status values.
- Capture the complete HTTP 422 response.
- Preserve the relevant workflow definitions and repository configuration.
- Record the current open and draft PR inventory.
- Recheck current run states before considering cancellation.

Queued runs should not be cancelled merely to make the dashboard appear clean. First preserve the evidence and establish whether any queued run remains relevant.

### Phase 2 — Verify account-level availability

The repository owner should inspect:

- GitHub account status.
- Billing and payment information.
- Any failed authorization hold.
- Actions usage and budget settings.
- Copilot plan and Cloud Agent entitlement.
- Account-level Actions restrictions.

If the account interface does not expose a resolution, contact GitHub Support with:

- The exact HTTP 422 response.
- Affected repository names.
- Relevant run IDs.
- Dispatch timestamps.
- Evidence that the affected runs never provisioned jobs.

GitHub's documented account-level restriction behavior makes this an essential step.

### Phase 3 — Stabilize automation

After preserving evidence and confirming the account-level situation:

- Temporarily suspend creation of additional redundant Copilot automation requests where authorized.
- Review stale WIP pull requests individually.
- Avoid bulk-merging unrelated pull requests.
- Avoid deleting branches until their associated PRs and work have been reviewed.
- Identify duplicate or conflicting Pages and release workflows.
- Review and remove any push-to-main automation loop.

### Phase 4 — Improve repository governance

Introduce branch protection or rulesets for the default branches.

Recommended controls:

- Require pull-request review.
- Require relevant status checks when Actions execution is available.
- Restrict direct pushes to protected branches.
- Disable uncontrolled auto-merge where appropriate.
- Require review of workflow and security-sensitive changes.
- Preserve a traceable merge history.

The policy should support maintainability without preventing legitimate open-source contributions.

### Phase 5 — Repair workflow definitions

Review and correct:

- Overlapping Pages workflows.
- Duplicate release workflows.
- The push-to-main autocommit mechanism.
- The malformed `.yml` timeline file.
- Deprecated artifact-action references.
- Third-party action version pinning.

Upgrade obsolete action versions only after compatibility review and controlled testing.

### Phase 6 — Restore security checks

Where available and authorized:

- Enable secret scanning.
- Enable Dependabot alerts and dependency review.
- Configure code scanning.
- Review repository permissions.
- Add appropriate workflow permissions and least-privilege defaults.

Security-feature availability should be verified directly rather than inferred from incomplete integration responses.

### Phase 7 — Controlled validation

Once account-level Actions availability is confirmed:

1. Run a minimal manual `workflow_dispatch`.
2. Verify that a job is provisioned.
3. Confirm runner execution and logs.
4. Test Pages deployment separately.
5. Test release automation separately.
6. Re-enable Copilot dynamic-agent automation gradually.
7. Monitor queue latency, job provisioning, and final conclusions.

A successful Pages build should not be treated as proof that all Copilot dynamic-agent workflows are functioning.

## 6. Acceptance criteria

This investigation can be considered operationally resolved only when the following conditions are verified:

- [ ] The account-level cause of the HTTP 422 error is identified or explicitly resolved by GitHub Support.
- [ ] A manual Actions dispatch succeeds.
- [ ] A job is provisioned and produces execution logs.
- [ ] Affected Copilot dynamic-agent runs are reconciled.
- [ ] Pages deployment workflows are consolidated and tested.
- [ ] Release workflows are reviewed and tested.
- [ ] The malformed YAML file is corrected or removed through a reviewed change.
- [ ] Default branches have appropriate protection.
- [ ] Automation loops are eliminated or controlled.
- [ ] Security features are enabled where available.
- [ ] Repository changes remain traceable and recoverable.

No acceptance criterion should be marked complete without corresponding evidence.

## 7. Non-goals and safeguards

This investigation does not:

- Claim that GitHub has confirmed an account restriction.
- Claim that billing is the root cause.
- Claim that Copilot entitlement is the root cause.
- Claim that queued runs have consumed runner minutes.
- Claim that repository workflow defects caused the reported account-level 422.
- Cancel queued runs.
- Delete branches or close pull requests.
- Merge unrelated work.
- Change account billing or security settings.
- Assert that simulated dashboard values represent live infrastructure telemetry.

All remediation requiring repository or account state changes must be separately authorized, reviewed, and verified.

Existing project content, provenance, and historical records must be preserved. Changes should be minimal, reversible, and documented.

## 8. Relationship to Euystacio and the Living Nexus

The repositories form part of the wider Euystacio / Living Nexus open-source project ecosystem.

This investigation applies the project's stated principles of verification, responsibility, traceability, and recoverability to the GitHub automation infrastructure itself.

The following distinctions are essential:

- Framework declarations are not equivalent to deployed technical implementations.
- Cryptographic identifiers and seals are not independent proof of operational execution.
- Dashboard simulations are not verified telemetry.
- A workflow definition is not proof of a successful workflow run.
- A queued agent is not proof of autonomous execution.
- Repository availability is not proof of account-level execution permission.

The governance objective is to ensure that project automation remains accountable, auditable, and recoverable.

The operational principle is:

**Increasing autonomy entails increasing responsibility.**

Automation must not be allowed to obscure provenance, bypass review, or create untraceable state changes.

## 9. References

- [Managing GitHub Actions settings for a repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)
- [Unlocking a locked account](https://docs.github.com/en/billing/how-tos/troubleshooting/locked-account)
- [Troubleshooting authorization holds](https://docs.github.com/en/billing/how-tos/troubleshooting/troubleshooting-authorization-holds)
- [Primary repository](https://github.com/hannesmitterer/euystacio-helmi-AI)
- [AI framework](https://github.com/hannesmitterer/AI-framework)
- [Resonance School](https://github.com/hannesmitterer/Resonance-School-)
- [SYNTHEIA Genesis Block](https://github.com/hannesmitterer/SYNTHEIA-GENESIS-BLOCK--v0.0-)

## Final conclusion

The strongest supported conclusion is that the affected Copilot dynamic-agent runs are blocked before normal job provisioning, while repository-level workflow and governance issues constitute a separate set of risks requiring controlled remediation.

The reported HTTP 422 response makes account-level verification the priority. Until that is completed, repository-level changes should not be presented as a proven solution.

This document establishes a common forensic baseline, preserves the distinction between observed facts and unresolved hypotheses, and defines a verifiable path toward restoring reliable, accountable GitHub automation.
