# MO Agent Ecosystem: Design v0.1

Draft started 8 Dec 2026, owner Al. Status: **design, nothing built yet.**

## 1. Goal

Al talks to one chat (Greg) every couple of days instead of 7 or 8. Greg calls specialist agents when he needs them, keeps the logs, and shows Al a single summary plus one batch of approvals. Storage stays under control: working files are local, everything is backed up to the NAS with an offsite copy, and old files are cleared automatically.

## 2. Principles

1. **One hub.** Al only talks to Greg. Agents report to Greg, never to Al directly.
2. **Agents on demand.** An agent runs only when Greg calls it. The only scheduled jobs are the ones nobody would ask for (the Janitor and the stats refresh).
3. **Files are memory.** Greg's knowledge lives in files, not in the chat, so starting a fresh Greg is cheap.
4. **One home per kind of information.** No status kept in three places.
5. **Al holds every irreversible action:** publishing, sending, deleting, spending credits and payments. Agents draft and queue. Al approves.
6. **Spend tokens deliberately.** Agents return short results, routine agents run on cheaper models, and nothing runs for show.
7. **Backups never depend on the AI.** They run on Synology software. The AI only checks them and reports.

## 3. How it works

```
                 Al
                  |   (refresh every few days; approvals in Notion)
                Greg  -- orchestrator: Claude Code session in the control folder
       ___________|______________________________
      |           |              |               |
  subagents    sessions      schedules        Notion
  (default)   (big jobs)    (unprompted)    (Al's dashboard)
```

- **Subagent (default):** Greg calls a named agent, it does the job inside Greg's turn and returns only its result. Each agent is set up once as a file in `.claude/agents/` with its job, rules, tools and model.
- **Session:** for long jobs Al may want to steer directly (a website rebuild, lab engineering). Greg starts it, it reports back to Greg when it finishes, and Al can open it.
- **Schedule:** a timed job that writes its result to Greg's inbox. It doesn't talk to Al.
- **"Harness"** = Claude Code itself, the software running all of this. Greg is the **orchestrator** inside it.

## 4. Agent roster (proposed, to confirm)

| Agent | Mode | Job | Can't do without Al |
|---|---|---|---|
| **Greg** (Control) | Hub session | Plans, calls agents, keeps state and log, posts the Notion summary | Anything irreversible |
| LinkedIn | Subagent | Posts, carousels, comment replies, in MM voice | Publish |
| X | Subagent | Threads, posts | Publish |
| YouTube | Subagent | Titles, descriptions, thumbnails brief, playlists, comments (vidIQ) | Publish, edit live videos |
| Short-form (IG / TikTok / Shorts) | Subagent | Cut-downs, captions, scheduling drafts | Publish |
| Newsletter (The Signal, beehiiv) | Subagent | Issue drafts, OG cards | Send |
| Website (Joe) | Session | beehiiv site, demo site | Publish site |
| Podcast (John) | Subagent / session | Episode notes, clips, Riverside | Publish |
| Engineering / Lab (Frank) | Session | Observability lab, demos | Destructive infra changes |
| Design | Subagent | Thumbnails, cards, diagrams, using the producers in `06_Brand_Assets` | n/a |
| Analytics | Subagent + weekly schedule | Stats across all platforms into one table | n/a |
| Janitor | Schedule (every 3 days) | Storage cleanup and backup checks (section 8) | Delete, at first |

Lead generation and ebooks: either they become their own agent or Newsletter and Website absorb them. **To decide.**

## 5. Memory and cadence

**Files Greg runs on** (in the control folder, in GitHub):

| File | What | Size rule |
|---|---|---|
| `CONTROL_STATE.md` | What's live, what's in flight, what's waiting on Al, next actions | Short: about 150 lines, rewritten, not appended |
| `LOG.md` | Append-only record of what was done, by which agent, when | Rolled into `log/YYYY-MM.md` monthly |
| `INBOX.md` | Where scheduled jobs and sessions drop results for Greg | Cleared when Greg processes it |
| `agents/*.md` | Each agent's definition | One file per agent |

**Cadence:**
- **Start a fresh Greg every Monday**, or sooner if he seems slow. On start he reads the state file, the inbox and the Notion approvals. That's all he needs.
- **Every session ends** with Greg rewriting the state file, appending to the log and posting the Notion summary.
- **Al's routine:** open Greg every 2 or 3 days, read the summary, tick approvals in Notion (or in the chat), and give new direction.

## 6. Where information lives

| Home | What goes there |
|---|---|
| **GitHub** (control repo + content repo) | Text only: agent files, state, log, brand standards, producer scripts, final small assets such as thumbnails and cards. Never video. |
| **Notion** | Al's dashboard: Content Calendar, Approvals queue, Status board, Ideas backlog. Agents only post summaries and approval items there; they don't work in it. |
| **Local working folder** | Active projects, working video and audio, client material, passwords and keys. Kept only while live. |
| **NAS `\\asgard`** | Nightly PC backup and the archive of finished projects. |
| **Offsite (encrypted)** | Copy of the NAS backup and archive. |
| **OneDrive / Google Drive** | Only what Al chooses to share or open on the go. Nothing working lives there. |

## 7. Local folder layout (proposed)

C: is the only physical drive (42 GB free of about 925 GB on 8 Dec 2026).

```
C:\MO\
  Control\      Greg's folder, a git repo: state, log, inbox, agents
  Content\      mo-social-assets repo, moved out of OneDrive
  Work\         active projects, one folder per project, video and audio
  Client\       client and other client material: never in cloud drives or Notion
  Scratch\      temporary files, cleared by the Janitor
```

## 8. Backup and cleanup

**Backups (Synology, no AI):**
- **Active Backup for Business:** PC to `\\asgard\pc_backup` every night, keeping versions, **excluding `C:\MO\Client\`**.
- **Client backup:** `C:\MO\Client\` to its own share `\\asgard\client_backup` nightly. That share is **never** in the offsite task (decided 9 Dec 2026: client material stays on PC and NAS only).
- **Hyper Backup:** `pc_backup` and `archive` to **Synology C2** weekly, encrypted on the NAS before upload.
- **New NAS shares to create in DSM:** `pc_backup`, `archive` and `client_backup`.

**Janitor (scheduled, every 3 days):**
1. Find projects marked published in `LOG.md` 14 or more days ago.
2. Copy each to `\\asgard\archive\<year>\<project>` and verify the copy by checksum.
3. Delete the local copy **only after a verified copy exists**. Clear `Scratch\`, render caches and old downloads.
4. Check last night's backup succeeded. Warn if C: is over 80% full.
5. Report to Greg's inbox: what was freed, what failed.

For the first few weeks Al approves each deletion batch. After that it runs on its own.

## 9. Approval gates

| Action | Rule |
|---|---|
| Publish, post, send, schedule live | Al approves each item (one batch is fine) |
| Delete files | Janitor batches, approved by Al until trusted |
| Spend credits (vidIQ, generation tools) | Agent quotes first, Al approves |
| Payments, accounts, passwords | Al only, never an agent |
| Client figures (client) | Database-read or Al-confirmed only, sources labelled |

## 10. Token budget

- Greg runs on the strongest model. Routine agents (Analytics, Janitor, X) run on cheaper ones.
- Agents return a short result (target 20 lines or fewer) and write details to files.
- Greg reads files, not long chat history.
- Scheduled jobs are kept to the minimum.

## 11. Build phases

| Phase | What | Done when |
|---|---|---|
| **0. Storage** | Create NAS shares, set up Active Backup and Hyper Backup, create `C:\MO\`, move repos and work out of OneDrive and Google, free space | Backups green for a week; C: under 80% |
| **1. Hub + pilot** | Greg in the control folder with state, log and inbox; Notion dashboard; two agents (LinkedIn + Analytics) piloted on one Tech Tuesday | One full piece from brief to approved drafts through Greg alone |
| **2. Roster** | The remaining platform agents; Joe, Frank and John report to Greg | Al refreshes only Greg for two weeks |
| **3. Autonomy** | Janitor runs without per-batch approval; old chats archived | Disk steady; old chats retired |

## 12. Open decisions

1. Lead generation and ebooks: own agent, or absorbed.
2. Pilot agent pair (proposed: LinkedIn + Analytics).
3. Greg in claude.ai: retire, or keep only for chats on the phone.

## 13. Decided

| Date | Decision |
|---|---|
| 8 Dec 2026 | NAS is the Synology DS920+ `\\asgard`; finished projects cleared locally after 14 days; encrypted offsite copy: yes |
| 9 Dec 2026 | Greg lives in a new repo at `C:\MO\Control`, outside OneDrive |
| 9 Dec 2026 | All four platforms are active: LinkedIn, YouTube, X, IG / TikTok / Shorts. All four get agents. |
| 9 Dec 2026 | Offsite store: Synology C2 |
| 9 Dec 2026 | Client material (client) stays on PC and NAS only, never offsite |
