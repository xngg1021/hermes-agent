# Hermes Agent · The other side of the balance sheet

**Independent maintenance fork** · [中文](README.zh-CN.md) · [Evidence and counting rules](docs/downstream/RECORD.md) · [License scope](LICENSE-APPLICATION.md)

**Lyomenos licensing.** [SLL 1.0](LICENSE) covers authorized new Lyomenos contributions. [Hermes MIT](LICENSES/MIT-NousResearch.txt) and separate component notices still apply to their respective material. The [pre-adoption snapshot](LICENSE-HISTORY.md) keeps its existing grants.

In its [announcement of a $90 million round](https://nousresearch.com/a-note-on-our-fundraise), Nous Research says it has “always delivered more with less.” Further down the page, the company identifies one of its suppliers: “Thousands of contributors have since helped build it.”

We can account for a small part of the difference.

On September 16 we [reported a Windows gateway outage](https://github.com/NousResearch/hermes-agent/issues/112628). The machine had kept quiet for **two hours and thirty-three minutes**. On October 29 we [reviewed the proposed recovery patch](https://github.com/NousResearch/hermes-agent/pull/112638#issuecomment-6491572956) and documented four problems. One was particularly economical: on our reading of the patch, it would recover a gateway the operator had deliberately stopped.

Seventeen days later, [triage pointed us back to the same proposal](https://github.com/NousResearch/hermes-agent/issues/112628#issuecomment-6898117881). At the December 18 check, the only ordinary comment on [the PR](https://github.com/NousResearch/hermes-agent/pull/112638) was still ours. GitHub showed no formal reviews or inline comments. The proposal remained open. We are glad the proposed restart behavior did not ship through that PR.

The service we received, at no charge, was a referral to our own work.

## How a ticket acquires an afterlife

The [unified gateway tracker](https://github.com/NousResearch/hermes-agent/issues/134889) closed on October 21. On November 3 we filed a new report about the terminal session picker. Its [reply](https://github.com/NousResearch/hermes-agent/issues/148413#issuecomment-6615283192) began: “Tracked in #134889.” The tracker had closed thirteen days before we reported the problem.

Between October 22 and December 16 we found **[653 distinct issues](docs/downstream/tracker.csv)** with that opening and a matching Argus marker. The [last example](https://github.com/NousResearch/hermes-agent/issues/159231#issuecomment-7657321011) is dated December 12. A closed thread can still be updated. In our case, a contributor had put the three actionable entries in [another tracker, LC-51 through LC-53](https://github.com/NousResearch/hermes-agent/issues/143547#issuecomment-6365457002). The reply supplied the old address and none of the three references.

Upstream [added pagination](https://github.com/NousResearch/hermes-agent/pull/152645). In v1.0.6 the [gateway returns the next cursor](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/gateway/session_listing.py#L168-L175). The [terminal picker requests 200 stored sessions](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/ui-tui/src/components/activeSessionSwitcher.tsx#L386-L394) and never reads that cursor. A reader with 201 eligible sessions can appreciate the distinction between a feature in the release and a feature in the product. The history has not been erased. The picker has stopped looking.

## Who gets to sign off

On September 19, [one author changed the global compaction default](https://github.com/NousResearch/hermes-agent/pull/115986) and merged the change 59 minutes and 18 seconds later. A million-token window that had compacted at 500,000 would now compact at 256,000 by default. GitHub shows no discussion, formal review or inline comment on that PR. We [challenged the choice](https://github.com/NousResearch/hermes-agent/issues/125235). The [reversal](https://github.com/NousResearch/hermes-agent/pull/126064) cited both reports and landed less than 19 hours after ours. The correction was quick. Our cost challenge arrived after users had already inherited the decision.

We checked every upstream `main` merge in the seven complete UTC days of December 10–16, 2026. The records answer several different questions.

| Public event | Count | What GitHub records |
|---|---:|---|
| [Merged to main](docs/downstream/merges.csv) | 1,155 | 742 shared an author and merger login. One merger field was unavailable. |
| Same-login, zero formal reviews and zero review threads | 193 | On 157 of these, only Bot accounts left ordinary comments through merge time. |
| Native auto-merge enabled | 13 PRs | 16 enables, three disables. All 13 show `c2h5oh` as the enabling account. [Example](https://github.com/NousResearch/hermes-agent/pull/170146). |
| [Closed without direct merge](docs/downstream/closures.csv), all base branches | 820 | 479 self-closures by User accounts, 149 Bot self-closures, 191 closures by a different User account and one unresolved actor. |

`teknium1` was the recorded merger on **778** PRs, including **374** of the same account’s own. On **117** of those, there were no formal reviews or review threads and the only ordinary comments through merge time came from Bot accounts. The same login closed 177 unmerged PRs, 147 by other accounts. **None of the 13 native auto-merge records names `teknium1` as the enabler.** A login identifies the account, not the hand or software operating it. Private review is outside the record.

Every identified Bot closure in this sample concerned its own PR. Calling all 820 rejected contributions would be convenient and wrong. One [contributor withdrew a Windows fix to free a PR slot](https://github.com/NousResearch/hermes-agent/pull/98425#issuecomment-6266539141). Another [received co-author credit through a different PR](https://github.com/NousResearch/hermes-agent/pull/90148#issuecomment-7573737229). The repository assigned both original proposals the same disposition. A closure count makes a remarkably poor changelog.

### One issue, one character

On April 27 `teknium1` closed [#10232](https://github.com/NousResearch/hermes-agent/issues/10232), a complaint about attribution. On May 17 at 04:55:16 UTC, [a reply to another complaint](https://github.com/NousResearch/hermes-agent/issues/27266#issuecomment-4469388638) pointed readers back to #10232 and #17688. **34 minutes and 46 seconds later**, `teknium1` changed the title of #10232 to a single period. The body now reads `.` too. The timeline identifies the title editor, not the body editor.

We cannot settle the copying allegation from those records. We can report that the link still works. It takes the reader directly to the punctuation.

## The stable release had an exceptions policy

Nous [announced the end of beta](https://x.com/NousResearch/status/2130395444509323555) on December 8. The [1.0.0 release](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.0) advertises roughly 5,345 merged PRs since 0.23.0 and says about half were plugin catalog entries. It also names two waived tests. In the [first seven 1.0 releases](docs/downstream/waivers.csv), five disclosed waivers covering **eleven test legs**: seven manual and four automatic. Those are not eleven confirmed defects.

The most useful release note is in [the waiver code](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/scripts/releases/waiver.py#L1-L17). For eligible test failures the gate can proceed without a rerun. A publisher must explicitly accept automatic waivers; a failed build does not qualify. Upstream deserves credit for publishing the exceptions. A user deciding whether to update Windows still needs the result of the replacement test on the build they are about to install. The word *stable* does not supply it.

## An A for privacy. Read the examiner’s footnotes.

On November 25, Teknium [wrote](https://x.com/Teknium/status/2125535756005544305): “Glad to see we get an A for respecting user privacy in Hermes :)” The [25-project static audit](https://github.com/millZach/ai-agent-telemetry-audit/blob/ac22cc8bb0b5ad9c660381dde4fae52d18f2ade1/README.md#L33-L57) did give Hermes an A, alongside two other projects. In [the very report that awarded it](https://github.com/millZach/ai-agent-telemetry-audit/blob/ac22cc8bb0b5ad9c660381dde4fae52d18f2ade1/audits/hermes.md), section 2 describes reads outside the workspace and section 6 flags the FAQ. The [official number-one claim](https://x.com/NousResearch/status/2052904761087729897) we could substantiate was about OpenRouter token volume. Neither source declares Hermes the sole winner of a security and privacy contest.

The [v1.0.6 FAQ](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/apps/docs/content/en/reference/faq.md#L56-L59) says: “Hermes Agent does not collect telemetry, usage data, or analytics.” The [defaults](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/hermes_cli/config_defaults.py#L2270-L2274) support a narrower and more useful sentence: shared metrics collection and sending are **off by default**. With consent, the [sender includes a persistent random agent ID](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/apps/docs/content/en/developer-guide/relay-shared-metrics.md#L1223-L1243); [deleting an already sent package requires an operator](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/apps/docs/content/en/developer-guide/relay-shared-metrics.md#L1334-L1344). The difference between *does not* and *does not by default* takes two words. The project has a whole appendix for it.

Our [Windows report](https://github.com/NousResearch/hermes-agent/issues/97898) describes a directory search that triggered iCloud Photos downloads at roughly 53 MB/s. We asked for a repository, not a local copy of the photo library. The transfer went **to the PC**. On macOS, our [catalog report](https://github.com/NousResearch/hermes-agent/issues/161554) concerns local file reads for cache invalidation. Disabling login adoption and declining telemetry answer different questions from “Which files may the program open?” The same distinction applies to [background inference](docs/downstream/PRIVACY.md), [provider storage](https://github.com/NousResearch/hermes-agent/issues/164199) and the [Portal contract](https://portal.nousresearch.com/terms). We have no evidence that Nous received those photos or credential files.

On the Mac we checked, the shared-metrics outbox was empty. The local usage ledger nevertheless recorded background review, title generation and command assessments. These features have different controls. An empty analytics queue answers a question about analytics, not a question about which model can see a conversation.

On the commercial side, [Portal §12.3(c)](https://portal.nousresearch.com/terms) reserves permissions over covered data for third-party use, while §§12.3(d) and (e) limit that grant. [Privacy Mode](https://portal.nousresearch.com/privacy) has exceptions and does not bind every downstream service. A contractual right is not a log of an actual transfer. Our objection is that the user has to reconcile the FAQ, the routing guide and two contracts to understand the scope of a checkbox.

## Why keep a fork

The [16 issues we filed](docs/downstream/CASES.md) include fixes worth keeping. We also have an outage we paid for, reviews we supplied and a queue we cannot prioritize. The MIT license gives us the one control the issue tracker cannot: we can decide what runs on our machines.

For this fork, we want a release decision attached to the user’s original task. Can the operator stop the gateway and have it stay stopped? Can the picker recover session 201? Does opting out prevent the particular read or transfer named on the screen? These are [acceptance criteria](docs/downstream/PRIVACY.md#acceptance), not claims that this branch already passes them.

[All records and methods](docs/downstream/RECORD.md) · [Release tickets](docs/downstream/release-tickets.csv) · [Privacy and data flows](docs/downstream/PRIVACY.md) · [Our public participation](docs/downstream/participation.csv)
