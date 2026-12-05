---
name: create-issue
description: Create a GitHub issue, or refine an existing one, from a conversation, a report, a recording or meeting notes. Writes it in the team's ticket structure (Why, In spec, Out of spec, Gates) and sets its Stage, Pillar and Priority.
argument-hint: <optional: a description, a source to read, or #N to refine an existing issue>
---

# Create or refine a GitHub issue

An issue is a ticket. It says what must happen and how anyone will know that it is done. It does not say how to build it.

Two modes:

- **Create**: a new issue from what the person said, or from a source they point to (a recording, meeting notes, a report).
- **Refine `#N`**: bring an existing issue to the structure below, usually to make it Ready. Read the issue and all its comments first. They are a source like any other.

## Stages

Every issue has a **Stage**. The stage decides how much the body must hold.

| Stage | Meaning | Body |
|---|---|---|
| **Proposal** | Someone opened it. The PM has not decided yet if it will happen. | `## Why`, `## What we want` |
| **Roadmap** | It will happen, but later. It is not defined yet. | `## Why`, `## What we want` |
| **Ready** | It is defined and can be started now. | `## Why`, `## In spec`, `## Out of spec`, `## Gates` |

Anyone opens a Proposal. Only the PM moves an issue to Roadmap or Ready. Ask who decides the stage: if the person is not the PM and wants Roadmap or Ready, write the body for that stage, mark the stage in the preview as "for the PM to confirm", and create it as Proposal unless the person says that the PM already decided.

A Proposal or Roadmap issue has no `## Gates` section. Gates are written when the issue becomes Ready.

A Ready issue can hold a point that waits for a person outside the conversation, for example a customer or a different team. Mark such a point at the end of its line, in square brackets:

```markdown
- <the line of In spec> [to be confirmed by <role>]
- G6: <the gate> (check: reviewer) [to be confirmed by <role>]
```

In a gate, the mark comes after the check note. Only the PM decides that the issue is Ready with such a mark. Work on a gate that has the mark waits for the answer.

## Determine the repository

Use the current git repo by default:

```bash
gh repo view --json nameWithOwner -q .nameWithOwner
```

If `$ARGUMENTS` includes a repo reference (e.g., `schemalabz/opencouncil-tasks`), use that instead.

In a multi-repo system, the default can mislead:
- **Cause unknown** (typical bug report) → file where the symptom is observed. The symptom is observed in the thing the reporter looked at — a generated document, a page, an export — so name that artifact and file in the repo that renders it, not the repo that computes its inputs and not the current checkout.
- **Cause known** → file where the fix lands, and cross-link with `owner/repo#N` references. If significant investigation led here, use `create-investigation-issue` instead.
- **The work lands in two repos** → write one issue, in the repo of the main change. The Repo line of the preview names both repos. Each gate names the repo that answers it, in brackets after the check note: `(check: test) [<repo>]`.

The preview states the repo and the reason on one line, so the choice is visible before anything is created.

## Search for related issues

Before drafting, ALWAYS search GitHub for related existing issues and PRs — in a multi-repo system, search every repo of the system, not just the one you're filing in:

```bash
gh search issues "<relevant keywords>" --repo <REPO> --limit 5
gh search prs "<relevant keywords>" --repo <REPO> --limit 5
```

Search with the words of the domain too, in the language of the source. Present what you find with one line each on how it relates, and ask: is this request different, should it change an existing issue (refine mode), or does it replace one?

Only create a new issue if the person confirms that it is distinct.

## Read what the product does today

Before you draft a Ready issue, read how the product behaves today in the area of the request: what each role can see and do, what the product already stores, and which checks already exist. The answer to "do we have this already?" is often yes, and it changes the Why, the scope and the gates.

- Read the main branch of the team remote after a fetch, not the local checkout. The name of that remote is not the same in each repo.
- Read to describe what exists. Do not design the change: that is the work of the plan.
- Tell the person a fact about the product only after you read it. When you could not verify a fact, say "not verified", and keep that mark until you verify it or the person decides without it. A "not verified" fact that a gate depends on is an open question in the preview.

## Read the source

When the person points to a source, read all of it before you draft. When the source links other pages or documents, read the ones that it links directly, list what you did not open, and ask the person if it must be read. Then list what the source settles, as short statements, each with a locator: a timestamp, a line, a comment link.

Give every statement one of three marks:

- **said**: a person in the source states it, or confirms it when asked.
- **inferred**: you concluded it. Nobody said it.
- **open**: the source raises it and does not settle it, or two people disagree. A written proposal that nobody confirms in the source is open too.

Only a **said** statement can become a line of In spec, Out of spec or a gate. An **inferred** or **open** statement becomes a question to the person. Their answer in this conversation is a source too: mark it "said (the person, in this conversation)".

A statement that one person makes and another person corrects later in the source takes the later version. Keep the locator of the correction.

## Gates

A gate names one result that someone can observe or check when the work is done. It is the full statement of that result: the role that acts, the action, and the case. The pull request that closes the issue answers each gate, one by one, with evidence. The reviewer then knows before the review what to look at.

```markdown
## Gates
- G1: <the role, the action and the result, in the words of the person who uses it> (check: preview)
- G2: <observable result> (check: test)
```

Where a gate comes from:

- **Never invent a gate.** Every gate comes from a **said** statement or from the person's answer. An issue with no gate that a person supplied is not Ready.
- When the person cannot say how "done" is recognised, offer two or three candidate results. For each candidate, name the wrong delivery that it catches, and recommend one. The person chooses. A candidate that the person chooses is said, and the preview notes that the wording started as yours.
- A problem that a person already found in an earlier attempt becomes a gate, so that it cannot come back. A problem that you found yourself is a question to the person, not a gate.
- **A gate does not add scope.** When a gate needs a thing that no line of In spec states, or that Out of spec excludes, in this issue or in a dependency, that thing is a question.

What a gate says:

- **A gate says what is true, not how to prove it.** "Tests cover it", "the PR shows screenshots" and "each difference is listed" are evidence or procedure. They are not gates.
- **A gate can fail.** For each gate, ask: which wrong delivery passes this gate? If an empty result, a list of everything, or work that changed nothing passes, the gate is not finished.
- **A gate names the role**, as the product names it: for example the admin of a city, a signed-in reader, a visitor. "A person", "a user" and "the team" are not roles. When the work gives a right to one role only, a gate says which role cannot do it. When a gate is true before the work starts, ask the person: keep it as a guard, or remove it.
- **A gate names the case that it needs**, when the data of a preview or of a test may not hold that case. For a rule about time, role or state, name a case in which the right result and the wrong result differ. Name the case, not a fixture: the author of the pull request prepares the data.

The check note:

- **The check note names the kind of evidence**: `preview` for a result that a person sees in the running app, `test` for a comparison that a machine does better than a person, `reviewer` for a judgement that only a person can make. The note never holds a file path or a test name. Give the person this rule when you ask for the check of a gate.
- Before you word a `test` gate, find the check that the repo already has for this kind of result: a suite, a threshold, a command. Name it in the gate. Write a new pass rule only when none exists, and say so. When the pull request itself adds the expected values, the gate says who confirms them.
- When a gate compares the result with a document that is not public, name the document by where the team keeps it, with no link. Say in the preview who needs access to check the gate.

Format:

- Number gates G1, G2, … and keep the numbers stable when you edit, because PRs refer to them.
- A decision issue has one kind of gate: "the decision is recorded in this issue".
- Use the heading `## Gates` exactly, with two `#`. Tools read it.

## Body formats

**Ready** (feature or task):

```markdown
## Why
<the problem and who has it; the facts that make it worth doing>

## In spec
- <a capability that this issue delivers, in a few words> (G1, G2)
- <in full: a definition, a decision of the person or a reference that no gate states>

## Out of spec
- <what it does not deliver, in product terms; where that belongs, if known>

## Gates
- G1: … (check: …)
```

**A statement is in the issue one time.** A gate holds the full statement of a result. A line of In spec names the capability in a few words and gives the numbers of its gates. Write a statement in full in In spec only when no gate states it. Two statements of one rule drift apart, and the person must read each rule two times.

The Why describes the need, not the single event that showed it. It does not describe internal operations of the team.

`## Out of spec` is never empty. If the person names nothing, ask what a reader could wrongly expect from this issue. If the person still names nothing, read the product and the real inputs for limits and edge cases, and offer them as candidate lines, each with a recommendation.

When the issue adds a stored value, one line of In spec or Out of spec says where the value is visible (a public page, a public API, admin only) and whether it is data about a person.

Add `## Dependencies` only when other work must finish first. List each as `#N` with one clause on what is needed from it. Related work that this issue does not wait for is not a dependency. When a dependency has no issue yet, or the person moves a part of the scope to a new issue, write that issue first, in its own pass of this workflow, with its own preview and its own confirmation. The first issue gets the number after that.

Add `## Examples` when public examples of the thing exist, such as documents that the people concerned publish today. Give links, say which example is the reference for this issue, and add one clause on how each other example differs. Examples show the problem. They do not prescribe the result.

**Proposal or Roadmap**:

```markdown
## Why
<the problem and who has it>

## What we want
<the outcome, in a few lines>
```

**Bug.** A bug report is something a person looked at and found wrong. Its body is the observation:

```markdown
### Where
<what was being looked at: municipality, body, meeting or session — and the document or page>

### What it showed
<as seen, verbatim>

### What it should have shown
<as it should be, verbatim>

### Source
<the reporter's links, screenshots and attachments, pasted as given>
```

Title: the symptom, in the reporter's terms — what was seen and where.

A sentence in the report about what the system must or should do is the reporter naming the expected result: the concrete value goes under **What it should have shown**, and the sentence has no slot. The questions to the reporter are the empty slots, one each.

A bug that becomes Ready also gets `## Gates`. The first gate is usually that the page or document shows what it should have shown.

## Fields, type and labels

The organization may define issue fields. Read them before the preview:

```bash
gh api -H 'X-GitHub-Api-Version: 2026-03-10' orgs/<ORG>/issue-fields \
  --jq '.[] | select(.name=="Stage" or .name=="Pillar" or .name=="Priority") | {id, name, options: [.options[].name]}'
```

- **Stage**: see above.
- **Pillar**: propose one option and give the reason in one clause. The person confirms it.
- **Priority**: the PM sets it. Leave it empty unless the person says that the PM decided it.

If the organization has none of these fields, skip them and say so in the preview.

Set the issue **type** (Bug, Feature or Task), not a type label. A Task is a change that other work needs, and that gives a user nothing new by itself. Add labels only for the area of the product. Fetch the labels first and use only those that exist:

```bash
gh label list --repo <REPO> --limit 50
```

## Writing style

- **Describe the problem, not the solution.** Focus on WHAT needs to happen, not HOW.
- **Leave implementation open.** Never prescribe architecture, patterns, libraries, data models, file paths or specific code changes. A technical task may name the component it is about.
- **Write the issue in English**, whatever the language of the source. Write a term of the domain in its original language, exactly as the source has it. The first time, add a short explanation in English in parentheses: «πρακτικά» (the minutes of a meeting).
- **Use the words of the product.** For each thing, use the word that the product, its docs and the earlier issues use already, also when the source uses a different word for the same thing. Do not introduce a second word for a thing that has a name already. The preview lists each term that the product does not use yet, and the person confirms it.
- **No private people.** An issue is public. A recording or a meeting names employees, citizens and officials: write the role and the organization ("the council support office of the municipality"), not the name. Do not link a private recording, page or document in the body.
- **Keep it concise.** Clear enough for any contributor to pick up, without removing their agency.

Bad: "Implement this using a Redis cache with a 5-minute TTL on the /api/search endpoint"
Good: "Search results for repeated queries could benefit from caching to reduce response times"

## Workflow

### Step 1: Understand

- Decide the mode (create, or refine `#N`) and the type (Bug, Feature, Task).
- Search for related issues and present them.
- Read the source, if there is one, and list its statements.
- Ask who decides the stage, and which stage the body is for.
- For a Ready issue, read what the product does today.

### Step 2: Ask what is missing

Ask the person in rounds. Put all the questions of a round in one message, with the questions that block a Ready issue first. Write each question as a full sentence that names its subject, and give one recommendation when you have one. The person can then answer "agree with 1 to 4".

Ask:

- every **inferred** or **open** statement that a line of the body would need;
- for a Ready issue: what can a person see or do when the work is done? Ask about results, not about how to build them. A decision of the person that is not a result goes into In spec in full;
- for a Ready issue: for each statement of In spec, which gate fails when the statement is not delivered? Check each statement, not each line. A statement with no such gate becomes a question, moves to Out of spec, or leaves the issue;
- for each gate: the role, the case, and the wrong delivery that passes it (see Gates);
- for a stored value that the issue adds: where is it visible, and is it data about a person?
- for a Ready issue: what is out of spec?

When an answer changes a line, read the gates again against In spec and Out of spec. Do not remove or change a line that the person stated because of how you read a later statement. Ask.

Do not fill a gap with a guess, and do not put a guess into the body with a mark such as "[to confirm]". A point that the person can answer is a question. A question that the person cannot answer yet stays in the preview under "Open questions". The issue is not Ready until the question is answered, the point moves to Out of spec, or the PM accepts it as a point that waits for a person outside the conversation (see Stages).

### Step 3: Preview

Show the preview. The parts above and below the body are for the person and are not posted.

```
ISSUE PREVIEW (<create | refine #N>)

Repo: <owner/repo> — <the artifact it renders, or where the fix lands>
Type: <Bug | Feature | Task>
Stage: <Proposal | Roadmap | Ready> <"for the PM to confirm", if the person is not the PM>
Pillar: <option> — <reason>
Priority: <option, or "not set: the PM decides">
Labels: <area labels that exist>
Related: <#N: how it relates>

Title: <title>

Body:
<the body for the stage, in the formats above>

Map (Ready only):
<each statement of In spec → the gate that fails without it, or "In spec only" and why>

Where each line comes from:
<In spec 1, G1, … → the statement, its mark, its locator>

New terms:
<each term of the body that the product does not use yet; "none" if nothing>

Open questions:
<what a person must still answer; "none" if nothing>
```

When this conversation is the only source, "Where each line comes from" lists only the lines whose wording is yours and not the person's.

In refine mode, also show what leaves the old body and where it went, so that nothing is lost without a decision.

Ask for confirmation only when "Open questions" says "none", or when each point that is left waits for a person outside the conversation and has its mark in the body. A "yes" confirms the preview. It never answers an open question, so do not write "a yes also confirms …". Show one preview and ask for one "yes" for each issue, also when two issues depend on each other.

Ask: "Reply **yes** to create, **edit** to change something, or **cancel** to abort."

### Step 4: Create or update

After the person confirms:

```bash
gh issue create --repo <REPO> --title "<TITLE>" --body-file <FILE> --type <TYPE> --label "<label>"
```

In refine mode, the issue body is the current spec, so update the body first and then post one short comment that says what changed. Skip the comment when the issue is new and nobody started work on it. A field that already has a value keeps it, unless the person says to change it:

```bash
gh issue edit <N> --repo <REPO> --body-file <FILE>
gh issue comment <N> --repo <REPO> --body "<what changed, in two or three lines>"
```

Then set the fields, by the ids from the lookup above. The value of a single-select field is the name of the option:

```bash
gh api -H 'X-GitHub-Api-Version: 2026-03-10' --method POST \
  repos/<REPO>/issues/<N>/issue-field-values --input - <<'EOF'
{"issue_field_values":[{"field_id":<stage id>,"value":"Proposal"},{"field_id":<pillar id>,"value":"<option>"}]}
EOF
```

If a field call fails, report the issue URL and the error. Do not create a second issue.

Report the issue URL and the fields that were set.

## Guidelines

- NEVER create or change an issue without showing a preview and getting explicit approval.
- Feature and task titles are concise and imperative; bug titles state the symptom.
- Never invent a gate, a scope line or an answer. Ask.
- An open pull request that works against an issue you refine needs the change comment: its author must learn that the gates changed.
