---
name: mreq-deepdefine
description: "Start a new piece of work from a rough idea in one run: give the expert terms for the request (mreq-terms), sharpen it into what a top expert would do (mreq-pro), then interview, confirm a restatement and write the task document under .mreq/ (mreq-define). Use for /mreq-deepdefine."
argument-hint: "[<request>]"
disable-model-invocation: true
---

# mreq-deepdefine

Run only when the user invoked this skill: typed `/mreq-deepdefine` (any prefix counts), or asked for it by name. If you are reading this file on your own, stop and ask the user to run `/mreq-deepdefine <request>`.

Run three skills in a row on one request, so the user types one command instead of three: `mreq-terms`, then `mreq-pro`, then `mreq-define`. This file holds only the order, and what passes from one stage to the next. Each skill's own SKILL.md holds its rules: follow that file in full.

**Input**: What the user wants, in their own words. It can be vague. When the user gave none, it is their most recent request.

## The three files

- `${CLAUDE_SKILL_DIR}/../mreq-terms/SKILL.md`
- `${CLAUDE_SKILL_DIR}/../mreq-pro/SKILL.md`
- `${CLAUDE_SKILL_DIR}/../mreq-define/SKILL.md`

When your agent's skill list already gives a skill's absolute path, use that path; otherwise use the sibling path above. `${CLAUDE_SKILL_DIR}` is the directory that holds this SKILL.md. Claude Code fills in its absolute path; other agents may leave the variable as written. Then put the absolute path of this SKILL.md's directory in its place yourself, before the first read that uses it: the directory of the path you loaded this file from (Codex gives it in the skill's `<path>`, Grok in the skill list's `Absolute path`, Antigravity in the skill list). Never read a path that still holds `${`. Write every path with `/`, never with `\`, on Windows too.

Read all three files in full before you write anything to the user. Read them as files, in every agent: never start one of them with a skill tool, because only the user can start these skills that way. In each file, the skill-directory variable means that skill's directory, not this one.

- **A file does not exist**: that skill is not installed. Tell the user which skill to install, run no stage, and stop.
- **A read is denied**: do not retry it another way. Give the user the three commands to type in this order: `/mreq-terms <the request>`, with the request filled in, then `/mreq-pro`, then `/mreq-define`. Then stop.

## Stages

1. **Terms.** Follow `mreq-terms`. Its prompt is this skill's Input: the `Prompt:` line of that file holds only a placeholder. Leave out its last line, the one that names the commands to type next.
2. **Sharpen.** Follow `mreq-pro` with no prompt, so it sharpens the rewritten prompt of stage 1. Leave out its last line, the one that names `/mreq-define`.
3. **Define.** Follow `mreq-define` from its first step, with no request, so its request is the rewritten prompt of stage 2. The user invoked it by invoking this skill, so its first paragraph does not stop you. Both replies are in this conversation, so both lists of its section "A request from mreq-pro or mreq-terms" hold: the changes for a reply from mreq-pro, and the changes for a reply from mreq-terms, with the reply of stage 1.

From stage 3 on, `mreq-define` gives every rule to the end of the work: its questions, its confirmation of the restatement, its document, its guardrails, and the skill it runs next.

## Rules

- Never stop between two stages, and never ask the user whether to go on. Write stage 1 and stage 2 one after the other, then start stage 3 in the same turn. The first question the user answers is one that `mreq-define` asks.
- The one exception: a stage's own file tells you to ask the user instead of guessing (you do not know the field well enough). Ask, wait, and go on with that stage after the answer.
- Write the reply of each stage in full, as its file gives it. The next stage reads it: a summary loses the terms, the four answers, or the questions left for the user.
- Put a heading with the stage's name above the reply of stage 1 and of stage 2, so the user can tell them apart.
- Stage 1 and stage 2 write no file and edit no code.
