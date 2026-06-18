# Agent Utility Toolkit Repo 規劃

## 1. 專案定位

這個 repo 的核心定位是「給 AI coding agents 使用的本機文件與輸出處理工具箱」，不是另一個 agent framework。它要解決 agents 在 shell 環境中遇到的高摩擦問題：PDF/Office 文件不可讀、OCR 失敗、中文編碼亂碼、巨大檔案一次吐爆 context、轉檔工具參數難記、外部依賴缺失時錯誤不清楚。

它應該提供：

- 穩定、可 script 的 CLI commands。
- 預設保守，不覆寫原檔。
- stdout 可輸出 JSON，stderr 放人類診斷。
- 對 Codex、Claude Code、Cursor、OpenHands 都好理解的 AGENTS/CLAUDE 文件。
- 對外部工具做一致 wrapper，而不是重寫 LibreOffice、Tesseract、Pandoc、OCRmyPDF。

它不應該做：

- 不做完整 MCP server 作為第一入口，MCP 可作為 P2 wrapper。
- 不做大型 RAG 平台、向量資料庫、agent orchestration。
- 不預設呼叫雲端 LLM 或第三方 API。
- 不把 GPL/AGPL 風險套件放進核心依賴；例如 PyMuPDF 是 AGPL/商業雙授權，應列 optional extra。
- 不承諾「完美轉檔」；必須回報 partial success、warnings、artifact paths。

與一般 CLI 的差異：它是 agent-first CLI，預設有 JSON schema、token budget、可恢復錯誤、範例 prompt、文件讀取策略。

與 MCP server 的差異：CLI 可在任何 agent shell 立即使用；MCP 是後續可選包裝層。CLI 是最小共同介面。

與 Python package 的差異：Python API 是內部可重用層，對 agents 的公共介面仍是 `autk ...` commands。

## 2. 核心使用場景

- Agent 收到 PDF/DOCX/XLSX/PPTX，需要先偵測、轉成 Markdown/Text/JSON，再小量讀取。
- Agent 遇到掃描 PDF，需要產生 searchable PDF 與 sidecar text。
- Agent 遇到 Big5/GBK/CP950/UTF-8 混亂中文檔案，需要偵測、預覽、修復到 UTF-8。
- Agent 要讀大型 log、CSV、Markdown、PDF，不應一次 dump 全文，而是建立 manifest、chunk index、page ranges。
- Agent 不知道 LibreOffice/Tesseract/Pandoc 是否可用，需要 `doctor` 給可解析診斷。
- Agent 要在 CI 或 Docker 中重現文件處理流程。

## 3. 建議技術棧

推薦 Python-first：

- Language：Python 3.11+。
- Package manager：`uv`，因為官方支援 standalone installer、PyPI、Homebrew、Docker 等多種安裝方式。
- CLI：Typer。
- Lint/format：Ruff。
- Schema：Pydantic v2。
- PDF core：`pypdf` 作為核心依賴，BSD-3-Clause。
- Encoding：`chardet` 7 或 `charset-normalizer`；chardet 支援 streaming detection。
- External wrappers：LibreOffice、OCRmyPDF、Tesseract、Pandoc。
- Optional heavy modules：Docling、MarkItDown、Apache Tika、PyMuPDF。

已查證重點：

- 本 workspace 目前是空 git repo，只有 `.git`。
- 本機 `rtk --help` 可用；`rtk` 提供 `read`、`pipe`、`init --codex` 等 agent/token 壓縮相關能力。
- `rtk-ai/rtk` 是 Apache-2.0，定位為減少 LLM token 的 CLI proxy。

## 4. Repo 架構設計

建議 package：

- PyPI package：`agent-utility-toolkit`。
- Python module：`autk`。
- CLI command：`autk`。
- 授權：MIT 或 Apache-2.0；若要更貼近 rtk/agent tooling 生態，建議 Apache-2.0。

資料夾結構：

```text
.
├── pyproject.toml
├── uv.lock
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── LICENSE
├── src/autk/
│   ├── cli.py
│   ├── core/
│   │   ├── config.py
│   │   ├── errors.py
│   │   ├── jsonio.py
│   │   ├── subprocess.py
│   │   ├── schemas.py
│   │   └── tokens.py
│   ├── modules/
│   │   ├── doctor.py
│   │   ├── inspect.py
│   │   ├── read.py
│   │   ├── convert.py
│   │   ├── ocr.py
│   │   ├── encoding.py
│   │   └── pack.py
│   ├── integrations/
│   │   ├── libreoffice.py
│   │   ├── ocrmypdf.py
│   │   ├── tesseract.py
│   │   ├── pandoc.py
│   │   ├── rtk.py
│   │   └── docling.py
│   └── plugins/
│       ├── api.py
│       └── registry.py
├── docs/
├── examples/
├── tests/
│   ├── fixtures/
│   └── integration/
├── docker/
│   └── Dockerfile
└── scripts/
    ├── install-system-deps-ubuntu.sh
    └── install-system-deps-macos.sh
```

Plugin/module 設計：

- MVP 先做內建 registry，不開放任意第三方 plugin loading。
- 每個 module 宣告 `name`、`commands`、`dependencies`、`input_types`、`output_types`、`danger_level`。
- P1 再支援 Python entry points：`autk.plugins`。
- 所有 integrations 只能透過安全 subprocess wrapper 呼叫外部 binary，不用 shell interpolation。

設定檔：

- 專案層：`.autk.toml`。
- 使用者層：`$XDG_CONFIG_HOME/autk/config.toml` 或 macOS `~/Library/Application Support/autk/config.toml`。
- 環境變數覆寫：`AUTK_OUTPUT=json`、`AUTK_TOKEN_BUDGET=6000`、`AUTK_CACHE_DIR=...`。
- 重要欄位：`default_output`、`token_budget`、`max_bytes`、`max_pages`、`ocr_languages`、`timeouts`、`external_paths`、`cache_dir`、`allow_network=false`。

跨平台策略：

- macOS/Linux 為 primary。
- Windows 為 best effort；OCR/LibreOffice 建議 WSL 或 Docker。
- Docker image 提供完整工具鏈，避免本機依賴地獄。
- 所有路徑處理使用 `pathlib`，測試覆蓋空白、中文、括號路徑。

## 5. CLI Command 設計

全域規則：

```bash
autk <command> --help
autk <command> --json
autk <command> --output path
autk <command> --token-budget 6000
autk <command> --timeout 120
```

P0 commands：

```bash
autk doctor --json
autk inspect file.pdf --json
autk read file.pdf --pages 1-3 --format markdown
autk read big.log --chunk 4 --json
autk convert input.docx --to pdf --output out/input.pdf --json
autk convert input.docx --to md --output out/input.md --json
autk ocr pdf scan.pdf --lang eng+chi_tra --output out/searchable.pdf --sidecar out/scan.txt --json
autk encoding detect suspect.txt --json
autk encoding fix suspect.txt --to utf-8 --output fixed.txt --json
autk pack create ./docs --token-budget 12000 --output context-pack.json
```

P1 commands：

```bash
autk tables extract report.pdf --output tables/ --json
autk image ocr page.png --lang chi_tra+eng --json
autk markdownify input.pptx --engine markitdown --output out.md --json
autk rtk doctor --json
autk tokens count out.md --model gpt-5 --json
```

命名原則：

- 動詞短、穩定、可猜。
- 子命令依資料處理階段排列：`inspect -> convert/ocr -> read/pack -> extract`。
- JSON flag 一律 `--json`，格式選擇一律 `--format` 或 `--to`。
- 所有會產生檔案的 command 回傳 artifact paths，不直接塞大量內容到 stdout。

## 6. MVP 工具清單

### P0

| 工具 | 功能 | Agent 使用場景 | 整合 | CLI 範例 | I/O | 失敗處理 |
|---|---|---|---|---|---|---|
| `doctor` | 檢查 Python、外部 binary、版本、語言包 | 任務開始前確認能力 | `which`、`soffice`、`tesseract`、`ocrmypdf`、`pandoc`、`rtk` | `autk doctor --json` | JSON capability report | `DEPENDENCY_MISSING`，附安裝建議 |
| `inspect` | 偵測檔案類型、大小、頁數、文字層、編碼 | 決定要 OCR、轉檔或分段讀 | `pypdf`、`zipfile`、`chardet` | `autk inspect report.pdf --json` | JSON metadata | 不支援格式回 `UNSUPPORTED_FORMAT` |
| `read` | token-aware 讀取文字、PDF 頁面、chunk、line range | 避免一次讀爆 context | `pypdf`、內建 streaming reader | `autk read big.md --chunk 2 --json` | Markdown/Text/JSON | 超過 budget 回 manifest + chunk hints |
| `convert` | Office/Markdown/HTML/PDF 基礎轉檔 | DOCX/PPTX/XLSX 轉 PDF/MD/TXT | LibreOffice、Pandoc、MarkItDown optional | `autk convert a.docx --to pdf --output a.pdf --json` | artifact path + logs | timeout、格式錯誤、binary missing |
| `ocr pdf` | 掃描 PDF 變 searchable PDF + sidecar text | 合約、掃描公文、發票 | OCRmyPDF + Tesseract | `autk ocr pdf scan.pdf --lang eng+chi_tra --sidecar scan.txt --json` | PDF/TXT + JSON | 已有文字層預設 skip，需 `--force` |
| `encoding detect/fix` | 中文編碼偵測與轉 UTF-8 | Big5/CP950/GBK 亂碼 | chardet、charset-normalizer、Python codecs | `autk encoding fix bad.csv --output fixed.csv --json` | UTF-8 file + report | confidence 低時需 `--from` |
| `pack create` | 建立 context pack：TOC、chunks、metadata、摘要片段 | 大型 repo/docs 給 agent 分段讀 | 內建 tokenizer estimator，可偵測 rtk | `autk pack create docs --token-budget 10000 --output pack.json` | JSON pack | binary/過大檔案跳過並列 warnings |

### P1

| 工具 | 功能 | Agent 使用場景 | 整合 | CLI 範例 | I/O | 失敗處理 |
|---|---|---|---|---|---|---|
| `tables extract` | PDF/DOCX/XLSX 表格抽 CSV/JSON | 財報、規格表、報價單 | pdfplumber/Camelot/Docling | `autk tables extract report.pdf --output tables --json` | CSV/JSON | 表格信心低，標記 `low_confidence` |
| `image ocr` | PNG/JPEG/TIFF OCR | 截圖、掃描單頁 | Tesseract | `autk image ocr page.png --lang chi_tra+eng --json` | text/tsv/json | 低解析度提示預處理 |
| `markdownify` | 多格式轉 Markdown | agent 讀 Office、HTML、PPTX | MarkItDown | `autk markdownify deck.pptx -o deck.md --json` | MD + assets | 保留 unsupported media warnings |
| `docling convert` | 結構化文件 JSON/DocTags | 複雜 PDF、layout/table extraction | Docling | `autk docling convert paper.pdf --to json` | JSON/MD/DocTags | 模型下載/記憶體不足 |
| `rtk doctor` | 檢查 rtk 並輸出 agent 建議 | 終端輸出壓縮 | rtk CLI | `autk rtk doctor --json` | JSON + recommended commands | 未安裝則提示 |
| `tokens count` | 粗估 token、切 chunk | 控制 context 成本 | tiktoken optional | `autk tokens count file.md --json` | counts | unknown model fallback |

### P2

- `autk mcp serve`：把 CLI 包成 MCP tools。
- `autk search`：本機輕量全文索引，不做向量 DB。
- `autk redact`：文件遮罩與安全輸出。
- `autk batch`：批次 OCR/convert pipeline。
- `autk cache`：可重用 artifact cache。
- `autk benchmark`：文件 fixture benchmark 與轉檔品質報告。
- `autk agent install`：為 Codex/Claude/Cursor/OpenHands 安裝對應 instructions。
- `autk tika extract`：Apache Tika optional broad-format extraction。

## 7. Agent-facing 文件設計

### AGENTS.md

目標：讓 Codex/OpenHands 類 agent 一讀就知道如何省 token。

內容：

- 「先跑 `autk doctor --json`」。
- 檔案處理決策樹：`inspect -> ocr/convert -> read/pack`。
- 每個 P0 command 的最短範例。
- 規則：不要 `cat` 大檔；用 `autk read --chunk`。
- 規則：不要覆寫原檔；指定 `--output`。
- JSON parsing 範例。
- rtk 可用時：終端輸出類任務優先 `rtk read`、`rtk pipe`、`rtk git`；文件處理用 `autk`。

### CLAUDE.md

目標：給 Claude Code 的簡短操作規則。

內容：

- 和 AGENTS.md 同步，但更短。
- 強調 command retry 策略。
- 大型輸出使用 `--json` 與 artifact path。
- OCR/LibreOffice 失敗時先跑 `autk doctor --json`。

### README.md

目標：給人類安裝與理解。

內容：

- 專案一句話。
- Quickstart。
- P0 command table。
- Installation：PyPI/uv、Docker、Homebrew later。
- External dependencies matrix。
- License policy。
- Security/privacy：本機處理、預設不傳網路。
- Roadmap。

### examples/

建議範例：

```text
examples/
├── ocr-scanned-pdf.md
├── convert-docx-to-markdown.md
├── repair-chinese-encoding.md
├── read-large-log-with-chunks.md
├── build-context-pack.md
└── agent-prompts/
    ├── codex.md
    ├── claude-code.md
    └── cursor.md
```

### docs/

建議文件：

```text
docs/
├── architecture.md
├── cli-reference.md
├── json-schema.md
├── external-dependencies.md
├── error-codes.md
├── token-budgeting.md
├── encoding-chinese.md
├── ocr-workflows.md
├── office-conversion.md
└── contributing.md
```

## 8. 安裝與部署策略

一次安裝全部工具：

```bash
uv tool install "agent-utility-toolkit[all]"
autk doctor
```

本機最小安裝：

```bash
uv tool install agent-utility-toolkit
autk doctor --json
```

Docker：

```bash
docker run --rm -v "$PWD:/work" ghcr.io/<org>/agent-utility-toolkit:latest autk doctor
docker run --rm -v "$PWD:/work" ghcr.io/<org>/agent-utility-toolkit:latest autk ocr pdf /work/scan.pdf --output /work/out.pdf --json
```

Docker image 變體：

- `latest`：P0 外部工具完整。
- `slim`：只含 Python core，不含 LibreOffice/OCR。
- `docling`：含 Docling/VLM optional dependencies。

系統依賴處理：

- macOS：Homebrew instructions。
- Ubuntu/Debian：apt script。
- Windows：先支援 pure Python；OCR/Office 推薦 Docker/WSL。
- `doctor` 必須列出每個 missing dependency 的平台安裝提示。

## 9. 外部工具整合策略

- LibreOffice：以 `soffice --headless` 轉 Office；每次使用獨立 temp profile，避免 profile lock。
- OCRmyPDF：作為 PDF OCR 主入口；支援多語言、deskew、PDF/A、sidecar。它使用 Tesseract。
- Tesseract：OCR engine。
- Pandoc：文字/markup 轉換。
- Docling：P1 optional；CLI 支援 Markdown/HTML/JSON/DocTags 與 pipeline 選擇。
- Apache Tika：P2 optional；適合超廣格式 metadata/text extraction。
- rtk：不 vendor、不重寫；偵測並教 agent 何時使用。rtk 解決 terminal output 壓縮，本 repo 解決 document/file processing。

授權策略：

- Core dependencies 必須 permissive 優先。
- MPL-2.0 工具可作外部 CLI 整合。
- GPL/Pandoc 作外部 binary 使用；Docker bundling 需附 notices。
- AGPL/PyMuPDF 不放 core，只放明確 extra：`[fast-pdf-agpl]`。

## 10. 錯誤處理與 JSON 輸出規範

成功 JSON：

```json
{
  "ok": true,
  "command": "autk inspect",
  "version": "0.1.0",
  "input": {"path": "report.pdf"},
  "output": {"format": "json"},
  "artifacts": [],
  "warnings": [],
  "metrics": {
    "duration_ms": 128,
    "bytes_in": 120394,
    "tokens_estimated": 3400
  },
  "data": {}
}
```

錯誤 JSON：

```json
{
  "ok": false,
  "command": "autk convert",
  "error": {
    "code": "DEPENDENCY_MISSING",
    "message": "LibreOffice executable was not found.",
    "hint": "Install LibreOffice or use the Docker image."
  },
  "warnings": [],
  "partial_artifacts": []
}
```

Exit codes：

- `0` success。
- `1` usage/config error。
- `2` input missing or unsupported。
- `3` dependency missing。
- `4` conversion/OCR/extraction failed。
- `5` timeout。
- `6` partial output only。
- `7` permission denied。
- `8` internal error。

規範：

- stdout 只放 machine-readable payload 或 requested content。
- stderr 放 progress、warnings、人類摘要。
- 大內容預設寫檔，JSON 回 artifact path。
- 所有 partial success 必須 `ok=true` 但有 `warnings`，除非無可用 artifact。
- 任何可能覆寫原檔的操作都需要 `--overwrite` 或 `--in-place`。

## 11. 測試策略

Unit tests：

- schema serialization。
- error mapping。
- config precedence。
- path handling。
- encoding detection/fix。
- chunking/token budget。

Integration tests：

- tiny PDF with text layer。
- scanned PDF fixture。
- DOCX/XLSX/PPTX conversion fixtures。
- Big5/CP950/GB18030 Chinese text fixtures。
- missing dependency simulation。
- timeout simulation。

CI matrix：

- Ubuntu latest：完整 P0。
- macOS latest：Python + selected external tools。
- Windows latest：pure Python commands + path handling。
- Docker build：`slim` and `latest`。
- `ruff check`、`ruff format --check`、`pytest`、JSON schema golden tests。

驗收重點：

- 每個 CLI 有 help message。
- 每個 P0 command 支援 `--json`。
- 測試中 stdout JSON 可被 `json.loads` 解析。
- 大 fixture 不會把全文 dump 到 stdout。
- Docker 中 `autk doctor` 全部 P0 dependencies pass。

## 12. 開發 Roadmap

MVP 開發階段：

- 交付物：repo skeleton、`pyproject.toml`、`autk` CLI、P0 commands、JSON schema、AGENTS.md/CLAUDE.md/README.md、Dockerfile、fixtures、CI。
- 驗收標準：fresh clone 後 `uv run autk --help`、`uv run pytest`、Docker `autk doctor` 通過；P0 examples 全部可跑。

Beta 測試階段：

- 交付物：P1 中 `tables extract`、`markdownify`、`rtk doctor`；macOS/Linux install scripts；更多真實文件 fixtures。
- 驗收標準：至少 20 個 mixed documents 測試；失敗都有清楚 error code；agent docs 能讓 Codex/Claude 完成 OCR/轉檔/讀大檔流程。

穩定版階段：

- 交付物：v1 JSON schema freeze、versioned docs、GitHub Releases、Docker multi-arch、Homebrew formula draft、security policy、contributing guide。
- 驗收標準：semver policy 明確；P0/P1 無 breaking JSON changes；CI green；外部依賴授權清單完整。

## 13. 可直接交給 Coding Agent 的開發 Prompt

```markdown
你是一名資深 Python CLI/tooling engineer。請在目前空 repo 中建立一個開源 agent utility toolkit，package 名稱暫定 `agent-utility-toolkit`，CLI command 為 `autk`。

目標：
建立一個可透過 `uv tool install` 或 Docker 使用的 CLI 工具包，讓 Codex、Claude Code、Cursor、OpenHands 等 agents 能穩定處理 PDF、Office、OCR、中文編碼、巨大檔案讀取與 token-aware context pack。

技術決策：
- Python 3.11+
- `src/autk` layout
- Typer CLI
- Pydantic v2 schemas
- Ruff + pytest
- uv/pyproject.toml
- stdout 支援 JSON，stderr 放診斷
- 預設不覆寫原檔
- P0 core dependency 避免 AGPL；PyMuPDF 不放 core

請建立：
1. Repo skeleton：
   - `pyproject.toml`
   - `src/autk/cli.py`
   - `src/autk/core/{config.py,errors.py,jsonio.py,subprocess.py,schemas.py,tokens.py}`
   - `src/autk/modules/{doctor.py,inspect.py,read.py,convert.py,ocr.py,encoding.py,pack.py}`
   - `src/autk/integrations/{libreoffice.py,ocrmypdf.py,tesseract.py,pandoc.py,rtk.py}`
   - `tests/`
   - `docs/`
   - `examples/`
   - `docker/Dockerfile`
   - `README.md`
   - `AGENTS.md`
   - `CLAUDE.md`

2. CLI commands：
   - `autk doctor --json`
   - `autk inspect PATH --json`
   - `autk read PATH [--pages 1-3] [--chunk N] [--max-lines N] [--json]`
   - `autk convert PATH --to pdf|md|txt|html --output PATH --json`
   - `autk ocr pdf PATH --lang eng --output PATH [--sidecar PATH] --json`
   - `autk encoding detect PATH --json`
   - `autk encoding fix PATH --to utf-8 --output PATH --json`
   - `autk pack create PATH --token-budget N --output PATH --json`

3. JSON envelope：
   - success: `{ok, command, version, input, output, artifacts, warnings, metrics, data}`
   - error: `{ok:false, command, error:{code,message,hint}, warnings, partial_artifacts}`
   - exit codes: 0 success, 1 usage/config, 2 input unsupported/missing, 3 dependency missing, 4 processing failed, 5 timeout, 6 partial only, 7 permission, 8 internal

4. 外部工具 wrappers：
   - LibreOffice through `soffice --headless`
   - OCRmyPDF through `ocrmypdf`
   - Tesseract detection through `tesseract --version` and language listing
   - Pandoc through `pandoc --version`
   - rtk detection through `rtk --help`
   - 所有 subprocess 呼叫使用 argument list，不使用 shell string

5. 文件：
   - README：quickstart、install、command table、dependency matrix
   - AGENTS.md：agent 操作規則，強調先 `autk doctor --json`，不要 cat 大檔
   - CLAUDE.md：Claude Code 簡短版
   - docs/json-schema.md、docs/error-codes.md、docs/external-dependencies.md
   - examples：OCR、DOCX to Markdown、中文編碼修復、大檔 chunk read、context pack

6. 測試：
   - 每個 command 至少有 help test
   - JSON stdout 可被 parse
   - missing dependency 可被 mock
   - encoding detect/fix 有 Big5/UTF-8 fixtures
   - read command 不會對大檔一次輸出全文
   - `ruff check`、`ruff format --check`、`pytest`

完成後請回報：
- 建立的檔案
- 如何執行測試
- P0 commands 的範例輸出
- 尚未完成或需要真實外部 binary 才能測的部分
```

