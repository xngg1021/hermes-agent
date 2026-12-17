# Reports from the receiving end · 工单逐项核对

[English](../../README.md) · [中文](../../README.zh-CN.md) · [Methods](RECORD.md) · [All 54 public entries](participation.csv)

We found 16 issues we filed, one PR and 37 ordinary comments across 29 upstream threads. We checked the account’s paginated public comments against repository search. We excluded unrelated mentions, reactions and private conversations. This is our participation, not a random sample. An open report is not a claim that every version remains broken.

截至北京时间 2026 年 12 月 18 日，13 张自报工单开放，均有标签，均无公开指派人。4 张没有可见普通评论。我们将早期版本的故障与后续证据分开记录。下表中的复验要求不代表本次已经完成运行测试。

| Issue | Filed UTC | State / priority | Subject | Report, disposition or acceptance condition |
|---|---|---|---|---|
| [#97898](https://github.com/NousResearch/hermes-agent/issues/97898) | 2026-08-29 | open · P2 | Cloud placeholders / 云端占位文件 | On Windows 11, searching for a repository coincided with iCloud Photos downloads near 53 MB/s. Test that a metadata walk does not hydrate cloud-only files, and that a timeout ends the child walk. |
| [#102203](https://github.com/NousResearch/hermes-agent/issues/102203) | 2026-09-03 | open · P3 | Streaming / 流式回复 | An in-place output transformation caused the CLI to print the entire answer twice. Check the classic CLI separately from Desktop and TUI. |
| [#103973](https://github.com/NousResearch/hermes-agent/issues/103973) | 2026-09-06 | closed: not_planned · P3 | CJK browser output / 中文编码 | Windows non-ASCII subprocess output could break the browser tool. [Maintainer response](https://github.com/NousResearch/hermes-agent/issues/103973#issuecomment-5567515373) explicitly says duplicate, not fixed. Retest the linked parent case. |
| [#110126](https://github.com/NousResearch/hermes-agent/issues/110126) | 2026-09-13 | open · P2 | Output truncation / 输出截断 | We traced failures across four subsystems. A single retry fix cannot certify every provider and exit path. See the withdrawal below. |
| [#112628](https://github.com/NousResearch/hermes-agent/issues/112628) | 2026-09-16 | open · P3 | Unattended Windows gateway / 静默停机 | Outage, no alert, 2 h 33 min. The [recovery review](https://github.com/NousResearch/hermes-agent/pull/112638#issuecomment-6491572956) also asked for a deliberate stop to stay stopped. The [response](https://github.com/NousResearch/hermes-agent/issues/112628#issuecomment-6898117881) described intent, not a shipped fix. |
| [#125235](https://github.com/NousResearch/hermes-agent/issues/125235) | 2026-09-27 | closed: completed · P2 | Global compaction cap / 压缩上限 | The [reversal](https://github.com/NousResearch/hermes-agent/pull/126064) cites the report. Confirm both the default and an explicit override on upgrade. |
| [#138912](https://github.com/NousResearch/hermes-agent/issues/138912) | 2026-10-15 | closed: completed · P2 | Legacy session / 旧会话迁移 | The reported migration lost model routing choices. [PR #139617](https://github.com/NousResearch/hermes-agent/pull/139617) addressed this class. A route must survive the transition without silently borrowing another profile’s choice. |
| [#140060](https://github.com/NousResearch/hermes-agent/issues/140060) | 2026-10-16 | open · P2 | Rollback / 回滚 | The rollback path could not use a resume hint produced for a different version. Check forward adoption and backward resumption as separate operations. |
| [#146153](https://github.com/NousResearch/hermes-agent/issues/146153) | 2026-10-28 | open · P2 | Compaction history / 压缩次数 | A session that had compacted repeatedly could report zero across restart or resumption. Verify the persisted and live counters at each boundary. |
| [#148413](https://github.com/NousResearch/hermes-agent/issues/148413) | 2026-11-03 | open · P2 | Session picker / 会话列表 | Three contracts: preview, subagent visibility and pagination. The [versioned retest](https://github.com/NousResearch/hermes-agent/issues/148413#issuecomment-7259432843) also checks row identities as the list changes. |
| [#150822](https://github.com/NousResearch/hermes-agent/issues/150822) | 2026-11-07 | open · P2 | Stream cancellation / 取消响应 | The report questions whether a native Gemini stream actually stops when cancellation is requested. The UI returning control is not sufficient evidence. |
| [#156215](https://github.com/NousResearch/hermes-agent/issues/156215) | 2026-11-15 | open · P3 | Cold start / 冷启动 | An enhancement request for adaptive startup allowance in the local Ink gateway. Do not count it as a confirmed bug. |
| [#156216](https://github.com/NousResearch/hermes-agent/issues/156216) | 2026-11-15 | open · P2 | Paused queue / 失联队列 | After an unclean restart, a queue waiting for a decision could display ready. Check that status, instructions and available actions agree. |
| [#161554](https://github.com/NousResearch/hermes-agent/issues/161554) | 2026-11-29 | open · P3 | Catalog fingerprint / 目录缓存 | Local content reads across provider boundaries. No upload of those bytes was shown. See [the data-flow review](PRIVACY.md). |
| [#164198](https://github.com/NousResearch/hermes-agent/issues/164198) | 2026-12-04 | open · P2 | Implicit caching / 缓存口径 | The report disputes describing implicit Gemini caching as a declared 30-minute policy. A predicted warm cache is not a billing receipt. |
| [#164199](https://github.com/NousResearch/hermes-agent/issues/164199) | 2026-12-04 | open · P3 | Provider retention / 服务商留存 | The filing distinguishes omitted request controls, long-generation storage and local error persistence. Provider rules, versions and account settings matter. |

## Our own unmerged PR

We [closed #119112 ourselves](https://github.com/NousResearch/hermes-agent/pull/119112#issuecomment-5858584260) when [#121543](https://github.com/NousResearch/hermes-agent/pull/121543) covered the overlapping retry path. We identified two remaining differences at the time. Our own PR would inflate a naïve rejection statistic. We exclude it from the December closure cohort because it closed in September.

## The part worth keeping

On [#146190](https://github.com/NousResearch/hermes-agent/pull/146190) we [raised three points](https://github.com/NousResearch/hermes-agent/pull/146190#issuecomment-6491185833). The [author responded](https://github.com/NousResearch/hermes-agent/pull/146190#issuecomment-6498797428) and a [third participant reported nine targeted tests](https://github.com/NousResearch/hermes-agent/pull/146190#issuecomment-6501779721) with the limitations stated. This was useful engineering even though the PR was still open. We also posted [a 5,024-run memory study](https://github.com/NousResearch/hermes-agent/issues/5320#issuecomment-5830223844) and contributed twelve comments to [the memory RFC](https://github.com/NousResearch/hermes-agent/issues/143379). These are records of prior work, not newly repeated experiments.

In [the cache discussion](https://github.com/NousResearch/hermes-agent/issues/117915#issuecomment-5857805013), a contributor coupled a numerical objection with “negative-IQ” and “-50 IQ.” The reciprocal of 0.8% is 125. Our comparison should have defined its denominator more clearly. The arithmetic was worth discussing. The insult was the contributor’s, not a corporate statement. In a project that depends on volunteers, the cost of this exchange is the next careful report somebody decides not to file.

我们也主动关过自己的 PR。把“未直接合并”全部翻译成“贡献被拒绝”，第一条反例就是我们自己。追踪系统真正该留下的，是哪些改动已经替代原方案、哪些验收条件仍然悬空。
