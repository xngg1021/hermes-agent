# Hermes Agent：资产负债表的另一面

**独立维护版** · [English](README.md) · [逐项记录和统计口径](docs/downstream/RECORD.md) · [许可范围](LICENSE-APPLICATION.md)

**Lyomenos 分层许可。** [SLL 1.0](LICENSE) 适用于有权授权并按该许可提供的 Lyomenos 原创增量。Hermes 上游材料保留 [MIT 许可](LICENSES/MIT-NousResearch.txt)，第三方组件沿用各自条款。[此前有效授权](LICENSE-HISTORY.md)继续有效。

Nous Research 在[宣布融资 9,000 万美元](https://nousresearch.com/a-note-on-our-fundraise)时，称自己一向善于用更少的投入交付更多成果。同一篇公告稍后交代了部分投入的来源：“Thousands of contributors have since helped build it.”

这笔账里有一小部分，恰好由我们经手。

9 月 16 日，我们[报告了 Windows 网关的一次停机](https://github.com/NousResearch/hermes-agent/issues/112628)。在整整 **2 小时 33 分钟**里，系统没有发出任何警报。10 月 29 日，我们[审查了别人提交的恢复补丁](https://github.com/NousResearch/hermes-agent/pull/112638#issuecomment-6491572956)，列出四处问题。按补丁当时的逻辑，用户亲手关闭的网关，也有机会享受自动抢救。

17 天后，[分诊系统向我们介绍了这份补丁](https://github.com/NousResearch/hermes-agent/issues/112628#issuecomment-6898117881)。截至 12 月 18 日，[这份 PR](https://github.com/NousResearch/hermes-agent/pull/112638) 仍然开放。GitHub 上没有正式评审和行内评论。讨论区里唯一的普通评论，恰好就是我们那份列出四处问题的审查意见。

上游免费提供了一次转诊。接诊的还是我们自己。

## 工单关闭以后，业务照常营业

[统一网关追踪单](https://github.com/NousResearch/hermes-agent/issues/134889)在 10 月 21 日关闭。11 月 3 日，我们报告终端会话选择器的问题。[分诊回复](https://github.com/NousResearch/hermes-agent/issues/148413#issuecomment-6615283192)的第一句话是“Tracked in #134889”。我们报案时，受理此案的工单已经结案十三天。

我们逐条核对了 10 月 22 日至 12 月 16 日新建的工单，找出 **[653 张不同的 Issue](docs/downstream/tracker.csv)**，回复均以同一句话开头，并带有与本单编号一致的 Argus 标记。[最后一例](https://github.com/NousResearch/hermes-agent/issues/159231#issuecomment-7657321011)出现在 12 月 12 日。旧单关闭后仍可补充记录。至于我们的三个问题，社区贡献者把它们分别编入了[另一张追踪单的 LC-51 至 LC-53](https://github.com/NousResearch/hermes-agent/issues/143547#issuecomment-6365457002)。分诊回复给出了旧地址，三个新编号一个也没给。

后来上游[给网关增加了翻页能力](https://github.com/NousResearch/hermes-agent/pull/152645)。到 v1.0.6，网关[已经能返回下一页游标](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/gateway/session_listing.py#L168-L175)，[终端选择器](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/ui-tui/src/components/activeSessionSwitcher.tsx#L386-L394)仍然只取 200 条已存会话，整份文件没有读取这个游标。第 201 条历史可以好好地躺在数据库里。用户能不能从这个入口把它找回来，另当别论。

## 谁给改动签字

9 月 19 日，[一份 PR](https://github.com/NousResearch/hermes-agent/pull/115986) 改了全局压缩默认值。作者用了 59 分 18 秒合并自己的改动。按该 PR 给出的示例，一百万 token 窗口原先默认在 50 万触发压缩，新上限把触发点提前到 25.6 万。页面上没有普通评论，也没有正式评审或行内评论。我们[质疑了这个数字的依据](https://github.com/NousResearch/hermes-agent/issues/125235)。上游在不到 19 小时后[恢复了原先的默认行为](https://github.com/NousResearch/hermes-agent/pull/126064)，并引用了两份报告。纠错很快。只是到我们开始核算这项改动的成本时，新默认值早已进了主线。

我们核对了 2026 年 12 月 10 日至 16 日七个完整 UTC 日的公开记录。

| 公开记录 | 数量 | 统计口径 |
|---|---:|---|
| [合入主线](docs/downstream/merges.csv) | 1,155 | 742 份 PR 的作者和合并者为同一账号。另有一份缺少合并者字段。 |
| 同账号合并，且正式评审和行内讨论均为零 | 193 | 其中 157 份在合并前及合并当刻，仅有 GitHub 标为 Bot 的账号发表普通评论。 |
| 启用 GitHub 原生自动合并 | 13 份 | 记录共含 16 次开启和 3 次关闭。13 份的启用账号均为 `c2h5oh`。[实例](https://github.com/NousResearch/hermes-agent/pull/170146) |
| [关闭且未直接合并](docs/downstream/closures.csv) | 820 | 所有目标分支合计。普通账号自关 479 份，机器人自关 149 份，其他普通账号关闭 191 份，1 份未能确认关闭者。 |

GitHub 将其中 **778** 次主线合并记在 `teknium1` 名下，**374** 份出自该账号自己。其中 **117** 份既没有正式评审，也没有行内讨论，合并时普通评论区里只有机器人。该账号还关闭了 177 份未直接合并的 PR，其中 147 份由其他账号提交。**上述 13 份原生自动合并记录里，没有一份由 `teknium1` 启用。** 账号名能说明动作归在谁名下，无法说明是谁点了鼠标，或账号背后是否运行了脚本。公开页面也看不到内部评审。

这批记录中，机器人作为关闭者时，关的全是自己开的 PR。[一位 Windows 补丁作者为了腾出提交名额而撤单](https://github.com/NousResearch/hermes-agent/pull/98425#issuecomment-6266539141)，[另一位作者的工作则通过新 PR 获得了共同署名](https://github.com/NousResearch/hermes-agent/pull/90148#issuecomment-7573737229)。两份原提案在 GitHub 上得到相同的结局。拿关单量当交付量，连这两件事都分不开。

### 一个字节的结案陈词

4 月 27 日，`teknium1` 关闭了[署名争议工单 #10232](https://github.com/NousResearch/hermes-agent/issues/10232)。5 月 17 日 04:55:16 UTC，[另一张工单的回复](https://github.com/NousResearch/hermes-agent/issues/27266#issuecomment-4469388638)把读者指向 #10232 和 #17688。**34 分 46 秒后**，`teknium1` 把 #10232 的标题改成了一个英文句点。如今正文也是一个句点。时间线能确认标题的修改者，不能据此认定谁修改了正文。

这些记录不足以裁定抄袭指控。我们可以确认，链接至今有效，读者点进去就能看见那个句点。

## 正式版的例外条款

12 月 8 日，Nous [宣布结束测试期](https://x.com/NousResearch/status/2130395444509323555)。[1.0.0 发行说明](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.0)列出自 0.23.0 起合并的约 5,345 份 PR，并说明约一半是插件目录条目。同一份说明披露了两项测试豁免。从 1.0.0 到 1.0.6，[七个正式版本](docs/downstream/waivers.csv)中有五个披露了豁免，涉及 **11 个测试任务**，其中 7 项人工豁免，4 项自动豁免。一次故障可能影响多个测试任务。

最值得读的发行说明写在[豁免程序](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/scripts/releases/waiver.py#L1-L17)里。符合条件的测试失败后，发布检查可以不重跑就放行。构建失败不享受这项待遇，发布者也必须明确接受自动豁免。上游公开了例外，用户还需要知道另一件事：准备装到自己机器上的那个版本，究竟在哪一次替代测试中通过了原来的验收条件？

## 隐私得了 A。请把评语也印出来。

11 月 25 日，Teknium [在 X 写道](https://x.com/Teknium/status/2125535756005544305)：“Glad to see we get an A for respecting user privacy in Hermes :)” [这份覆盖 25 个项目的静态审计](https://github.com/millZach/ai-agent-telemetry-audit/blob/ac22cc8bb0b5ad9c660381dde4fae52d18f2ade1/README.md#L33-L57)确实给了 Hermes 一个 A，另有两个项目同获 A。给出这个等级的[同一份报告](https://github.com/millZach/ai-agent-telemetry-audit/blob/ac22cc8bb0b5ad9c660381dde4fae52d18f2ade1/audits/hermes.md)，第 2 节记录了工作区以外的读取，第 6 节直接指出 FAQ 的说法有误。我们查到的[官方全球第一宣传](https://x.com/NousResearch/status/2052904761087729897)指 OpenRouter 的 token 用量。

[v1.0.6 的 FAQ](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/apps/docs/content/en/reference/faq.md#L56-L59) 写着：“Hermes Agent does not collect telemetry, usage data, or analytics.” [默认配置](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/hermes_cli/config_defaults.py#L2270-L2274)能支持一句更精确的话：共享指标的采集与发送**默认关闭**。用户同意发送以后，[数据包带有持久的随机智能体标识](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/apps/docs/content/en/developer-guide/relay-shared-metrics.md#L1223-L1243)。用户关掉发送开关并不能撤回已交出去的数据，[服务端删除需要操作人员介入](https://github.com/NousResearch/hermes-agent/blob/bfc3c81caa2837c53baa6930c3c9a458b1c0acc0/apps/docs/content/en/developer-guide/relay-shared-metrics.md#L1334-L1344)。在英文里，写清楚这一区别只需加上 *by default* 两个词。上游为此写了整篇技术附录。

在 [Windows 报告](https://github.com/NousResearch/hermes-agent/issues/97898)中，我们只是要找一个代码仓库，iCloud 照片却开始以约 53 MB/s 的速度下载。数据流向是云端到电脑。另一份[模型目录报告](https://github.com/NousResearch/hermes-agent/issues/161554)涉及本地缓存为了判断是否失效而读取凭据文件内容。用户关掉自动接管登录的选项，仍需单独查明程序会打开哪些文件。[后台推理](docs/downstream/PRIVACY.md)又有自己的开关。[模型服务商的存储规则](https://github.com/NousResearch/hermes-agent/issues/164199)和 [Portal 的合同授权](https://portal.nousresearch.com/terms)也各有适用范围。我们没有证据证明 Nous 收到了这些照片或凭据文件。

我们检查这台 Mac 时，共享指标的待发队列为空。历史用量表里却有后台复盘、标题生成和命令审批等模型任务记录。这些功能各有开关。遥测队列里没有东西，回答不了哪一个模型看过会话这个问题。

[Portal 条款第 12.3(c) 节](https://portal.nousresearch.com/terms)保留了向第三方提供约定范围内数据的权利，后两款另列限制与例外。[隐私模式](https://portal.nousresearch.com/privacy)也未约束所有下游服务。合同授权不能证明某次传输确实发生。我们质疑的是，用户为什么得把常见问题、路由文档和服务条款逐条对照，才能弄明白自己究竟拒绝了什么。

## 我们为什么保留这个 Fork

我们提交的 [16 张工单](docs/downstream/CASES.md)里，有些换来了值得保留的修复。停机损失由我们承担，复现和审查也是我们做的，唯独排期不由我们决定。MIT 许可证允许我们把这项决定权一并拿回来。

我们希望以后每次发布都能回答当初报案的人。用户主动停掉的网关能否保持停机？终端能否找回第 201 条会话？用户拒绝授权后，程序是否真的停止了界面所指的那次读取或发送？这些是本 Fork 的[验收要求](docs/downstream/PRIVACY.md#acceptance)，现有分支尚未逐项验收。

[证据与统计方法](docs/downstream/RECORD.md) · [1.0 工单](docs/downstream/release-tickets.csv) · [隐私与数据流](docs/downstream/PRIVACY.md) · [公开发言索引](docs/downstream/participation.csv)
