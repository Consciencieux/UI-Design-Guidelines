# Linear UI 重构实录

- **来源与出处**：Linear 官方博客《How we redesigned the Linear UI (part II)》，[原文](https://linear.app/now/how-we-redesigned-the-linear-ui)
- **适用任务与界面类别**：产品 UI——高密度桌面/Web 生产力工具与跨平台客户端（Electron、macOS、Windows、浏览器）；窗口全局外框、侧栏与页签纵横对齐、多视图层级、保留产品连续性的改版方法。非营销落地页模板。
- **图像资源**：外部官方博客，不随包分发（版权归 Linear）；原文内嵌 `Before / Concept / After` 对照图、`Sidebar alignments` 对齐标注图、`LCH vs. HSL` 与 contrast 对照图，打开原文第 1 项直接查看。
- **该翻哪一章**（以下小节均在第 1 项原文 URL 内，按小节标题定位）：
  1. 原文入口：[How we redesigned the Linear UI](https://linear.app/now/how-we-redesigned-the-linear-ui)
  2. 小节 `Introducing a more cohesive, timeless UI` 与 `Concept exploration`：inverted L-shape / global chrome 窗口外框、侧栏与标签页改版范围取舍。
  3. 小节 `What tests did we run before getting into implementation?` 下三节：`1. Environment`（侧栏与标签文字/图标/按钮纵横对齐、跨系统与浏览器外框）、`2. Appearance`（黑白不透明度与面层级、LCH 主题生成 base/accent/contrast、面明度台阶与对比度测试）、`3. Hierarchy`（多级页眉与列表/看板/分栏等视图层级测试）。
  4. 小节 `How did we prioritize the refresh work with other projects?` 末两段：收敛品牌蓝 chrome 占比、加深浅底文字与中性图标、Inter Display 仅用于标题而正文保留 Inter。
- **Guide 引用位置**：第 2、3、4 项依次阅读原文，对照原文 Before/After 图理解窗口框架、对齐与主题色层关系。
- **Audit 引用位置**：第 3 项 Environment/Appearance 与第 4 项；核查借鉴 Linear 的作品是否只复制深灰底、细边和小字，却丢掉侧栏对齐精度与明暗层级。
