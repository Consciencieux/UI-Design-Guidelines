# 一手设计原件索引

本索引只负责定位一手原件与条目文件，**不把设计系统压缩成风格关键词摘要**。需要参照时，按任务表或视觉问题表挑中 1–2 个条目，打开对应 `entries/` 条目文件，再按条目里的“该翻哪一章”直达链接直接阅读原文页面、规范参数表和原站配图。不得只读索引或条目字段就动手设计或下诊断。

- **类别边界**：分清**产品 UI**（人进来做事、查改数据、配置系统、阅读或游玩）、**品牌/营销 UI**（向首次到访者传达主张并促成转化的落地页与宣传页）与**个人/编辑排印**（个人主页、写作列表与长文）。做工具与表单时不拿品牌营销骨架当参考。
- **平台优先级**：指定了目标平台（如 Apple 原生、鸿蒙）时，该平台官方规范优先于跨平台通用规范；同一屏幕不混用两套互斥设计体系的组件外观。
- **图像资源**：首批条目均只链接一手外部来源，不随包分发第三方版权截图与配图；原图位置在各条目“图像资源”字段写明，需要实图时打开一手页面查看。

## 按任务与系统查条目

| 当前真实任务 | UI 类别 | 条目文件 |
| --- | --- | --- |
| Apple 平台原生桌面/移动应用与控件、深色模式、原生材质 | 产品 UI | [Apple HIG](entries/apple-hig.md) |
| 鸿蒙原生应用（手机/折叠/平板/电脑）、沉浸光感与系统组件 | 产品 UI | [HarmonyOS](entries/harmonyos-design.md) |
| Android 或 Material Web 跨端应用、动态色彩与自适应多端布局 | 产品 UI | [Material 3](entries/material-design-3.md) |
| 高密度桌面/Web 效率工具与开发工具界面改版、窗口外框与侧栏 | 产品 UI | [Linear UI](entries/linear-ui.md)、[Primer](entries/primer.md) |
| Web 应用、开发者工具、Web 交互与排印规范、材质与配色系统 | 产品 UI | [Vercel Geist 与 Guidelines](entries/vercel-geist.md)、[Primer](entries/primer.md) |
| 嵌入式业务面板、抽屉专注流、设置页、登录页与表格表单 | 产品 UI | [Stripe Apps UI](entries/stripe-ui.md) |
| 数据密集企业后台、复杂表格与图表可视化 | 产品 UI | [IBM Carbon](entries/ibm-carbon.md)、[Atlassian](entries/atlassian-design.md) |
| 表单流程、事务办理与公共服务界面 | 产品 UI | [GOV.UK](entries/govuk-design-system.md) |
| 组织中性色族、色阶分工与深浅色阶 | 产品 UI | [Radix Colors](entries/radix-colors.md) |
| 个人主页、作者介绍、写作列表与作品入口排布 | 个人/编辑排印 | [Frank Chimero](entries/frank-chimero.md) |
| 官网、品牌营销落地页、转化宣传页 | 品牌/营销 UI | [Primer Brand 项](entries/primer.md)（仅第 5 项）、[Vercel 官网品牌对照](entries/vercel-geist.md)（仅品牌对照说明）；不套用产品组件库骨架 |

## 按视觉问题定位条目与章节

| 当前视觉问题 | 去哪里读原件（条目内“该翻哪一章”编号） |
| --- | --- |
| 浅底或深底发脏、近似灰混杂、色阶用途与深浅色阶 | [Radix Colors](entries/radix-colors.md) 第 1–2 项；[Material 3](entries/material-design-3.md) 第 1 项；[Vercel Guidelines](entries/vercel-geist.md) 第 2 项 Design 节；[Apple HIG](entries/apple-hig.md) 第 2 项 Color/Dark Mode |
| 字重字阶、段落行长行距与字体分工 | [Apple HIG](entries/apple-hig.md) 第 2 项 Typography；[HarmonyOS](entries/harmonyos-design.md) 第 3 项；[Material 3](entries/material-design-3.md) 第 2 项；[Frank Chimero](entries/frank-chimero.md) 第 1–2 项 |
| 并排主次按钮关系、按钮组与设置控件 | [Stripe UI](entries/stripe-ui.md) 第 2 项；[Apple HIG](entries/apple-hig.md) 第 3 项 Buttons；[HarmonyOS](entries/harmonyos-design.md) 第 4 项；[GOV.UK](entries/govuk-design-system.md) 第 3 项 |
| 点击残余焦点框与键盘可见焦点、按压悬停状态层 | [Vercel Guidelines](entries/vercel-geist.md) 第 2 项 Interactions（Clear focus）；[Material 3](entries/material-design-3.md) 第 3 项；[Primer](entries/primer.md) 第 4 项；[Apple HIG](entries/apple-hig.md) 第 1 项 Accessibility |
| 列表分隔线、侧栏与页签对齐、窗口框架 | [Linear UI](entries/linear-ui.md) 第 3 项；[Stripe UI](entries/stripe-ui.md) 第 2 项；[Apple HIG](entries/apple-hig.md) 第 3 项 Sidebars/Lists and tables；[Primer](entries/primer.md) 第 1 项 |
| 窄容器省略号、换行与多语言宽度适配 | [Vercel Guidelines](entries/vercel-geist.md) 第 2 项 Content 与 Layout；[HarmonyOS](entries/harmonyos-design.md) 第 5 项；[Material 3](entries/material-design-3.md) 第 4 项 |
| 玻璃/沉浸光感材质、浮层遮挡与原生材质覆盖 | [HarmonyOS](entries/harmonyos-design.md) 第 2、4 项；[Apple HIG](entries/apple-hig.md) 第 2 项 Materials；[Vercel Geist](entries/vercel-geist.md) 第 1 项 Materials |
| 图标含义与图标风格一致性 | [Apple HIG](entries/apple-hig.md) 第 2 项 Icons；[Primer](entries/primer.md) 第 3 项；[Stripe UI](entries/stripe-ui.md) 第 1 项总览 |
| 窄屏、折叠屏、平板与桌面多端布局 | [HarmonyOS](entries/harmonyos-design.md) 第 5 项；[Material 3](entries/material-design-3.md) 第 4 项；[Apple HIG](entries/apple-hig.md) 第 4 项平台章；[Vercel Guidelines](entries/vercel-geist.md) 第 2 项 Layout |
| 表格、属性列表与数据图表 | [Stripe UI](entries/stripe-ui.md) 第 2 项；[IBM Carbon](entries/ibm-carbon.md) 第 1–2 项；[Atlassian](entries/atlassian-design.md) 第 2 项 |
| 个人主页文字、留白与作品入口 vs 营销骨架 | [Frank Chimero](entries/frank-chimero.md) 第 1–2 项；对照 [Primer Brand](entries/primer.md) 第 5 项（区分营销骨架，不混进个人主页） |
| 动效节奏、过渡属性与减少动态模式 | [Material 3](entries/material-design-3.md) 第 2 项；[Vercel Guidelines](entries/vercel-geist.md) 第 2 项 Animations；[Apple HIG](entries/apple-hig.md) 第 1 项 Patterns |

## 条目目录

[Apple HIG](entries/apple-hig.md) · [HarmonyOS](entries/harmonyos-design.md) · [Material 3](entries/material-design-3.md) · [Linear UI](entries/linear-ui.md) · [Primer](entries/primer.md) · [Vercel Geist](entries/vercel-geist.md) · [Stripe Apps UI](entries/stripe-ui.md) · [IBM Carbon](entries/ibm-carbon.md) · [Atlassian](entries/atlassian-design.md) · [GOV.UK](entries/govuk-design-system.md) · [Radix Colors](entries/radix-colors.md) · [Frank Chimero](entries/frank-chimero.md)
