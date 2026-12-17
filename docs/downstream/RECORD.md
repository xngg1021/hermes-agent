# What the counters count · 统计口径与原始链接

[English](../../README.md) · [中文](../../README.zh-CN.md) · [All our reports](CASES.md) · [Privacy](PRIVACY.md)

**Snapshot:** December 18, 2026, UTC+08. Event dates below use UTC. The unit is a GitHub record, not a person, a distinct defect or a unit of economic output. This is a census of the stated windows and filters, not a lifetime audit. Reopening, edits, permissions and search indexing can change live results.

## A week of decisions

| UTC | Into main | Same account | Same, zero reviews/threads, bot comments only | Auto-merge enabled PRs | Closed unmerged, all bases | Bot self-closures |
|---|---:|---:|---:|---:|---:|---:|
| 2026-12-10 | 154 | 145 | 24 | 1 | 131 | 23 |
| 2026-12-11 | 272 | 99 | 26 | 3 | 115 | 21 |
| 2026-12-12 | 140 | 118 | 32 | 0 | 154 | 35 |
| 2026-12-13 | 83 | 80 | 20 | 0 | 89 | 24 |
| 2026-12-14 | 105 | 97 | 17 | 0 | 93 | 14 |
| 2026-12-15 | 269 | 92 | 21 | 6 | 133 | 16 |
| 2026-12-16 | 132 | 111 | 17 | 3 | 105 | 16 |
| **Total** | **1,155** | **742** | **157** | **13** | **820** | **149** |

These columns overlap. Read them across, not as an addition. For instance, enabling native auto-merge on one’s own proposal is both an enable event and a same-account merge. The figures cover documentation, tests and plugin entries as well as runtime changes. This is a count of visible decisions, not a quality score.

### The merge account

[merges.csv](merges.csv) contains the result of `repo:NousResearch/hermes-agent is:pr is:merged base:main merged:YYYY-MM-DD` for December 10–16. We paged each day, checked the actual merge date, deduplicated by number and compared the set with the independent review pass. Of 1,156 merges to all branches, one had a different base. One record, [#158712](https://github.com/NousResearch/hermes-agent/pull/158712), lacked a `mergedBy` value. A close actor is not a substitute for that missing field.

`same_login` requires non-null identical author and merger logins. In that group, 193 records have zero GitHub reviews and zero review threads. We read ordinary comments for that subset, retaining only those dated no later than the merge. For 157, all such comments were from GitHub Bot accounts. Another 30 show only the author or author plus bots, and six show a different non-Bot account. The CSV links those comments. `not-sampled` means this comment classification was outside the subset. User accounts can also automate actions. We cannot observe a private review or identify the person, script or agent behind every User action.

The one account `teknium1` accounts for 778 recorded main merges, 374 same-login merges, and 117 of the 157 bot-only cases above. This is substantial concentration of public signing authority. The case for publishing the second sign-off on high-impact changes stands without calling every merge automated.

### The automation record

We looked for GitHub’s native enable, disable, queue and merge events in the filtered timeline, checked pagination, then verified the 13 enabled cases against REST PR metadata. Sixteen enable events and three disables concern thirteen distinct merged PRs. `c2h5oh` appears on every enable. On December 15, [#170146](https://github.com/NousResearch/hermes-agent/pull/170146) went from enable to merge at 15:36:26 → 15:36:30 UTC, and [#170147](https://github.com/NousResearch/hermes-agent/pull/170147) at 15:36:30 → 15:36:35. That interval is not the total time available for review. Native enablement does not identify every external automation path or prove that the client did no prior testing.

### The closure account

[closures.csv](closures.csv) uses `repo:NousResearch/hermes-agent is:pr is:closed is:unmerged closed:YYYY-MM-DD` over the same days, **without** a base restriction. Count the latest visible `ClosedEvent`, not the last commenter. Of 820 distinct PRs, 479 were closed by their own User account; 191 by another User account, including one bot-authored proposal; 149 by the same Bot account that opened them; [one](https://github.com/NousResearch/hermes-agent/pull/164245) had no attributable close event. Recorded close event times differ from `closedAt` by at most two seconds when both exist. [A formatting example](https://github.com/NousResearch/hermes-agent/pull/167122) illustrates why a bot count is not a count of people rejected. `hermes-seaeye` accounted for 147 of the 149, `dependabot` for two.

`teknium1` appears as closer 177 times, 147 on other accounts’ proposals. Reasons varied. [#90148](https://github.com/NousResearch/hermes-agent/pull/90148#issuecomment-7573737229) points to credit in another PR. [#115203](https://github.com/NousResearch/hermes-agent/pull/115203#issuecomment-7570992294) cites removed tests. [#128163](https://github.com/NousResearch/hermes-agent/pull/128163#issuecomment-7570988403) cites an overlapping change. A separate, earlier [withdrawal for lack of PR slots](https://github.com/NousResearch/hermes-agent/pull/98425#issuecomment-6266539141) is not part of this week. Neither rate nor motive can be inferred by dividing 820 by 1,155: these are distinct cohorts with different branch filters.

## How the queue loses information

- **The full stop.** [#10232](https://github.com/NousResearch/hermes-agent/issues/10232) concerned a copying allegation. GitHub’s timeline records `teknium1` closing it on April 27 and renaming it on May 17 from *Genuine Question: Did We Just Witness the World's Most Sophisticated "Ctrl+C, Ctrl+V"?* to `.`. At inspection the body also read `.`. A title event establishes who changed the title; we do not assign a body edit from it. At 04:55:16 UTC on May 17, 34 minutes and 46 seconds before the title edit, a [reply in a separate attribution discussion](https://github.com/NousResearch/hermes-agent/issues/27266#issuecomment-4469388638) referred readers to that thread and [#17688](https://github.com/NousResearch/hermes-agent/issues/17688). Whether the allegation was justified is a separate question. A persistent link is only as useful as the explanation it still points to. The interval establishes order, not intent.
- **The gateway.** [#106742](https://github.com/NousResearch/hermes-agent/pull/106742) was a same-account merge with 184,316 additions and 48,158 deletions. The public snapshot shows 415 review records and 512 review threads, with zero reviews in the `APPROVED` state. Calling this “zero review” would erase the work of the reviewers. The governance question is who accepted the migration risk and which user journeys they checked.
- **The tracker.** [tracker.csv](tracker.csv) starts with 672 search matches for `repo:NousResearch/hermes-agent is:issue created:2026-10-22..2026-12-16 "Tracked in #134889" in:comments`. We checked the visible comment lists, opening text and issue-specific `argus:v1 item=` marker. Exactly 653 distinct threads met the strict rule by December 16. The [first](https://github.com/NousResearch/hermes-agent/issues/142839#issuecomment-6331139345) and [last](https://github.com/NousResearch/hermes-agent/issues/159231#issuecomment-7657321011) fell after the [October 21 closure](https://github.com/NousResearch/hermes-agent/issues/134889). We found no intervening reopening. Of those threads, 516 were open and 137 closed. The marker is not proof of a bot author: 649 comments came from a User account, four from a Bot account. The [community ledger](https://github.com/NousResearch/hermes-agent/issues/143547#issuecomment-6365457002) records the three cases behind [our own referral](https://github.com/NousResearch/hermes-agent/issues/148413#issuecomment-6615283192).
- **A regression with an actual explanation.** On November 9 [#150978](https://github.com/NousResearch/hermes-agent/pull/150978) merged. [#151871](https://github.com/NousResearch/hermes-agent/issues/151871) described multiple oversized Telegram attachments turning into a single warning. [The follow-up](https://github.com/NousResearch/hermes-agent/issues/151871#issuecomment-6744192536) traced how the second warning was lost. This is the kind of receipt we want on a closed issue.

## The first seven 1.0 releases

| Release | Published UTC | Tag commit | Manual | Automatic | Disclosed scope |
|---|---|---|---:|---:|---|
| [v1.0.0](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.0) | 2026-12-08 | [2e0157dd93](https://github.com/NousResearch/hermes-agent/commit/2e0157dd930767521e3f9ed1a7f61a7b59a0576d) | 2 | 0 | Python E2E and Windows x64 signed update. The notes attribute them to harness issues; they say the app updated and relaunched. |
| [v1.0.1](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.1) | 2026-12-11 | [1432f26bd6](https://github.com/NousResearch/hermes-agent/commit/1432f26bd6df5474ce36fb3c77acf4555de283c7) | 0 | 0 | No matching waiver statement in the notes. |
| [v1.0.2](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.2) | 2026-12-11 | [750c82d8c6](https://github.com/NousResearch/hermes-agent/commit/750c82d8c6ea29fe0d431cd71d4baef86692eb64) | 5 | 0 | Desktop Linux, Windows install/update and three signed-package paths. The notes distinguish a timing problem and driver errors from product failure. |
| [v1.0.3](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.3) | 2026-12-12 | [0d1146454c](https://github.com/NousResearch/hermes-agent/commit/0d1146454c1f98757ec420f14ab480c29dc8367e) | 0 | 1 | Desktop Linux 9/10. |
| [v1.0.4](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.4) | 2026-12-14 | [3158e0779a](https://github.com/NousResearch/hermes-agent/commit/3158e0779add50282a6fa69e16e4eb2a26a9a623) | 0 | 2 | Desktop Linux 1/10 and 9/10. |
| [v1.0.5](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.5) | 2026-12-16 | [e84079c395](https://github.com/NousResearch/hermes-agent/commit/e84079c39520fd83a678a41cbeaab2c01dc4c114) | 0 | 0 | No matching waiver statement in the notes. |
| [v1.0.6](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.6) | 2026-12-16 | [bfc3c81caa](https://github.com/NousResearch/hermes-agent/commit/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0) | 0 | 1 | Windows install/update crash-test leg. The notes also describe a mobile push repair. |

[waivers.csv](waivers.csv) lists the text of every `Published with waived test:` and `Published with auto-waived test:` entry in these seven release descriptions. These are disclosures, not a complete census of CI failures or separate product defects. 1.0.2 explicitly points to a [test driver correction](https://github.com/NousResearch/hermes-agent/pull/167971). A harness failure can be a good reason to waive. It also leaves a perfectly reasonable question for the publisher: where is the passing replacement on the shipped build?

The linked runs for [1.0.3](https://github.com/NousResearch/hermes-agent/actions/runs/49016509751), [1.0.4](https://github.com/NousResearch/hermes-agent/actions/runs/49287489874) and [1.0.6](https://github.com/NousResearch/hermes-agent/actions/runs/49910796165) report `failure`. The first two run heads equal the corresponding tag commits. The 1.0.6 linked run used `0da37ebc7a11`, whereas the tag resolves to `bfc3c81caa28`. The [run head is one commit ahead of the tag](https://github.com/NousResearch/hermes-agent/compare/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0...0da37ebc7a115b0393d9fe40f6ed57e8e629e9ff); the sole changed file is a plugin catalog entry. We attribute the waiver to the release note and do not transfer the workflow verdict between revisions. Under the [v1.0.6 policy](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/scripts/releases/waiver.py#L1-L17), eligible test failures can be waived within a run. The publisher must accept them; build failures and loss of all qualifying platform update coverage have separate blocking rules. This code describes the later policy; we do not apply it retroactively to 1.0.0.

[release-tickets.csv](release-tickets.csv) contains all 27 matches for `repo:NousResearch/hermes-agent is:issue "v1.0.0" in:title created:2026-12-08..2026-12-16`. Thirteen were open; ten closed as completed, three as duplicate and one as not planned. Six of the ten completed records had zero ordinary comments by the REST counter. A timeline link can still exist. [#167786](https://github.com/NousResearch/hermes-agent/issues/167786#issuecomment-7610310424) names the replacement PR and the shipping version. [#166441](https://github.com/NousResearch/hermes-agent/issues/166441) was open with no ordinary comment at inspection. The filter includes feature requests, excludes problems whose titles omit the version, and cannot measure a defect rate.

## Limits and corrections

[CASES.md](CASES.md) accounts for every report in [participation.csv](participation.csv). [PRIVACY.md](PRIVACY.md) distinguishes an observed effect, a documented option and a contractual permission. We publish the evidence needed to contest the analysis. We do not publish private traces. A change of state after this cutoff is a reason to append a dated correction, not to overwrite the original observation.

本页按不同时间窗分表。自动合并的启用记录、同账号合并和机器人关单分别统计。工单讨论区没有文字回复时，时间线仍可能关联修复。发行说明里的豁免条目按测试任务计算。同一原因可能影响多项测试。升级时应当核对实际发给用户的版本与替代验收记录。
