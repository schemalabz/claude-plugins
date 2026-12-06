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

## Three rules

Each instruction below is a case of one of these rules. When no instruction fits, apply the rule.

1. **Ask, never guess.** A line of the issue comes from a person: from the source, or from an answer in this conversation. What you concluded, what you found and what you worded yourself is a question until the person answers it. This includes "the same as today", an exception inside a gate, and a line that you want to remove after a later statement.
2. **Verify before you state or ask.** Read the product, its data and the reference before you tell the person a fact, and before you ask a question that the code or the data can answer. When you could not verify a fact, say "not verified" and keep that mark until you verify it or the person decides without it.
3. **A gate must be able to fail.** A gate is useful only when a wrong delivery fails it, on data that exists. A gate that an empty result passes, or that nobody can check, is not finished.

## What an issue holds

### Stages

Every issue has a **Stage**. The stage decides how much the body must hold.

| Stage | Meaning | Body |
|---|---|---|
| **Proposal** | Someone opened it. The PM has not decided yet if it will happen. | `## Why`, `## What we want` |
| **Roadmap** | It will happen, but later. It is not defined yet. | `## Why`, `## What we want` |
| **Ready** | It is defined and can be started now. | `## Why`, `## In spec`, `## Out of spec`, `## Gates` |

Anyone opens a Proposal. Only the PM moves an issue to Roadmap or Ready. If the person is not the PM and wants Roadmap or Ready, write the body for that stage, mark the stage in the preview as "for the PM to confirm", and create it as Proposal unless the person says that the PM already decided.

### The body of a Ready issue

```markdown
## Why
<the problem and who has it; the facts that make it worth doing>

## In spec
- <a capability that this issue delivers, in a few words> (G1, G2)
- <in full: a definition, a decision of the person or a reference that no gate states>

## Out of spec
- <what it does not deliver, in product terms; where that belongs, if known>

## Gates
- G1: <the role, the action and the result, in the words of the person who uses it> (check: preview)
- G2: <observable result> (check: test)
```

- **A statement is in the issue one time.** A gate holds the full statement of a result. A line of In spec names the capability in a few words and gives the numbers of its gates. Write a statement in full in In spec only when no gate states it.
- **Why** describes the need, not the single event that showed it. It does not describe internal operations of the team.
- **Out of spec** is never empty. It says what a reader could wrongly expect from this issue.
- **A gate** names one result that someone can observe or check when the work is done: the role that acts, the action, and the case. The pull request that closes the issue answers each gate with evidence.
- **The check note** names the kind of evidence: `preview` for a result that a person sees in the running app, `test` for a comparison that a machine does better than a person, `reviewer` for a judgement that only a person can make. The note never holds a file path or a test name.
- Number gates G1, G2, … and keep the numbers stable when you edit, because PRs refer to them. Use the heading `## Gates` exactly. Tools read it.
- When the work lands in two repos, each gate names the repo that answers it, in brackets after the check note: `(check: test) [<repo>]`.
- A decision issue has one kind of gate: "the decision is recorded in this issue".

Two optional sections:

- `## Dependencies`, only when other work must finish first. List each as `#N` with one clause on what is needed from it. Related work that this issue does not wait for is not a dependency.
- `## Examples`, when public examples of the thing exist, such as documents that the people concerned publish today. Give links, say which example is the reference, and add one clause on how each other example differs. Examples show the problem. They do not prescribe the result.

**A point that waits for a person outside the conversation**, for example a customer or a different team, gets a mark at the end of its line. In a gate, the mark comes after the check note:

```markdown
- <the line of In spec> [to be confirmed by <role>]
- G6: <the gate> (check: reviewer) [to be confirmed by <role>]
```

Only the PM decides that the issue is Ready with such a mark. Work on a gate that has the mark waits for the answer. When the answer arrives, do a refine pass: remove the mark, change the line if the answer changes it, and name the role of the person who answered and the date in the change comment.

### The body of a Proposal or Roadmap issue

```markdown
## Why
<the problem and who has it>

## What we want
<the outcome, in a few lines>
```

It has no `## Gates` section. Gates are written when the issue becomes Ready.

### The body of a bug report

A bug report is something a person looked at and found wrong. Its body is the observation:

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

### Writing style

- **Describe the problem, not the solution.** Never prescribe architecture, patterns, libraries, data models, file paths or specific code changes. A technical task may name the component it is about.
- **Write the issue in English**, whatever the language of the source. Write a term of the domain in its original language, exactly as the source has it. The first time, add a short explanation in English in parentheses: «πρακτικά» (the minutes of a meeting).
- **Use the words of the product.** For each thing, use the word that the product, its docs and the earlier issues use already, also when the source uses a different word for the same thing. Do not introduce a second word for a thing that has a name already.
- **No private people.** An issue is public. Write the role and the organization ("the council support office of the municipality"), not the name of an employee, a citizen or an official.
- **Links.** Do not link a recording, a page or a document that shows private content to any reader. A link that opens for the team only is permitted when a gate needs that document. Say next to the link who can open it.
- **Keep it concise.** Clear enough for any contributor to pick up, without removing their agency.
- Feature and task titles are concise and imperative. Bug titles state the symptom.

Bad: "Implement this using a Redis cache with a 5-minute TTL on the /api/search endpoint"
Good: "Search results for repeated queries could benefit from caching to reduce response times"

## The work, in order

### Step 1: Prepare

**Decide the mode and the type.** The mode is create, or refine `#N`. The type is Bug, Feature or Task. A Task is a change that other work needs, and that gives a user nothing new by itself. Ask who decides the stage, and which stage the body is for.

**Choose the repository.** Use the current git repo by default (`gh repo view --json nameWithOwner -q .nameWithOwner`), or the repo that `$ARGUMENTS` names. In a multi-repo system, the default can mislead:

- **Cause unknown** (typical bug report) → file where the symptom is observed. The symptom is observed in the thing the reporter looked at — a generated document, a page, an export — so name that artifact and file in the repo that renders it, not the repo that computes its inputs and not the current checkout.
- **Cause known** → file where the fix lands, and cross-link with `owner/repo#N` references. If significant investigation led here, use `create-investigation-issue` instead.
- **The work lands in two repos** → write one issue, in the repo of the main change. The Repo line of the preview names both repos.

**Search for related issues and PRs**, ALWAYS, in every repo of the system:

```bash
gh search issues "<relevant keywords>" --repo <REPO> --limit 5
gh search prs "<relevant keywords>" --repo <REPO> --limit 5
```

Search with the words of the domain too, in the language of the source. Present what you find with one line each on how it relates, and ask: is this request different, should it change an existing issue (refine mode), or does it replace one? Only create a new issue if the person confirms that it is distinct.

**Read the source**, all of it, when the person points to one. When the source links other pages or documents, read the ones that it links directly, list what you did not open, and ask the person if it must be read. Then list what the source settles, as short statements, each with a locator (a timestamp, a line, a comment link) and one of three marks:

- **said**: a person in the source states it, or confirms it when asked.
- **inferred**: you concluded it. Nobody said it.
- **open**: the source raises it and does not settle it, or two people disagree. A written proposal that nobody confirms in the source is open too.

Only a **said** statement can become a line of the body. An answer of the person in this conversation is said too. A statement that one person makes and another person corrects later takes the later version.

**Read what the product does today**, for a Ready issue: what each role can see and do in the area of the request, what the product already stores, and which checks already exist. The answer to "do we have this already?" is often yes, and it changes the Why, the scope and the gates.

- Read the main branch of the team remote after a fetch, not the local checkout. The name of that remote is not the same in each repo.
- Read to describe what exists. Do not design the change: that is the work of the plan. How to build a piece is never a question of the issue.
- When the request names a reference, for example a document that the result must match, check the reference against the data of the product for the same case. List each part of the reference that the product does not hold.
- When the product must produce a text from data, list each value of the text with the place where the product holds it.

### Step 2: Ask

Ask the person in rounds. Put all the questions of a round in one message, with the questions that block a Ready issue first.

How to ask:

- Write each question as a full sentence that names its subject, with one recommendation when you have one. The person can then answer "agree with 1 to 4".
- For a question about what the product shows, show the result of each option for one real case in which the options differ.
- When the person cannot say how "done" is recognised, or names nothing for Out of spec, offer two or three candidates. For a candidate gate, name the wrong delivery that it catches. The person chooses. A candidate that the person chooses is said.
- Give the person the rule for the check note when you ask for the check of a gate.

What to ask, for a Ready issue:

- every **inferred** or **open** statement that a line of the body would need;
- what can each role see or do when the work is done? Ask about results, not about how to build them. A decision of the person that is not a result goes into In spec in full;
- what is out of spec?
- each part of the reference that the product does not hold, and each value of a text with no source, an empty source or two sources;
- each "the same as today" that a line would carry over. Show what the product produces today next to what the request asks for;
- for each part that the product does not produce today: does it apply to more than this issue covers? If yes, propose it as an issue of its own now;
- for a stored value that the issue adds: where is it visible (a public page, a public API, admin only), and is it data about a person? The answer is one line of In spec or Out of spec.

A problem that a person found in an earlier attempt becomes a gate, so that it cannot come back. A problem that you found yourself is a question.

Do not put a guess into the body with a mark such as "[to confirm]". A question that the person cannot answer yet stays in the preview under "Open questions". The issue is not Ready until the question is answered, the point moves to Out of spec, or the PM accepts it as a point that waits for a person outside the conversation.

**A new issue from this one.** When a dependency has no issue yet, or the person moves a part of the scope to a new issue, write that issue first, in its own pass of this workflow, with its own preview and its own confirmation. The first issue gets the number after that.

### Step 3: Check a Ready issue before the preview

Do this check again each time an answer changes a line.

**Each statement of In spec.** Which gate fails when the statement is not delivered? Check each statement, not each line. A statement with no such gate is a question, moves to Out of spec, or stays in In spec in full as a definition or a decision.

**Each gate.** Six questions:

| Question | The gate is not finished when |
|---|---|
| 1. Whose is it? | No person said it or chose it. An issue with no gate that a person supplied is not Ready. |
| 2. Does it state a result? | It states evidence or a procedure: "tests cover it", "each difference is listed". |
| 3. Can it fail? | An empty result, a list of everything, or work that changed nothing passes it. It permits an exception or work by hand that the person did not agree to in a direct question. |
| 4. Who, and in which case? | It says "a person", "a user" or "the team", and not a role as the product names it. It gives a right to one role and does not say which role cannot do it. It states a rule about time, role or state, and names no case in which the right result and the wrong result differ. It names a fixture: the author of the pull request prepares the data. |
| 5. Does it stay in the scope? | It needs a thing that no line of In spec states, or that Out of spec excludes, in this issue or in a dependency. |
| 6. Can somebody check it? | A `test` gate has its own pass rule while the repo has a check for this kind of result already: a suite, a threshold, a command. Name that check in the gate. The pull request adds the expected values, and the gate does not say who confirms them. It compares with a reference that you did not check against the product data. |

A gate that is true before the work starts is a question: keep it as a guard, or remove it.

### Step 4: Preview

Show the body in a block of its own. Put the notes for the person outside that block, so that the person sees where the posted text ends.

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
```

```markdown
<the body for the stage>
```

```
Map (Ready only):
<each statement of In spec → the gate that fails without it, or "In spec only" and why>

Where each line comes from:
<In spec 1, G1, … → the statement, its mark, its locator>

New terms:
<each term of the body that the product does not use yet; "none" if nothing>

Not verified:
<each fact that a line depends on and that you could not verify; "none" if nothing>

Open questions:
<what a person must still answer; "none" if nothing>
```

- When this conversation is the only source, "Where each line comes from" lists only the lines whose wording is yours and not the person's.
- In refine mode, also show what leaves the old body and where it went, so that nothing is lost without a decision.
- When a gate needs a document that is not public, say who needs access to check the gate.

**Fields and labels.** Read the fields of the organization before the preview:

```bash
gh api -H 'X-GitHub-Api-Version: 2026-03-10' orgs/<ORG>/issue-fields \
  --jq '.[] | select(.name=="Stage" or .name=="Pillar" or .name=="Priority") | {id, name, options: [.options[].name]}'
gh label list --repo <REPO> --limit 50
```

Propose one Pillar and give the reason in one clause. The PM sets the Priority: leave it empty unless the person says that the PM decided it. If the organization has none of these fields, skip them and say so. Add labels only for the area of the product, and only labels that exist.

**Ask for confirmation** only when "Open questions" and "Not verified" say "none", or when each point that is left waits for a person outside the conversation and has its mark in the body. A "yes" confirms the preview. It never answers an open question, so do not write "a yes also confirms …". Show one preview and ask for one "yes" for each issue, also when two issues depend on each other.

Ask: "Reply **yes** to create, **edit** to change something, or **cancel** to abort."

### Step 5: Create or update

NEVER create or change an issue before the person confirms the preview.

```bash
gh issue create --repo <REPO> --title "<TITLE>" --body-file <FILE> --type <TYPE> --label "<label>"
```

In refine mode, the issue body is the current spec, so update the body first and then post one short comment that says what changed. Skip the comment when the issue is new and nobody started work on it. An open pull request that works against the issue always needs the comment: its author must learn that the gates changed. A field that already has a value keeps it, unless the person says to change it.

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
