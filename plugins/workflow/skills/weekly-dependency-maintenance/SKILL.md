---
name: weekly-dependency-maintenance
description: Process a repository's weekly Dependabot queue. Reuse review-dependency-pr for each bump, carry prior evidence forward, land authorized changes one at a time, verify rollouts, and report new capabilities the team can use. Use when asked to work through a batch or set up a recurring dependency review.
---

# Weekly dependency maintenance

Use `workflow:review-dependency-pr` for evidence on each PR. Use `workflow:merge-pr` for the merge strategy and repository gates. Both are in the same plugin as this skill: invoke each with the PR number. Record the plugin revision in the run record. For a cloud runner, install the `workflow` plugin from `schemalabz/claude-plugins`.

## Start or resume

1. Identify the repository, target branch, reviewer revision, and run mode. The operator can supply a repository, `review` or `land`, and an optional PR list. Default to `review` when the instruction grants no write access. In `land` mode, use the explicit authorization for the named repository and allowed branch updates, PR comments, and merges. A recurring task must get its scope from the operator's configuration. Preserve any required independent GitHub approval.
2. Read the contributor instructions, CI definitions, branch rules, and deployment configuration. Identify which jobs run on bot heads and what can confirm the deployed SHA. Keep production promotion and source control policy changes outside the run unless separately authorized.
3. List all open Dependabot PRs on the target branch, with their heads. Respect a supplied PR list or date range. Link superseded PRs to their replacements. Resume from the saved run record. Compare the replacement against the last reviewed lockfile and reuse evidence only for unchanged packages and call paths.
4. Start or update the run record below. Use an isolated checkout. Verify the runner's Git committer identity before a local rebase or repair commit. Keep one landing in progress for the repository. Before each write, re-read the PR and base refs to catch another run's changes.

On restart, reconcile the saved base, candidate and last action with GitHub before repeating a write. If GitHub already merged the PR, recover the merge SHA and verify the deployed revision. Complete any outstanding staging checks before advancing. If the deployed revision has moved on, report which checks can still be attributed to that merge.

For a carried blocker, record an observable retry condition, such as a changed peer range or access to a test project. Check that condition when the queue opens. Reuse the previous verdict only while the relevant inputs, call paths and failure evidence still apply.

## Process one PR

1. **Review on current main.** Rebase locally first. Invoke `workflow:review-dependency-pr` with the PR number and follow its inventory, baseline, attribution, and capability scan. Reuse prior evidence when the package versions and affected call paths are the same. Keep each old and new SHA in the record.
2. **Run the checks the surface needs.** Use the installed package and real app entry point for behavior. The following table sets a starting point. Add gates for any additional affected surface.

   | Surface | Evidence before merge |
   |---|---|
   | Dev or type-only | Affected tooling or typecheck, plus plugin or peer checks when relevant |
   | Runtime | Existing behavior tests or a focused old-versus-new test against a local stand-in, including a failure case |
   | Major, SDK, or protocol change | Map the migration to actual calls. Exercise request and response behavior. Build and load affected targets. Use a test project when provider access determines compatibility |
   | Build, deploy, framework, or flake | Inspect the changed build path. Build each affected deliverable and boot it. Use a worker with a verified resource budget or a hosted gate that runs the exact build |
   | Group | Attribute failures to specific updates. Identify coupled upgrades and isolate independently landable changes when a subset is blocked |

   When a new fixture fails, run the same fixture on the base before blaming the update. Match the application’s runtime and module loading. A shared failure can expose a fixture error or an existing application defect.

   For npm lockfiles, compare the lockfile dependency problems on the base and candidate. Run `python3 scripts/compare-npm-peers.py <base-checkout> <candidate-checkout>` from this skill's directory with npm on PATH. The command reads both lockfiles without installing packages. It returns exit code 1 for added problems. Trace each added problem to its consumer's declared range. Check related PRs together when they change different members of one SDK family. Recheck the selected combination after splitting a group.

   For a telemetry transport change, check the SDK delivery result as well as the request. Return the documented acknowledgement from a loopback fixture. When authorized, send a distinct synthetic marker through the app on staging and confirm it in the staging telemetry project.

   Run heavy checks serially on a shared workstation. Verify that the resource limit covers the builder processes. For Nix, a client limit alone leaves daemon-spawned builds outside the scope. Use a bounded builder or hosted runner in that case. When a local build skips a credentialed integration, inspect the last successful staging deployment. If its normal build runs that integration, test the local client with synthetic data. Verify the provider receipt or upload summary on the candidate deployment. Keep credentials in their configured environment. Check that the run has authorization for a live paid provider probe before using its credentials.

3. **Land when the evidence is complete.** Prepare narrowly scoped repairs and regression tests locally. For a bare bump, use the platform's rebase operation. Wait for the PR API and fetched Git head to agree. Verify the parent and dependency payload. Push a tested repair to the PR branch with an explicit local and remote ref and an exact lease when rebasing. After an authorized branch update, post the comparison link and describe any code changes. Leave a closed or replaced PR alone and review the new head.
4. **Wait on the exact rebased head.** Confirm that the target branch is still the reviewed base and that applicable CI passed on the candidate. Check the rules again if they changed. Use the merge skill. Squash a single dependency commit. Preserve separate clean repair commits when repository policy permits. Supply the expected PR head to the merge operation. Verify the merge SHA and base afterwards. If the base moved during landing, inspect the actual result before continuing.
5. **Verify the rollout.** When staging auto-deploys, read the build and startup results for the merge SHA. Confirm the live SHA and run the named smoke checks when the bump needs staging evidence. If staging becomes unhealthy, stop the merge queue and report the first failing deployment. A missing pre-merge build still blocks the PR. For production-only checks, record what to verify after a normal release.
6. **Move to the next PR.** Record the outcome. Refresh main and the open queue. If a group disappeared, match its replacement by ecosystem, directory, and group name. Compare its lockfile against the reviewed payload before selecting the next PR. A PR whose own gate fails stays open with a named dependency, failing check, and a way to unblock it. Continue with independent PRs when the base and staging are healthy.

## Run record and report

Keep the record in the workspace or the runner's persistent artifact storage. Save it after each verdict, branch update, merge, and staging gate. Include the review skill revision and a timestamp.

| PR or replacement | Base and reviewed head | Verdict and reason | CI and staging evidence | Merge SHA or remaining gate and retry condition |
|---|---|---|---|---|

Record the observed lessons that may change this workflow. Link each lesson to the PR, command, and result that produced it. When a probe recurs, promote it into the existing project tests or tooling. Keep project-specific checks there. For a change to the shared process, save a replay case with the expected decision, validate the change, and commit it at the skill source. Record proposed changes separately from changes that landed.

Report blockers cleared or carried forward, checks reused, and measured time spent on local builds and on staging. Label missing timings as unknown.

Finish with the landing table and a **New capabilities** section. For each applicable release change, give the old and new versions, what the team can do, the affected call site or workflow, and the evidence. Mark it as shipped automatically, available to adopt, worth a follow-up, or deferred with the blocked bump. Account for every direct bump, including held packages. Group packages with the same outcome. If the release only changes maintenance on this application path, say so. Use primary release sources across the range. Call out measurable removals, new behavior the team can use, and tests or integration work needed to adopt it. Keep this section useful when the queue has no mergeable changes.
