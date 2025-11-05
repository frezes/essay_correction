# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **Essay Correction Tool** that provides end-to-end essay recognition and grading:

1. **OCR Processing**: Uses PaddleOCR-VL API to extract text from handwritten essay images
2. **LLM Correction**: Leverages OpenAI-compatible APIs to correct grammar, provide feedback, and grade essays
3. **CLI Interface**: Simple command-line tool for batch or single essay processing

## Repository Structure

### Core Modules (`core/` directory)
- **`core/ocr_processor.py`** - Handles document layout parsing using PaddleOCR-VL API
  - Class: `OCRProcessor`
  - Method: `process_image(image_path)` → returns dict with extracted text and images

- **`core/llm_correction.py`** - Handles essay correction using LLM
  - Class: `EssayCorrector`
  - Method: `correct_essay(essay_text, custom_prompt_path=None)` → returns structured correction results

- **`core/prompt_template.txt`** - Default prompt template for LLM correction
  - Edit this file to customize the correction criteria and output format
  - Use `{essay_text}` placeholder for the essay content

- **`core/config.py`** - Configuration management
  - Class: `Config` - Loads settings from environment variables
  - Environment variables: `PADDLEOCR_API_URL`, `PADDLEOCR_API_TOKEN`, `OPENAI_API_KEY`, `OPENAI_API_BASE`, `OPENAI_MODEL`

### Main Interface
- **`essay_correction_cli.py`** - Main CLI entry point
  - Run with: `python essay_correction_cli.py --image <path> [--prompt <file>] [--output <file>]`
  - Example: `python essay_correction_cli.py --image test/test.jpg --prompt custom_prompt.txt`

### Testing
- **`test/PaddleOCR-VL.py`** - Original API usage example (reference implementation)
- **`test/test.jpg`** - Sample essay image for testing

## Development Setup

**Prerequisites:**
- Python 3.x
- API credentials (see Configuration section below)

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**Running the application:**
```bash
python essay_correction_cli.py --image <essay_image_path>
```

**Example commands:**
```bash
# Basic correction (uses default prompt)
python essay_correction_cli.py --image test/test.jpg

# With custom prompt template
python essay_correction_cli.py --image handwritten_essay.jpg --prompt custom_prompt.txt

# Save results to file
python essay_correction_cli.py --image essay.jpg --output results.json

# Enable debug mode
python essay_correction_cli.py --image essay.jpg --debug
```

## Configuration

The application uses environment variables for API credentials, managed through `.env` files for security:

### Using .env files (Recommended)

```bash
# 1. Copy the example configuration template
cp .env.example .env

# 2. Edit .env and fill in your API credentials
# 3. The application automatically loads .env on startup
```

### Direct Environment Variables (Alternative)

```bash
# Required: OpenAI API key
export OPENAI_API_KEY="your-openai-api-key"

# Required: PaddleOCR-VL settings
export PADDLEOCR_API_URL="https://p5c8m8rcpce9o2u8.aistudio-app.com/layout-parsing"
export PADDLEOCR_API_TOKEN="your-paddleocr-token"

# Optional: LLM settings
export OPENAI_API_BASE="https://api.openai.com/v1"  # Alternative endpoint for local LLMs
export OPENAI_MODEL="gpt-4"  # Change model as needed
```

### Configuration Files

- **`.env`** - Your actual configuration file with real API keys (git-ignored)
- **`.env.example`** - Template showing required configuration (safe to commit)

### Configuration Validation

The app validates configuration on startup and exits with clear error messages if required variables are missing.

**Verify configuration:**
```bash
python -c "from core.config import config; print(config.validate())"
```

## API Integration

### PaddleOCR-VL API
- Documentation: https://ai.baidu.com/ai-doc/AISTUDIO/Dmh4onssk
- Used for: Document layout parsing and text extraction from images
- Supports: Images (fileType=1) and PDFs (fileType=0)

### OpenAI-Compatible APIs
- Default: OpenAI API (https://api.openai.com/v1)
- Can be configured to use any OpenAI-compatible endpoint
- Used for: Grammar correction, content feedback, essay grading

## Custom Prompt Templates

You can fully customize the LLM behavior by creating your own prompt template file:

1. **Create a custom prompt file** (e.g., `custom_prompt.txt`)
2. **Use the `{essay_text}` placeholder** in your template where the essay content should go
3. **Escape JSON braces** - If your prompt contains JSON examples, escape braces by doubling them: `{` → `{{` and `}` → `}}`
4. **Specify the template file** using the `--prompt` flag

### Default Prompt Template

The default template is at `core/prompt_template.txt`. You can:
- Copy it and modify the instructions
- Change the output format (JSON structure)
- Adjust scoring criteria
- Add custom evaluation categories

**Example custom prompt:**
```
请作为高考作文阅卷老师，按照以下标准批改作文：

批改标准：
- 内容完整性 (30分)
- 语言表达 (40分)
- 结构层次 (20分)
- 文采亮点 (10分)

请给出：
1. 总分和各项得分
2. 具体的修改建议
3. 亮点总结

{essay_text}

请按照以下JSON格式返回：
{{
    "score": 总分,
    "score_breakdown": {{
        "content": 内容得分,
        "language": 语言得分,
        "structure": 结构得分,
        "style": 文采得分
    }},
    "feedback": "整体评价",
    "suggestions": ["建议1", "建议2"],
    "highlights": ["亮点1", "亮点2"]
}}
```

**⚠️ Important:** Notice that all `{` and `}` in the JSON example are written as `{{` and `}}` to escape them for Python's string formatting.

**Usage:**
```bash
python essay_correction_cli.py --image essay.jpg --prompt custom_prompt.txt
```

## Output Format

The CLI produces:
1. **Console output** - Real-time progress and formatted results
2. **JSON file** (optional) - Structured data including:
   - Original extracted text
   - Corrected essay
   - Grammar corrections with explanations
   - Overall feedback
   - Suggestions for improvement
   - Scores (overall and breakdown by category)

## Workflow Architecture

```
User Image → OCRProcessor → Extracted Text → EssayCorrector → Graded/Corrected Essay → User Output
     ↓              ↓                ↓              ↓                    ↓
   Image File   PaddleOCR-VL API   Text String   OpenAI API          Structured Results
```

## Error Handling

- FileNotFoundError: Image file doesn't exist
- RequestException: API calls fail (OCR or LLM)
- ConfigurationError: Missing required environment variables
- All errors include clear messages and helpful context

**Debug Mode:** Use `--debug` flag to see full stack traces

## Key Classes and Methods

### OCRProcessor (core/ocr_processor.py)
- `__init__(api_url, api_token)` - Initialize with API credentials
- `process_image(image_path)` - Extract text from image
- Returns: `{"text": str, "images": dict, "raw_result": dict}`

### EssayCorrector (core/llm_correction.py)
- `__init__(api_key, api_base, model)` - Initialize with LLM credentials
- `correct_essay(essay_text, custom_prompt_path=None)` - Correct and grade essay
- Reads prompt from `core/prompt_template.txt` or custom file
- Returns: Structured dict with corrected text, feedback, and scores

### Config (core/config.py)
- Global instance: `config`
- Methods: `validate()` returns (is_valid, errors_list)
- Loads from environment variables with sensible defaults

## Future Enhancements

The codebase is structured to support:
- Async processing for batch operations
- Alternative OCR/LLM providers
- Web interface
- Database storage for correction history
- Custom grading rubrics
