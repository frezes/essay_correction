# Essay Correction Tool

一个强大的作文批改工具，结合 OCR 文字识别和大语言模型，为手写作文提供智能批改服务。

## ✨ 特性

- 📸 **OCR 识别**：使用 PaddleOCR-VL 提取手写文字
- 🤖 **智能批改**：集成 OpenAI 兼容的 LLM API 进行批改
- 📝 **自定义提示**：支持完全自定义的批改标准和格式
- 💾 **结果保存**：JSON 格式保存详细批改结果
- 🎯 **灵活配置**：通过环境变量配置 API 密钥

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API 密钥

**推荐使用 `.env` 文件管理密钥**（更安全、更方便）：

```bash
# 1. 复制示例配置文件
cp .env.example .env

# 2. 编辑 .env 文件，填入你的 API 密钥
#    - OPENAI_API_KEY：你的 OpenAI API 密钥（必需）
#    - PADDLEOCR_API_URL：你的 PaddleOCR 服务地址（必需）
#    - PADDLEOCR_API_TOKEN：你的 PaddleOCR 令牌（必需）
#    - OPENAI_API_BASE：自定义 LLM 端点（可选）
#    - OPENAI_MODEL：模型名称（可选）

# 3. 运行应用（.env 会自动加载）
python essay_correction_cli.py --image test/test.jpg
```

**备选方案**：直接设置环境变量

```bash
# 必需：OpenAI API 密钥
export OPENAI_API_KEY="your-openai-api-key"

# 必需：PaddleOCR-VL 设置
export PADDLEOCR_API_URL="https://p5c8m8rcpce9o2u8.aistudio-app.com/layout-parsing"
export PADDLEOCR_API_TOKEN="your-paddleocr-token"

# 可选：自定义 LLM 端点
export OPENAI_API_BASE="https://api.openai.com/v1"
export OPENAI_MODEL="gpt-4"
```

> **重要**：
> - ✅ `.env` 文件已被 `.gitignore` 保护，不会被提交到代码仓库
> - 🔒 **切勿**将真实的 API 密钥硬编码到代码中
> - 🔄 `.env` 文件中的值会覆盖系统环境变量

### 3. 运行批改

```bash
# 基本使用（使用默认提示词）
python essay_correction_cli.py --image test/test.jpg

# 使用自定义提示词
python essay_correction_cli.py --image essay.jpg --prompt example_custom_prompt.txt

# 保存结果到文件
python essay_correction_cli.py --image essay.jpg --output results.json
```

## 📚 使用指南

### 配置文件说明

项目使用 `.env` 文件管理敏感配置：

- **`.env`** - 你的实际配置文件（包含真实密钥，**不会**提交到 git）
- **`.env.example`** - 配置模板文件（展示需要哪些配置，可以提交到 git）

**如何配置**：
```bash
# 复制模板
cp .env.example .env

# 编辑配置文件，填入真实值
vim .env  # 或使用其他编辑器

# 查看配置
cat .env
```

**配置项说明**：
| 变量名 | 说明 | 是否必需 | 默认值 |
|--------|------|----------|--------|
| `OPENAI_API_KEY` | OpenAI API 密钥 | ✅ 是 | 无 |
| `PADDLEOCR_API_TOKEN` | PaddleOCR 令牌 | ✅ 是 | 无 |
| `PADDLEOCR_API_URL` | PaddleOCR 服务地址 | ✅ 是 | 无 |
| `OPENAI_API_BASE` | LLM API 端点 | ❌ 否 | OpenAI 官方 |
| `OPENAI_MODEL` | 使用的模型名称 | ❌ 否 | gpt-4 |

### 命令行参数

- `--image, -i`：作文图片路径（必需）
- `--prompt, -p`：自定义提示词模板文件（可选）
- `--output, -o`：输出结果 JSON 文件（可选）
- `--debug, -d`：启用调试模式（可选）

### 自定义提示词

你可以创建自己的提示词模板文件来自定义批改标准：

1. 复制示例文件：`cp example_custom_prompt.txt my_prompt.txt`
2. 编辑你的提示词要求
3. 使用 `--prompt` 参数指定文件

**重要提醒**：
- 使用 `{essay_text}` 作为作文内容的占位符
- JSON 示例中的大括号需要双写转义：`{` → `{{`，`}` → `}}`

### 示例自定义提示词

#### 英语作文批改
参见 `example_custom_prompt.txt`，包含语法纠正、词汇建议等功能。

#### 高考作文批改
```bash
# 在 CLAUDE.md 中有完整示例
```

## 📊 输出格式

CLI 会显示：
- 📊 总体评分和分项评分
- 💬 详细反馈
- ✍️ 纠正后的作文
- 🔧 语法纠错列表
- 💡 改进建议

JSON 输出包含：
```json
{
  "image_path": "图片路径",
  "custom_prompt": "使用的提示词文件",
  "extracted_text": "OCR 提取的原始文字",
  "correction_result": {
    "corrected_text": "纠正后的作文",
    "grammar_corrections": [...],
    "feedback": "整体反馈",
    "suggestions": [...],
    "score": 85,
    "score_breakdown": {...}
  }
}
```

## 🔧 核心模块

- `core/ocr_processor.py`：OCR 文字识别
- `core/llm_correction.py`：LLM 作文批改
- `core/config.py`：配置管理
- `core/prompt_template.txt`：默认提示词模板

## 📝 默认提示词

默认提示词位于 `core/prompt_template.txt`，包含：
- 中文作文批改标准
- 语法和拼写纠正
- 内容质量分析
- 写作建议
- 100分制评分系统

## 🔍 故障排除

### 常见问题

1. **"Configuration Error"**
   - 确保设置了 `OPENAI_API_KEY`（检查 `.env` 文件或环境变量）
   - 运行验证命令：`python -c "from core.config import config; print(config.validate())"`

2. **"Custom prompt file not found"**
   - 检查 `--prompt` 参数指定的文件路径是否正确

3. **"API request failed"**
   - 检查 API 密钥是否有效
   - 确认 `.env` 文件中的密钥是最新的
   - 检查网络连接和防火墙设置

4. **"Permission denied" when reading .env**
   - 检查 `.env` 文件权限：`chmod 600 .env`
   - 确保文件存在且路径正确

5. **调试模式**
   - 使用 `--debug` 参数查看详细错误信息和配置加载状态


```

## 📖 文档

- [CLAUDE.md](CLAUDE.md) - 开发者指南和架构说明
- [API 文档](https://ai.baidu.com/ai-doc/AISTUDIO/Dmh4onssk) - PaddleOCR-VL API 文档

## 🛠️ 开发

项目结构：
```
essay_correction/
├── core/                      # 核心模块
│   ├── ocr_processor.py       # OCR 处理
│   ├── llm_correction.py      # LLM 批改
│   ├── config.py              # 配置
│   └── prompt_template.txt    # 提示词模板
├── essay_correction_cli.py    # CLI 入口
├── requirements.txt           # 依赖
└── test/                      # 测试文件
```

## 📜 许可证

本项目仅供学习和研究使用。

## 🙏 致谢

- [PaddleOCR-VL](https://ai.baidu.com/ai-doc/AISTUDIO/Dmh4onssk) - 文字识别 API
- [OpenAI](https://openai.com/) - 大语言模型 API
