# 小红书趣味测试工作室 · v1.2

说一个测试选题，或在这个 Skill 里直接发对标商品图，就能制作手机测试网站。10 个预设只是灵感。用户无需提供题库、网站链接或指定模板。

| 你给什么 | Agent 怎么做 |
| --- | --- |
| “测测我适合哪种周末爱好” | 直接设计题目，答完给出具体活动、理由和第一次尝试的建议 |
| 只发一张测试商品图，或发首图和结果示例 | 识别测什么、怎么测、答完给什么。选已有网页类型，还原看得见的体验，补齐原创题库和计分 |
| “按这张图的报告结构，改成读书口味测试” | 保留图表和信息顺序，换成本题材的内容和实际答题结果 |

看图需要支持图片输入的 Agent。对标图只能说明能看到的内容，无法据此取得对方的隐藏算法。默认交付测试网页、三张可直接上传的 PNG 商品主图和发货说明。买家答完可在网页内保存结果海报。只想要网站时可以直接说。要让买家通过公网链接使用，还需另行部署。

没有参考图时，Agent 会从当前题材选画面。例如好感测试可以从一段邀约聊天切入，城市匹配可以展示候选城市的一天。每个新选题都单独设计。已有网站只想换图时，直接说“只重做商品图，保留网站和题库”即可。

- **容易撞题和撞版式** → 从人群和结果反推出题，使用原创题库、自有计分和三套视觉主题。
- **发货后买家不会打开** → 一个正式链接、一个可复用通用码，配好解释和打开步骤。
- **结果只剩一段文字** → 输出能在手机预览、长按或下载的分享海报，支持维度图和配色建议。
- **主图和发货文案要来回切工具** → 同一份题库同时生成三张 3:4 主图和可复制的发货与详情页说明。

[打开职场黑化指数演示](examples/demo-output/index.html) · [主图 1](examples/demo-output/主图-1.png) · [主图 2](examples/demo-output/主图-2.png) · [主图 3](examples/demo-output/主图-3.png) · [查看发货文案](examples/demo-output/自动发货与详情页话术.md)

「职场黑化指数」是独立的自定义题材演示。演示码是 **`STUDIO-DEMO`**。下载仓库后，双击 `examples/demo-output/index.html` 即可打开。做完测试可生成 1080×1440 PNG。GitHub 文件页面只显示源码，下载到本机可直接预览。

<img src="examples/结果海报示例.png" alt="职场黑化指数的演示结果海报" width="214">

<!-- 可把上面的演示图替换成你自己的实拍。 -->

## 一次生成，拿到 5 个文件

| 文件 | 用途 |
| --- | --- |
| `index.html` | 双击试用，正式部署时只上传这份网页 |
| `主图-1.png` | 第一张商品图，展示测试主题 |
| `主图-2.png` | 第二张商品图，展示结果示例或类型 |
| `主图-3.png` | 第三张商品图，说明能拿到什么、如何使用 |
| `自动发货与详情页话术.md` | 卖家用的商品介绍、发货文案与检查清单 |

三张图可按编号直接上传到商品后台。每张均为 **1080×1440 像素（3:4）**，单张小于 **3,000,000 字节**，无需手动截图或裁切。规格参考[小红书电子资源类目规范第 4.2 条](https://school.xiaohongshu.com/rule/detail/26/119683)，其他类目请核对实际发布要求。

## 安装与调用

在 macOS/Linux 上，按照使用的工具任选下面一条安装命令。已有同名 Skill 时，Git 会保留非空目录并退出。也可以从 [GitHub 发布页](https://github.com/liiyuuuing/xhs-test-studio/releases) 下载源码 ZIP，解压后将包含 `SKILL.md` 的目录命名为 `xhs-test-studio`，放到对应的 skills 目录。WorkBuddy 也可在 Skills 页面导入本地目录。

| Agent | 一句调用 |
| --- | --- |
| Claude Code | `/xhs-test-studio 用预设 02 生成一个暗金风七维人格雷达测试。` |
| Codex | `用 $xhs-test-studio 做一个周末爱好匹配测试。` 或选中 Skill 后直接附上对标商品图 |
| Cursor | `用 xhs-test-studio 用预设 04 做一套职场优势方向测试，包含三张主图。` |
| WorkBuddy | `用 xhs-test-studio 用预设 06 做一个本地自拍试色测试，对比冷暖、明暗和清浊。` |

**Claude Code**

```sh
mkdir -p "$HOME/.claude/skills" && git clone https://github.com/liiyuuuing/xhs-test-studio.git "$HOME/.claude/skills/xhs-test-studio"
```

[Claude Code Skills](https://code.claude.com/docs/en/skills)

**Codex**

```sh
mkdir -p "$HOME/.agents/skills" && git clone https://github.com/liiyuuuing/xhs-test-studio.git "$HOME/.agents/skills/xhs-test-studio"
```

[Codex Skills](https://developers.openai.com/codex/skills)

**Cursor**

```sh
mkdir -p "$HOME/.cursor/skills" && git clone https://github.com/liiyuuuing/xhs-test-studio.git "$HOME/.cursor/skills/xhs-test-studio"
```

[Cursor Agent Skills](https://cursor.com/docs/context/skills)

**WorkBuddy**

```sh
mkdir -p "$HOME/.workbuddy/skills" && git clone --local "$PWD" "$HOME/.workbuddy/skills/xhs-test-studio"
```

[WorkBuddy 本地 Skill 导入](https://developer.cloud.tencent.com/article/2738234)

然后在 Agent 中打开一个有写权限的项目，发送上面的一句调用。请让 Agent 在项目内输出商品文件；Skill 安装目录用来读取流程与模板。

## 已有两种生成方式

| 体验 | 生成内容 |
| --- | --- |
| **问答式** | 一屏一题、进度、返回改选、多维结果、报告和分享海报 |
| **自拍试色** | 本地选择自拍，同一张照片做两块色布对比，按选择计算主、次匹配型和配色建议。照片留在当前页面，生成的海报只含结果与色卡 |
| **发货** | 同一商品使用固定 HTTPS 链接与共享通用码。千帆字段和类目权限以实际商品页面为准 |

参考网址、商品图和知识材料都可以选填。Agent 会根据题型选择呈现方式；提供参考时可以先走一遍网页，再以本品真实报告设计主图。作品需要正式量表、客观预测或自动骨相识别时，要另外确认所需数据、规则和模型能力。

## 10 个可选题材示例

1. 淡颜 / 浓颜与个人长相风格自测
2. 暗黑性格 / 七维人格雷达测试
3. 正缘特征 / 恋爱期待趣味测试
4. 天赋领域 / 职场优势方向测试
5. 情绪消耗 / 精神内耗自评
6. 四季型人 / 16 型个人色彩自拍试色
7. 相亲市场 / 择偶定位自测
8. MBTI 理想型 / 亲密关系匹配测试
9. 历史人物 / 性格原型测试
10. 毕业 / 裸辞适合的城市匹配测试

预设 06 的 16 型是题材方向。当前生成器支持 6～12 个结果画像，可先发布实际支持的季型数量；完整 16 型需要扩展并验证结果配置。

[查看出题方向和推荐主题](presets/top10-ideas.md)

## 用终端直接生成

需要 Python 3.9+，Python 代码只用标准库。导出图片还需本机 Chrome、Edge 或 Chromium 和中文字体，无需安装 Playwright。脚本会自动查找浏览器，也可将环境变量 `XHS_BROWSER` 设为其可执行文件路径。渲染时只用临时浏览器配置和本机回环地址，结束后关闭。目标目录应尚未存在。上面的一句话和读图由 Agent 处理，本地命令负责校验和打包它写好的 [题库配置](references/test-spec.md)。

```bash
python3 scripts/build_test.py build --config examples/office-test.json --output output/office-demo --demo --preview
python3 scripts/build_test.py build --config references/photo-spec.json --output output/photo-demo --demo --preview
```

`--demo` 使用公开演示码。加 `--preview` 后，解锁进入题目或照片页即可点击“预览演示结果”。正式打包时去掉两项开关，按终端提示输入你自己的通用码：

```bash
python3 scripts/build_test.py build --config examples/office-test.json --output output/my-office-test
```

可用 `--artwork 路径` 将一张原创或已获授权的本地主视觉嵌入首页与第一张商品图。分享成品时，请使用可公开、已清理敏感元数据的图片。省略时使用主题本身的版式。

已有题库、只需要三张主图时，运行下面的命令。它会保留原测试网页和口令，只向新目录写入三张 PNG。

```bash
python3 scripts/build_test.py images --config examples/office-test.json --artwork examples/office-art.jpg --output output/office-images
```

脚本会核对图片格式、尺寸和文件大小。首图过大时会降低背景图的采样尺寸，文字和图表保持原尺寸。三张全部通过才写入成品目录。若提示找不到浏览器，检查本机浏览器安装位置和 `XHS_BROWSER` 后重试。

静态上线只上传买家使用的网页文件。把稳定的正式 HTTPS 网址写入发货页，用手机实测后再发货。EdgeOne 的签名预览有时效限制，适合部署验收。 [EdgeOne 域名管理](https://pages.edgeone.ai/zh/document/domain-overview)

**通用码的实际边界**：这个口令随网页分发，同一链接和码可以分享给其他人。浏览器可以在本机记住解锁和完成结果；清除浏览器数据会抹去本机记录。正式口令只在自己的本地交付目录及订单说明中使用。

## 仓库里有什么

| 路径 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) | Agent 触发条件、五步交付流程和验收要求 |
| [presets/top10-ideas.md](presets/top10-ideas.md) | 十个可改编题材 |
| [references/test-spec.md](references/test-spec.md) | 题库、计分、结果与照片模式字段 |
| [references/production-workflow.md](references/production-workflow.md) | 网页对标、题型呈现与三张主图的制作步骤 |
| [templates/](templates/) | 三套网页预览及内部排版源码 |
| [scripts/build_test.py](scripts/build_test.py) | 题库校验、成品打包和网页预览更新 |
| [scripts/product_images.py](scripts/product_images.py) | 调用本机浏览器导出并检查三张独立 PNG |
| [examples/demo-output/](examples/demo-output/) | 一套完整公开成品示例 |

主题预览：[暗金雷达](templates/theme-dark-radar.html) · [奶油杂志](templates/theme-cream-editorial.html) · [清冷评分](templates/theme-minimal-score.html)

## 使用合规

1. 原创题目、计分、文案和图片素材；参考只限有权使用的交互、题材和信息结构。
2. 测试用于趣味娱乐与自我探索，描述用户的选择，避免诊断、歧视性评价和保证性承诺。
3. 移动网络真机走通正式域名、解锁、答题和保存；详情页提前讲清适用环境、商品内容和售后边界。
4. 交易留在站内，按实际类目及账号权限配置自动发货。公开仓库只提交演示数据，保护买家和卖家的信息。 [小红书电子资源类目规范](https://school.xiaohongshu.com/rule/detail/26/119683)

作者 李百万 · [X @liyuuuing](https://x.com/liyuuuing)

许可证 [MIT](LICENSE)

早期参考网页交互的工具 [JCodesMore 的 clone-website](https://github.com/JCodesMore/ai-website-cloner-template)。
