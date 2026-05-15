# CLAUDE.md

## 项目概述
人岗匹配模型评测系统（Person-Job Match Model Evaluation System），基于 Vue 3 + Vite + FastAPI 构建。

## 技术栈
- 前端: Vue 3 (Composition API + `<script setup>`), Vite 6, Chart.js
- 后端: FastAPI (Python), uvicorn
- 数据: JSONL 文件存储，openpyxl 解析 Excel
- 构建: Vite build → static/dist/

## 项目结构
```
frontend/          # Vue 3 前端源码
  src/
    App.vue        # 根组件
    main.js        # 入口
    components/    # 组件
      evaluation/  # 评测相关组件
        phase1/    # 第一期单维度测评组件
    composables/   # 状态管理 & 业务逻辑
    utils/         # 工具函数 & 配置常量
    api/           # API 调用封装
  static/dist/     # 构建产物

app.py             # FastAPI 后端
data/jsonl/        # JSONL 数据存储
scripts/           # 工具脚本
```

## 启动方式
- 后端: `cd D:/LLM_demo && uvicorn app:app --host 0.0.0.0 --port 9002`
- 前端构建: `cd D:/LLM_demo/frontend && npm run build`
- 前端开发: `cd D:/LLM_demo/frontend && npm run dev`

## UI 设计规范

本项目所有新增前端页面和组件必须遵循根目录 DESIGN.md。开发第一期单维度控制变量测评集页面时，应保持蓝白科技感、卡片式布局、数据看板风格和高可读性表格设计。

### 关键规则
- 主色调: #2563eb (蓝色)
- 卡片: 白底 + 12px 圆角 + 细边框 + 微阴影
- 表格: 深色表头 + 13px 数据行 + 行悬停高亮
- 统计卡片: 等宽网格 + 大数字 + 小标签
- 详情用右侧抽屉，不弹模态框
- 状态用彩色标签区分（绿/黄/红）
- 长文本省略 + 点击查看完整内容
