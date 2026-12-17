# Which license applies to Lyomenos?

Lyomenos is an independently maintained fork of [Hermes Agent](https://github.com/NousResearch/hermes-agent). The English [Source Lineage License 1.0](LICENSE) (SLL 1.0, `LicenseRef-Source-Lineage-1.0`) applies to the **new Lyomenos layer** described below. It does not replace the [upstream MIT license](LICENSES/MIT-NousResearch.txt). This is a component-by-component allocation, not a choice of either license for the whole repository.

## Boundary and scope

The last snapshot before adoption is [`75233aeaef773efa8b05f7bc9c29d0af06fb4df2`](https://github.com/xngg1021/lyomenos/tree/75233aeaef773efa8b05f7bc9c29d0af06fb4df2). The first application is the direct child on Lyomenos `main` that adds this notice and the unmodified SLL text. See [history](LICENSE-HISTORY.md), [lineage](SOURCE-LINEAGE.md) and the [machine-readable record](SLL-APPLICATION.json).

| Material | Terms |
|---|---|
| Material already in the baseline, including the editorial, both audit homepages and `docs/downstream/` as then published | Keep its existing terms. The former default was MIT. Existing exceptions, attributions and independently valid grants survive. |
| Hermes material, including later imports, merges and cherry-picks from upstream | Its supplied license, normally MIT. Keep the original notices. A merge date, filename or committer does not change the source. |
| Original, protectable additions first supplied for Lyomenos from the application commit onward | SLL 1.0, only for rights the relevant licensor owns or may license and actually offers on these terms. This includes the new application and provenance documentation, the new licensing passages and future original code, tests and documentation on that basis. |
| Separately licensed components, third-party code, quotations, images, data and contributions under other authorized terms | Their own applicable rights and notices. No additional grant is inferred. |

For the adopting maintainer’s original contributions, the project account `xngg1021` offers SLL 1.0 only to the extent authorized. Other authors retain their rights. A pull request, account name or repository role alone proves neither authorship nor authority to relicense. For new submissions to this fork, see the [contribution policy](https://github.com/xngg1021/lyomenos/blob/main/CONTRIBUTING.md#license). Earlier submissions are not converted by merging them later.

In a mixed file the distinction follows the protected expression, not the file. An unchanged upstream function stays under its existing terms. A new, independently licensed Lyomenos addition in the same file does not convert that function. Where provenance or permission is uncertain, record the uncertainty and resolve it before redistributing the affected part. A more specific authorized notice governs its identified material only.

## Redistribution

- For the combined distribution, pass on the applicable licenses, notices, disclaimers and relevant lineage. Accurately indicate modifications. See SLL §§3–4 and 6 for its conditions when relying on the SLL grant.
- Keep the Nous Research copyright and permission notice with copies or substantial portions of the MIT software. Keep component notices, including the [Apache 2.0 license](plugins/security-guidance/LICENSE) and [NOTICE](plugins/security-guidance/NOTICE) for the identified material and the [achievements license](plugins/hermes-achievements/LICENSE).
- The Python distribution expression `MIT AND Apache-2.0 AND LicenseRef-Source-Lineage-1.0` lists terms applicable to different included material. It does not impose all three licenses on each file. Separately distributed components retain their own metadata and terms. Check the contents of the artifact actually being redistributed.
- The root SLL text is a faithful copy under §20. Its local LicenseRef does not claim an SPDX assignment or OSI approval. It is not an automatic offer of later versions. These scope notes do not amend the license.

No ownership is claimed in facts, methods, abstract designs, unprotected material or independent implementations as such. Neither a right to publish upstream material nor an additional license for a new contribution transfers ownership. This notice does not restrict rights available independently of SLL.

## 中文说明

Lyomenos 从上述分界提交之后，对有权授权且明确按 SLL 1.0 提供的原创增量采用该许可。原有 Hermes 材料保留 MIT 等原许可。此后同步的上游代码仍按来源适用原许可。旧版首页和审计资料已经有效授出的权利继续有效。混合文件按内容来源区分。第三方组件及引文保留原有权利和声明。整个仓库不提供 MIT 与 SLL 任意二选一的授权。中文说明便于阅读，SLL 以未改动的英文正式文本为准。
