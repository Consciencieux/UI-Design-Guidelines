# Stripe Apps UI 组件与视图规范

- **来源与出处**：Stripe 官方 Stripe Apps 组件文档，[Components 总览](https://docs.stripe.com/stripe-apps/components)
- **适用任务与界面类别**：产品 UI——嵌入式业务工作台、抽屉上下文面板、专注任务流、设置页、登录页、全页应用，以及数据表、属性列表、按钮组与提示反馈。
- **图像资源**：外部官方文档，不随包分发（版权归 Stripe）；原图见下列各组件页面内的外观示例与视图结构演示。
- **该翻哪一章**：
  1. 视图容器与总目录：[Components 总览](https://docs.stripe.com/stripe-apps/components)（含 Icon 说明）、[ContextView](https://docs.stripe.com/stripe-apps/components/contextview)、[FocusView](https://docs.stripe.com/stripe-apps/components/focusview)、[SettingsView](https://docs.stripe.com/stripe-apps/components/settingsview)、[SignInView](https://docs.stripe.com/stripe-apps/components/signinview)、[FullPageView](https://docs.stripe.com/stripe-apps/components/fullpageview)
  2. 数据、属性与排列控件：[DataTable](https://docs.stripe.com/stripe-apps/components/datatable)、[PropertyList](https://docs.stripe.com/stripe-apps/components/propertylist)、[ButtonGroup](https://docs.stripe.com/stripe-apps/components/buttongroup)、[Divider](https://docs.stripe.com/stripe-apps/components/divider)
  3. 消息与临时反馈：[Banner](https://docs.stripe.com/stripe-apps/components/banner)、[Toast](https://docs.stripe.com/stripe-apps/components/toast)
- **Guide 引用位置**：先按任务阶段在第 1 项选定唯一主视图容器（抽屉 ContextView、专注 FocusView、设置 SettingsView 或整页 FullPageView），再从第 2、3 项搭配内部组件。
- **Audit 引用位置**：第 1 项核对是否把多个职责视图塞进同一首页，第 2 项核对表格/属性列表/按钮组排列与分隔线，第 3 项核对是否用提示条或弹窗承载本属正文的长期内容。
