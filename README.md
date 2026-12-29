# UI-Design-Guidelines

前端设计审查与修订 Skill：Audit 只读诊断界面审美与结构硬伤，Guide 参考一手设计原件完成设计与保留基线的修订。

## 三个安装包

- **组合包 `ui-design-guidelines`**（推荐）：含根协调入口、Audit 与 Guide，支持“检查并修改”和独立审查切换。
- **独立 `ui-design-audit`**：只需审查界面、辨认 AI 味或对比版本时使用。
- **独立 `ui-design-guide`**：只需做设计、按参考实现或局部修订时使用。

三个包均只链接外部一手设计原件（不打包第三方版权图片），读取外部章节链接时需可访问互联网。

## 构建与校验

无需第三方依赖（Python 3.9+）：

```bash
python3 scripts/package_skills.py check   # 校验源码入口、边界、编号、锚点与链接
python3 scripts/package_skills.py build   # 构建并验证三个安装包
```

产物在 `dist/` 下：可直接安装的目录 `dist/ui-design-audit/`、`dist/ui-design-guide/`、`dist/ui-design-guidelines/`，以及对应的 `.zip` 压缩包。构建已在源码、暂存目录和解压后的 zip 三层通过路径、锚点、编号唯一和不含 `docs/` 校验。

## 发布

将本次变更归档至 [CHANGELOG.md](CHANGELOG.md) 的对应版本章节，再推送 `vMAJOR.MINOR.PATCH` 格式的标签。[Release 工作流](.github/workflows/release.yml) 校验并构建三个安装包，将带版本号的 ZIP 上传至 GitHub Release；预发布标签自动标记为 prerelease。

## 安装

将 `.zip` 解压（zip 内顶层即为对应技能文件夹），或直接把 `dist/` 下同名目录复制到技能目录：

- 项目级：`<项目>/.agents/skills/<包名>/`（例如 `.agents/skills/ui-design-guidelines/SKILL.md`）
- 用户级：`~/.agents/skills/<包名>/`

保持 `SKILL.md` 位于 `<技能目录>/SKILL.md` 且内部 `references/`、`shared/` 相对位置不变，重开会话后即可触发。也可将独立 Audit 或 Guide 目录安装到只支持单角色的宿主。
