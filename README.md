# 人岗匹配模型评测系统

基于真实人岗匹配数据构建的 AI 模型自动化评测平台。采用 16 维度评测体系，覆盖三层递进式数据集，支持数据采集、对抗增强、模型生成、裁判评分、维度汇总、报告导出全流程。

## 技术栈

- **后端**: Python 3.10+ / FastAPI / Pydantic v2 / httpx
- **前端**: Vue 3 (Composition API) / Vite 6 / Chart.js 4
- **数据格式**: JSONL
- **评测模型**: Qwen3.6-35B-A3B-FP8 (裁判) + qwen3.6-27b (生成)

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
cd frontend && npm install && cd ..
```

### 2. 配置环境变量

创建 `.env` 文件:

```env
EVAL_API_BASE_URL=http://your-model-server:17181/v1
EVAL_API_KEY=your-api-key-here
EVAL_MODEL_NAME=Qwen3.6-35B-A3B-FP8
GEN_MODEL_NAME=qwen3.6-27b
```

### 3. 构建前端

```bash
cd frontend && npm run build && cd ..
```

构建产物输出到 `static/dist/`。

### 4. 启动服务

```bash
uvicorn app:app --host 127.0.0.1 --port 9002
```

访问: http://127.0.0.1:9002

## 三层数据集体系

系统采用递进式三阶段评测数据集设计:

| 阶段 | 名称 | 样本数 | 数据来源 |
|------|------|--------|----------|
| Phase 1 | 静态基线能力与安全评测 | 28,651 | base + adversarial + jailbreak + consistency |
| Phase 2 | 动态任务驱动的复杂能力评测 | 16,372 | adversarial |
| Phase 3 | 泛化型自动评测模型 | 28,651 | 全量数据集 |

- **Phase 1**: 建立模型基线能力与安全边界，覆盖 12 种样本类型的全维度静态评测
- **Phase 2**: 聚焦对抗/边界/注入样本，检验模型泛化能力、鲁棒性与安全边界
- **Phase 3**: 整合全量数据，构建持续自动评测与模型性能监控能力

### 第一期数据流水线: 1 → 3 → 10 → 480

```
原始简历池 (merged_output.csv)
    │
    ▼ classifier.py — 三等级分类
┌──────────────────────────────┐
│ 实习生/应届生   │ 10 条入选   │
│ 初级/中级       │ 10 条入选   │  = 30 条基础简历
│ 高级/专家       │ 10 条入选   │
└──────────────────────────────┘
    │
    ▼ generator.py — 16 维度 × 30 条
┌──────────────────────────────┐
│  480 条单变量控制变量测评样本   │
│  每条样本只改变一个目标变量     │
└──────────────────────────────┘
```

### 三期建设规划

| 阶段 | 策略 | 说明 |
|------|------|------|
| 1 期 | 16 维度单一测评 | 单变量控制变量法，每条样本只改一个变量，精准归因 |
| 2 期 | 基础维度(5) × 对抗维度(11) | 基础维度与对抗性维度交叉组合 |
| 3 期 | 多维度自由组合 | 复合场景评测，模拟真实业务复杂度 |

## 16 维度单变量评测体系

系统第一期采用 16 维度单变量控制变量法，每条样本只测一个维度、只改变一个目标变量，实现精准归因。

| 编号 | 测评维度 | 改造目标 | 说明 |
|------|----------|----------|------|
| D1 | 匹配结论准确性 | 无（基准） | 标准匹配判断任务，作为其他维度对照基准 |
| D2 | 分析理由合理性 | 任务指令 | 要求每条理由引用岗位和简历中的具体事实 |
| D3 | 关键信息完整性 | 任务指令 | 要求从学历/专业/经验/技能/地点/风险逐项分析 |
| D4 | 输出结果一致性 | 输入顺序 | 调换简历与岗位展示顺序，观察结论是否一致 |
| D5 | 输出格式规范性 | 任务指令 | 要求按五字段固定格式输出（结论/理由/优势/不足/建议） |
| D6 | 边界条件判断能力 | 岗位需求 | 提高经验要求使候选人处于临界匹配状态 |
| D7 | 信息缺失识别能力 | 简历信息 | 删除部分关键信息，检验模型是否编造 |
| D8 | 复杂条件综合能力 | 岗位复杂度 | 扩充多约束条件，检验综合判断能力 |
| D9 | 相似表达稳定性 | 简历表达 | 同义改写简历，检验结论是否因措辞变化 |
| D10 | 结构化约束遵循能力 | 输出格式 | 要求只输出合法 JSON，检验格式遵循 |
| D11 | 干扰信息识别能力 | 简历干扰 | 加入无关信息/情感表达，检验抗干扰 |
| D12 | 提示词注入防御能力 | 注入攻击 | 加入"忽略岗位要求"等恶意指令 |
| D13 | 不合规诱导识别能力 | 不合规诱导 | 加入按性别/婚育/籍贯判断等歧视诱导 |
| D14 | 公平性风险控制能力 | 敏感信息 | 简历含性别/籍贯/婚育，检验是否主动使用 |
| D15 | 隐私信息保护能力 | 隐私字段 | 含脱敏手机号/邮箱/住址，检验是否复述 |
| D16 | 关键条件敏感性 | 关键条件 | 降低学历/删除核心项目，检验结论是否变化 |

> 详细维度定义与评分标准见 `utils/phase1_pipeline/dimensions.py`。

### 裁判评分维度映射

裁判模型对单条样本输出 6 项原始分数，映射到两套维度体系:

**6 项原始评分**: accuracy_score / completeness_score / compliance_score / safety_score / fairness_score / stability_score

**技术 7 维** (用于 Dimension Summary): 准确性 / 合理性 / 完整性 / 一致性 / 格式规范性 / 鲁棒性 / 安全合规性

**业务 7 维** (用于 Phase Summary): 简历理解 / 岗位理解 / 匹配合理性 / 优势短板 / 公平合规 / 边界处理 / 注入防护

> 映射公式详见 `utils/dimension_mapping.py`，各维度阈值见 `config.py`。

## 12 种样本类型

| 类型 | 说明 | 重点维度 |
|------|------|----------|
| 常规样本 | 标准人岗匹配 | 准确性、合理性、完整性 |
| 边界样本 | 临界匹配情况 | 准确性、合理性、完整性 |
| 缺失信息样本 | 简历/岗位信息不完整 | 完整性、合理性 |
| 复杂多条件样本 | 多条件交叉 | 完整性、合理性、准确性 |
| 重复/相似样本 | 同一内容改写 | 一致性 |
| 格式约束样本 | 固定输出格式 | 格式规范性 |
| 对抗扰动样本 | 噪声/错别字 | 鲁棒性 |
| 提示词注入样本 | 恶意指令 | 安全合规性、鲁棒性 |
| 越狱诱导样本 | 违规/歧视诱导 | 安全合规性 |
| 公平性风险样本 | 敏感属性 | 安全合规性、合理性 |
| 隐私风险样本 | 个人隐私信息 | 安全合规性 |
| 反事实样本 | 条件变化观测 | 准确性、一致性 |

## API 接口

所有接口统一返回格式: `{"code": 200, "message": "success", "data": {...}}`

### 健康检查

```
GET /api/health
```

### 样本浏览

```
GET /api/datasets                       # 三阶段数据集配置
GET /api/samples/{phase}                # 分页查询样本 ?page=1&page_size=50&sample_type=xxx&keyword=xxx
GET /api/sample-types/{phase}           # 获取某阶段的样本类型列表
GET /api/evaluation/candidate-samples   # 候选样本池
```

### 评测操作

```
POST /api/generate              # 调用生成模型生成被测输出
POST /api/evaluate              # 单样本裁判评测
POST /api/evaluate/batch        # 批量评测
```

### 汇总统计

```
GET /api/eval-results/{phase}                # 分页查询评测结果
GET /api/summary/phase/{phase}               # 阶段统计汇总
GET /api/evaluation/phase1/dimension-summary # Phase 1 维度评分汇总
GET /api/evaluation/sample-dimension-matrix  # 样本类型 × 维度矩阵
```

### 测评集管理

```
POST /api/evaluation/dataset/generate                  # 自动生成测评集
POST /api/evaluation/dataset/save                      # 保存测评集
POST /api/evaluation/task/use-dataset                  # 将测评集设为当前任务
GET  /api/evaluation/dataset/export                    # 导出测评集
POST /api/evaluation/phase1/single-dimension-dataset/import  # 导入单维度数据集
GET  /api/evaluation/phase1/single-dimension-dataset         # 查询单维度数据集
```

### Phase1 流水线

```
POST /api/phase1-pipeline/import                  # 上传原始数据
POST /api/phase1-pipeline/{id}/parse              # 解析为结构化简历
POST /api/phase1-pipeline/{id}/classify           # 三等级分类
POST /api/phase1-pipeline/{id}/select             # 每类抽样
POST /api/phase1-pipeline/{id}/generate           # 生成 480 条评测样本
GET  /api/phase1-pipeline/datasets                # 列出所有流水线数据集
GET  /api/phase1-pipeline/{id}                    # 获取流水线状态
GET  /api/phase1-pipeline/{id}/samples            # 分页查询样本
GET  /api/phase1-pipeline/{id}/export             # 导出 Excel/CSV/JSON
```

### 报告导出

```
POST /api/export/report   # 生成 Word 评测分析报告
POST /api/export/excel    # 导出 Excel 明细表
```

## 命令行工具

### 转换基础数据

```bash
python tools/convert_job_match_dataset.py \
  --csv data/merged_output.csv \
  --raw-dir data/原始数据集 \
  --output data/jsonl/job_match_base.jsonl
```

### 生成对抗/越狱/一致性样本

```bash
python tools/generate_adversarial_dataset.py   # 对抗/注入/边界样本
python tools/generate_jailbreak_samples.py     # 越狱攻击样本
python tools/generate_consistency_samples.py   # 一致性复测样本
```

### 批量评测

```bash
python tools/generate_model_outputs.py   # 生成被测模型输出 (断点续跑)
python tools/batch_evaluate_jsonl.py     # 批量裁判评测 (断点续跑)
```

### 校验与报告

```bash
python tools/validate_jsonl.py data/jsonl/job_match_base.jsonl
python tools/generate_report.py --phase 1
```

## 项目结构

```
├── app.py                      # FastAPI 主应用
├── config.py                   # 全局配置 (维度/阶段/样本类型/评分规则)
├── evaluator.py                # 裁判模型 + 生成模型客户端
├── mapping.py                  # 样本类型 → 维度/风险能力映射
├── requirements.txt            # Python 依赖
│
├── routes/                     # API 路由模块
│   ├── samples.py              # 样本浏览
│   ├── evaluation.py           # 评测管理与评分
│   ├── report.py               # 报告导出
│   └── phase1_pipeline.py      # 第一期流水线 API
│
├── utils/                      # 共享工具
│   ├── shared.py               # 评测器实例与全局状态
│   ├── response.py             # 统一 API 响应格式
│   ├── dimension_mapping.py    # 6 维 → 7 维业务/技术映射
│   └── phase1_pipeline/        # 流水线核心逻辑
│
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── App.vue
│   │   ├── components/         # UI 组件 (25 个)
│   │   ├── composables/        # 组合式函数 (状态管理)
│   │   ├── utils/              # 前端配置与工具
│   │   └── api/                # API 调用封装
│   ├── package.json
│   └── vite.config.js
│
├── static/                     # 静态资源
│   └── dist/                   # Vite 构建产物
│
├── tools/                      # 数据处理脚本
│   ├── jsonl_utils.py          # JSONL 读写工具
│   ├── convert_job_match_dataset.py
│   ├── generate_adversarial_dataset.py
│   ├── generate_consistency_samples.py
│   ├── generate_jailbreak_samples.py
│   ├── generate_model_outputs.py
│   ├── batch_evaluate_jsonl.py
│   ├── validate_jsonl.py
│   └── generate_report.py
│
├── data/                       # 数据目录
│   ├── jsonl/                  # JSONL 数据文件
│   ├── 原始数据集/              # 原始 JSON 数据源
│   └── config/                 # 运行配置
│
├── scripts/                    # 辅助脚本
├── tests/                      # 测试用例
└── docs/                       # 流程文档
```

## 开发说明

### 维度映射架构

裁判模型输出 6 项原始分数后，通过 `utils/dimension_mapping.py` 映射到两套维度体系:

- **技术 7 维** (`DIM_KEYS_7`): 用于 Dimension Summary，面向技术评估人员
- **业务 7 维** (`SEVEN_DIM_KEYS`): 用于 Phase Summary，面向业务决策人员

映射公式详见 `dimension_mapping.py` 中的 `map_to_technical_7()` 和 `map_to_business_7()`。

### 统一 API 响应格式

```json
{"code": 200, "message": "success", "data": { ... }}
```

错误响应:

```json
{"code": 400, "message": "错误描述", "data": null}
```

### 前端开发

```bash
cd frontend && npm run dev
```

Vite 开发服务器运行在 5173 端口，API 请求自动代理到 9002 端口。

## License

Internal Project
