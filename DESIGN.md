---
name: PJ-Match Eval
description: 人岗匹配模型评测系统 — 蓝白科技感 AI 测评平台，卡片式布局 + 数据看板风格
version: 1.0
---

## Overview

蓝白科技感 AI 模型测评平台。纯白画布 + 蓝色主色调，卡片式信息层级，数据看板风格统计卡片，清晰可读的测评表格。

colors:
  primary: "#2563eb"
  primary-active: "#1d4ed8"
  primary-light: "#dbeafe"
  primary-soft: "#eff6ff"
  ink: "#0f172a"
  body: "#334155"
  body-strong: "#1e293b"
  muted: "#64748b"
  muted-soft: "#94a3b8"
  hairline: "#e2e8f0"
  hairline-soft: "#f1f5f9"
  canvas: "#ffffff"
  surface: "#f8fafc"
  surface-card: "#ffffff"
  surface-elevated: "#ffffff"
  surface-dark: "#0f172a"
  on-primary: "#ffffff"
  on-dark: "#f8fafc"
  on-dark-soft: "#94a3b8"
  success: "#16a34a"
  success-bg: "#f0fdf4"
  warning: "#d97706"
  warning-bg: "#fffbeb"
  danger: "#dc2626"
  danger-bg: "#fef2f2"
  info: "#0284c7"
  info-bg: "#f0f9ff"
  accent-teal: "#0d9488"
  accent-indigo: "#4f46e5"

typography:
  display-lg:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 1.3
  display-md:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 22px
    fontWeight: 600
    lineHeight: 1.35
  title-lg:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 1.4
  title-md:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 1.4
  title-sm:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 1.4
  body-md:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.55
  body-sm:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.55
  caption:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 1.4
  caption-strong:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 1.4
  code:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.6
  button:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 1
  stat-value:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 1.2

rounded:
  sm: 6px
  md: 8px
  lg: 12px
  xl: 16px
  pill: 9999px

spacing:
  xxs: 4px
  xs: 8px
  sm: 12px
  md: 16px
  lg: 24px
  xl: 32px
  xxl: 48px

components:
  card:
    backgroundColor: "{colors.surface-card}"
    borderColor: "{colors.hairline}"
    rounded: "{rounded.lg}"
    padding: "{spacing.lg}"
    shadow: "0 1px 3px rgba(0,0,0,0.06)"
  card-elevated:
    backgroundColor: "{colors.surface-elevated}"
    borderColor: "{colors.hairline}"
    rounded: "{rounded.lg}"
    padding: "{spacing.lg}"
    shadow: "0 4px 12px rgba(0,0,0,0.08)"
  stat-card:
    backgroundColor: "{colors.surface-card}"
    borderColor: "{colors.hairline}"
    rounded: "{rounded.lg}"
    padding: "{spacing.lg}"
    textAlign: center
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
    height: 36px
  button-outline:
    backgroundColor: "transparent"
    textColor: "{colors.body}"
    borderColor: "{colors.hairline}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
    height: 36px
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.primary}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
  tag-blue:
    backgroundColor: "{colors.primary-soft}"
    textColor: "{colors.primary}"
    rounded: "{rounded.pill}"
    padding: "2px 10px"
    fontSize: 12px
  tag-success:
    backgroundColor: "{colors.success-bg}"
    textColor: "{colors.success}"
    rounded: "{rounded.pill}"
    padding: "2px 10px"
  tag-warning:
    backgroundColor: "{colors.warning-bg}"
    textColor: "{colors.warning}"
    rounded: "{rounded.pill}"
    padding: "2px 10px"
  tag-danger:
    backgroundColor: "{colors.danger-bg}"
    textColor: "{colors.danger}"
    rounded: "{rounded.pill}"
    padding: "2px 10px"
  table:
    backgroundColor: "{colors.canvas}"
    headerBackground: "{colors.surface}"
    borderColor: "{colors.hairline}"
    textSize: 13px
    rowHover: "{colors.primary-soft}"
  drawer:
    backgroundColor: "{colors.canvas}"
    width: 640px
    shadow: "-4px 0 20px rgba(0,0,0,0.1)"
  modal:
    backgroundColor: "{colors.canvas}"
    rounded: "{rounded.xl}"
    shadow: "0 8px 30px rgba(0,0,0,0.12)"
  input:
    backgroundColor: "{colors.canvas}"
    borderColor: "{colors.hairline}"
    rounded: "{rounded.md}"
    padding: "8px 12px"
    height: 36px
  tab:
    inactiveColor: "{colors.muted}"
    activeColor: "{colors.primary}"
    activeBorder: "{colors.primary}"
    padding: "8px 16px"

---

## Design Principles

### 色彩
- **主色调**: 蓝色系 `{colors.primary}` (#2563eb)，传递专业、可信赖的 AI 技术感
- **背景**: 纯白画布 `{colors.canvas}` + 浅灰底色 `{colors.surface}` 区分信息层级
- **强调**: 成功/警告/危险三色系统标注评测结果
- **避免**: 不使用暖色系大面积装饰，保持冷静专业的 AI 测评平台气质

### 布局
- **卡片式**: 所有信息模块使用白底卡片 `{components.card}`，圆角 12px，细边框 + 微阴影
- **数据看板**: 顶部统计卡片行，等宽网格，大数字 + 小标签
- **表格**: 清晰表头、斑马纹可选、行悬停高亮、等宽数字列
- **抽屉**: 详情/编辑用右侧抽屉滑入，不打断浏览流

### 信息密度
- 高信息密度但不混乱，统计卡片紧凑排列
- 长文本使用省略 + 点击展开，避免撑破布局
- 标签/徽章区分状态和维度

### 表格设计
- 表头深色背景 `{colors.surface}`，字重 600
- 数据行 13px，行高充足
- 评分列颜色编码（绿达标、黄关注、红不达标）
- 支持固定首列、横向滚动
