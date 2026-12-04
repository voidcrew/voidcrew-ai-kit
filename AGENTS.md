# Working on the Voidcrew AI kit

This repo is the Voidcrew AI kit: rules, skills, docs and tools that set up AI coding
agents for the Voidcrew game codebase (a /tg/station fork, public at
`voidcrew/Voidcrew`). The kit is public (AGPL-3.0, see `LICENSE`) and is meant for
anyone developing for Voidcrew. `README.md` is the guide for people; read it to see how the parts fit.

You are editing the kit, not the game. The game checkout is a separate repo. When you
need to check a claim, read the game code there, but do not change the game from here.

## Layout

- `rules/AGENTS.md`: the rules every agent reads in a game checkout. `install.ps1`
  copies it into each checkout as `AGENTS.md` and replaces `{{KIT}}` with the kit
  path. Every agent loads it in every session, so keep it short and only put rules
  there that apply to most tasks. Details belong in a skill or the vault.
- `skills/<name>/`: one folder per skill. The installer links each folder into the
  Claude Code, Codex and Kimi skills folders.
- `vault/`: docs for game systems, one page per module. Read `vault/_agent-guide.md`
  before editing any page, and `vault/_template.md` for new pages.
- `agents/`: Claude Code subagent definitions, copied into `~/.claude/agents/`.
- `hooks/`: the attribution-blocking hook, its settings snippet and the settings
  merge script.
- `install.ps1`: the installer. `tools/bin/` is its download folder and is untracked.
- `VERSION`: the kit version, printed by the installer. Bump it for each release.

Releases are zips made with `git archive --format=zip --prefix=voidcrew-ai-kit/`, so
they contain only tracked files and no `.git` folder. `.gitattributes` decides the
line endings inside the zip.

## Skills

- `SKILL.md` starts with YAML frontmatter: `name` (same as the folder) and
  `description` (when to use the skill, in one or two sentences; tools use it to
  decide when to load the skill). The body is the procedure.
- Long material goes in `references/` and is linked from `SKILL.md`, so it is only
  read when needed. Scripts go in `scripts/` (or `tools/`).
- Skills are installed as directory junctions, so a path like `../../vault` resolves
  inside the tool's config folder, not the kit. Refer to other kit files through the
  `VOIDCREW_KIT` environment variable (`$env:VOIDCREW_KIT\vault\...`). Paths inside
  the same skill folder can stay relative.
- Scripts target Python 3.11+ with only the standard library plus `bidict` and
  `pillow`. They run from the game checkout's root and find `tools/mapmerge2` by
  walking up from the current directory.
- Verify every typepath, proc and file path you write into a skill against the game
  code, and say when it was verified if it is likely to drift.

## install.ps1

- It must run on Windows PowerShell 5.1: no `&&`, `||`, ternaries or `??`, keep the
  file ASCII with CRLF line endings, and never put double quotes inside arguments to
  native programs (5.1 strips them).
- It must stay idempotent, never touch tracked files in a game checkout, and only
  remove things it can prove it created.
- It must work from an extracted release zip: never run git against the kit folder
  or assume it has a `.git` folder. Git is only for the game checkouts.
- Test changes in a sandbox, never against your real config: fake homes passed with
  `-ClaudeHome`, `-CodexHome` and `-KimiHome` (pass all three), a throwaway checkout
  (`git init` plus an empty `tgstation.dme`), and `-SkipUserEnv`. Run it twice, then
  with `-Uninstall`, both from a clone and from an extracted release zip.

## Never

- No credentials, tokens, API keys, server addresses, hostnames, IPs, database
  details, player data or log excerpts with player names. Not in docs, skills,
  examples or commit messages.
- No paths or habits specific to one person's machine. Use `VOIDCREW_KIT`,
  `$env:USERPROFILE` or the game checkout root.
- No AI attribution in commits or pull requests: no "Generated with" footers, model
  co-author trailers or session links.

## Writing

Plain prose for developers who may be new to agents. Short sentences, concrete
nouns, no hype, no emoji. Say what to do and why in one line each. Prefer a code
pointer (`file:line` or a proc path) over a paraphrase of code.
