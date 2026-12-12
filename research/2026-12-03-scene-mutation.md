# 可编辑 PPT 成品变异测试的源码对照

2026-12-02 至 12-03 核查 22 个 GitHub 仓库。20 个测试工具用于研究生成、变异、判分和快照，另有两个与 PowerPoint 直接相关的项目。星数为查询时快照。下载列统计查询时最新 GitHub Release 中所有上传附件的下载次数之和。无附件、无 Release 或接口不可用记为“—”。各生态的安装量、克隆量和累计使用人数均未计入。

| 项目与固定版本源码 | Stars | 最新 Release 附件下载 | 读到的实现 | 取舍 |
|---|---:|---:|---|---|
| [HypothesisWorks/hypothesis](https://github.com/HypothesisWorks/hypothesis/blob/b1841830afc2504199a6f7d2519f6b9db03742d7/hypothesis/src/hypothesis/internal/conjecture/shrinker.py) | 9324 | — | 按同一失败谓词收缩输入，最后留下可重放的反例。 | 适合定位失败的最小改动；本次固定对象和路径直接注入单故障，未接入自动收缩。 |
| [mapbox/pixelmatch](https://github.com/mapbox/pixelmatch/blob/40558aa7a835ce822771b564c88b644b455627df/index.js) | 7042 | — | 逐像素比较，对颜色、透明度、抗锯齿和阈值设有独立处理。 | 适合看最终渲染；仅看像素不能证明底层还是原生矩形。 |
| [dubzzz/fast-check](https://github.com/dubzzz/fast-check/blob/88b9ca81e9155fc33b6cfa29a95b9c6781d61894/packages/fast-check/src/check/runner/PropertyRunner.ts) | 5356 | 4 | 生成器每次交付一个值，runner 等待同步或异步结果，再将结果反馈给迭代器。 | 可复用逐例评分；本项目用同步 Python，省去 JS 运行层。 |
| [google/go-cmp](https://github.com/google/go-cmp/blob/d48f6b5daa4acf1fa41cd641c703d4986c5870f8/cmp/compare.go) | 4686 | — | 比较沿树下行并向报告器推送当前属性路径。 | 复用对象加属性的定位方式；XML 逐节点比较会把等价的文字分段判错。 |
| [rsmbl/Resemble.js](https://github.com/rsmbl/Resemble.js/blob/581c1bb757e3fdd7f151c47ad8ca6eafcce5019a/resemble.js) | 4607 | — | 可指定比较区域或按颜色忽略像素。 | 适合比较指定图形区；不依靠忽略区域让错误通过。 |
| [americanexpress/jest-image-snapshot](https://github.com/americanexpress/jest-image-snapshot/blob/1a9a025c1699e3186b6875020658d2641a7f6984/src/diff-snapshot.js) | 3919 | — | 使用变化像素数或变化比例决定图像差异是否超阈值。 | 渲染用于代表性复核；整页比例容易漏掉很小的箭头。 |
| [stryker-mutator/stryker-js](https://github.com/stryker-mutator/stryker-js/blob/8f24ef0be3a2119fc44ac48bfce58930ab2c9032/packages/api/src/test-runner/run-result-helpers.ts) | 3462 | — | 从失败测试提取能发现变异的测试 ID，返回 killedBy。 | 保留触发的检查与精确字段；不能把任意异常视为检出。 |
| [dmtrKovalenko/odiff](https://github.com/dmtrKovalenko/odiff/blob/6dd1e9629810042c03a81fc787f37b245772970a/src/diff.zig) | 3308 | 9169 | 按画布布局与平台选择差分路径，支持阈值和忽略区域。 | 批量渲染可用；本轮 1,600 份需要检查的是对象语义，不引入二进制依赖。 |
| [mitsuhiko/insta](https://github.com/mitsuhiko/insta/blob/b7c02557c4706e983596e83500593c6a117841f4/insta/src/runtime.rs) | 2992 | 137291 | 区分实际快照值、输出位置和待接受的快照更新。 | 保留发版前后结果；只对参考图摘要做快照无法检查成品对象。 |
| [proptest-rs/proptest](https://github.com/proptest-rs/proptest/blob/70cf37d46b7d83393b6ed94c611f8c52209f585d/proptest/src/test_runner/runner.rs) | 2308 | — | 执行器支持记录并重放测试结果，区分进程内运行和回放。 | 采用冻结语料和独立复跑；本项目不需要 Rust 进程模型。 |
| [infection/infection](https://github.com/infection/infection/blob/d8843cc9093dc50423051c2266020543480bdd8f/src/Mutant/MutantExecutionResult.php) | 2280 | 448 | 跳过、忽略等有单独的结果构造方法。 | 为漏检、未验证和正常对照分别报告；无需安装 PHP 运行环境。 |
| [hcoles/pitest](https://github.com/hcoles/pitest/blob/1c6bfcdfdc6078313f5377b31630331e3fb56a33/pitest/src/main/java/org/pitest/mutationtest/DetectionStatus.java) | 1899 | — | 用不同枚举值记录被检测、幸存及超时等状态。 | 旧版单独区分明确报错和证据不足；整体拦截率不能说明定向命中。 |
| [boxed/mutmut](https://github.com/boxed/mutmut/blob/b533ee208f1c6e84e39f240e41c4d0d6b02ba002/src/mutmut/__main__.py) | 1618 | — | 对受覆盖变更影响的幸存或无测试变异重新评分。 | 保留漏检清单；它变异的是 Python 程序，成品测试需要改写 PPTX。 |
| [sourcefrog/cargo-mutants](https://github.com/sourcefrog/cargo-mutants/blob/6c720ae82a1784b84cfa06066f7b0d59ed1798d0/src/outcome.rs) | 1424 | 1163314 | 先区分基准场景与变异场景，再把超时和测试结果转成汇总状态。 | 先验证正常对照，再比较版本；其编译流程不适用于文档包。 |
| [flyingmutant/rapid](https://github.com/flyingmutant/rapid/blob/6706a6fd83736ba24aaf55ef2621fdf00c2c27e8/shrink.go) | 935 | — | 尝试移除或降低记录中的选择块，只接受保持指定失败的变化。 | 适合从多故障收敛到单故障；几何关系要由领域约束保留。 |
| [jqwik-team/jqwik](https://github.com/jqwik-team/jqwik/blob/5c2ac9acfb8dc9a246c774094652b0f089ab90d3/engine/src/main/java/net/jqwik/engine/properties/shrinking/PropertyShrinker.java) | 860 | — | 限制收缩过程只接受等价失败，可提取失败前的状态序列。 | 采用“报对对象和属性”判分；单纯文件被拦不能证明定位正确。 |
| [gemini-testing/looks-same](https://github.com/gemini-testing/looks-same/blob/aa0be3758e68c4f7658cf609e3bf09b74e56884b/index.js) | 827 | — | 按配置组合抗锯齿与光标忽略逻辑。 | 采用等价视觉对照；不全局放松文本、箭头或颜色的语义检查。 |
| [sixty-north/cosmic-ray](https://github.com/sixty-north/cosmic-ray/blob/be11371def3d7c9509ebead581cf04ee5dd044e6/src/cosmic_ray/operators/number_replacer.py) | 669 | — | 在指定数值节点尝试加一和减一，操作对象和幅度明确。 | 采用一次改变字号、框尺寸或端口；数值变化还要越过实际 Office 舍入误差。 |
| [leanovate/gopter](https://github.com/leanovate/gopter/blob/967a5004fb702c153283a99f5a3908ee6570c066/prop.go) | 640 | — | 属性测试循环按大小生成输入，把未决结果另行累计。 | 采用不确定、明确错误、正常分别计数；本轮布局采用可复核的确定性变化。 |
| [approvals/ApprovalTests.Python](https://github.com/approvals/ApprovalTests.Python/blob/b7b18b2e1e64ec71c7d5f4ccda90ca6ac7417f5f/approvaltests/approvals.py) | 217 | — | 使用命名的 received、approved 产物和可选报告器进行比较。 | 采用冻结输入分组保存证据；测试代码不能自行批准新的期望值。 |
| [jongalloway/MarpToPptx](https://github.com/jongalloway/MarpToPptx/blob/488e4ec40a8d6552aa93f46869583fc5990c9f5e/tests/MarpToPptx.Tests/PptxRendererTests.cs) | 3 | — | 用实际生成的 PPTX 与已知包基准对照，分开测试简单稿和含 SVG 的稿件。 | 采用独立生成的基准及真实 Office 复核；转换路径和输入格式与本技能不同。 |
| [SynthGL/PPTBench](https://github.com/SynthGL/PPTBench/blob/8b16dc5bf91af4ecbc3a7ea9015da8d282bb95e2/src/pptbench/semantics.py) | 0 | — | 从消费端可访问的包部件与关系开始，建立语义关系图。 | 采用从最终 PPTX 实物回读；不照搬其覆盖范围或对本技能推断视觉保真。 |

## 本项目采用的做法

固定输入、逐文件评分、核对具体对象和字段，并设置对照与延后开封的布局。软件依赖保持原样。技术实现与独立复跑入口见[质量检查](../references/quality-runner.md)和[变异测试](../tests/exercise_scene_mutations.py)。
