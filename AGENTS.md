# AGENTS.md — web-info-extractor

## 项目目标与主要功能

本项目是一个简单的 Python 网页信息提取工具，用于 OSSDT-26 课程 Assignment3。

- 输入：一个网页 URL。
- 输出：网页标题、页面中有效超链接的绝对 URL 列表、去重后的链接数量。
- 核心行为：使用 `requests` 获取 HTML，使用 `beautifulsoup4` 解析 HTML；把相对链接转为绝对链接，只保留 HTTP/HTTPS 链接，按首次出现顺序去重；缺少标题时返回空字符串；对 HTTP 请求失败做合理异常处理并设置超时。

## 开发工具

- `uv`：管理 Python 版本、虚拟环境、运行时依赖与开发依赖，以及依赖锁定（`uv.lock`）。
- `requests`、`beautifulsoup4`：指定的运行时依赖，必须实际参与功能实现。
- `pytest`、`pytest-cov`、`ruff`、`pre-commit`：后续阶段引入的测试与代码质量工具。
- Git：按六个阶段逐步提交，记录项目演进。

## 代码组织与基本编码规范

- 采用 src layout：`src/web_info_extractor/` 存放业务代码，`tests/` 存放自动化测试。
- HTML 解析逻辑与 HTTP 请求逻辑分离：至少一个负责 HTML 解析的纯函数，以及一个负责网页获取与信息提取的类，便于独立测试。
- 核心业务代码建议控制在 100 行左右，原则上不超过 150 行（不计测试、配置文件、注释及空行）。
- 遵循 PEP 8，代码风格与 Ruff 默认规则保持一致（行宽 88，检查 `E4`、`E7`、`E9`、`F`）。
- 对外暴露的函数与类应有清晰的名称与职责，避免引入与需求无关的依赖或抽象。

## 对 Coding Agent 开发行为的要求

1. 只实现本文件与作业要求中明确规定的功能，不擅自添加 GUI、Web 服务、复杂 CLI 框架或额外第三方依赖。
2. 先完成本指令文件，再编写功能代码；功能实现完成后，再补测试与质量检查配置。
3. 修改代码时保持最小改动，不要顺手重构无关文件，也不要改动 `AGENTS.md` 中尚未对应的实际配置描述。
4. 功能代码必须可被不依赖真实网站的单元测试覆盖；HTTP 请求应便于通过 Mock/Stub 替换。
5. 不要使用 `# pragma: no cover` 或不合理的排除配置人为提高覆盖率。
6. 所有命令与结论以实际执行结果为准，不得编造运行输出或提交历史。

## 实际项目结构

```text
web-info-extractor/
├── AGENTS.md                        # 本文件，项目级 Agent 指令
├── README.md                        # 项目说明与运行方式
├── pyproject.toml                   # 依赖、构建配置与 Ruff 配置
├── uv.lock                          # uv 解析后的依赖锁定文件
├── .pre-commit-config.yaml          # pre-commit 的 Ruff Lint/Format 钩子
├── src/web_info_extractor/
│   ├── __init__.py                  # CLI 入口 main()
│   └── extractor.py                 # parse_html() 与 WebInfoExtractor
└── tests/
    └── test_extractor.py            # 使用 FakeResponse 的单元测试
```

- `parse_html(html, base_url)`：纯函数，负责解析标题与去重后的绝对 HTTP/HTTPS 链接。
- `WebInfoExtractor`：负责 `requests.get` 请求、超时、HTTP 错误检查与结果格式化。
- `main()`：命令行入口，支持位置参数或从标准输入读取 URL，捕获 `requests.RequestException`。

## 测试、覆盖率与质量检查命令

所有命令均在项目根目录通过 `uv run` 执行，由 uv 自动使用 `.venv`：

```bash
# 运行入口
uv run web-info-extractor https://example.com/

# 自动化测试与覆盖率（语句覆盖率需 100%，分支覆盖率至少 50%）
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing

# Ruff 静态检查与格式检查
uv run ruff check .
uv run ruff format --check .

# 安装 Git Hook 并全量运行 pre-commit
uv run pre-commit install
uv run pre-commit run --all-files
```

## 后续修改的额外要求

1. 新增或修改业务代码后，必须同步补充使用 Mock/Stub 的 pytest 测试，保持不依赖真实网站。
2. 提交前确认语句覆盖率仍为 100%、分支覆盖率不低于 50%，且不使用 `# pragma: no cover` 或排除配置。
3. 提交前确保 `uv run ruff check .`、`uv run ruff format --check .` 与 `uv run pre-commit run --all-files` 均通过；pre-commit 钩子会在 `git commit` 时自动执行 Ruff 检查。
4. 依赖变更使用 `uv add` / `uv add --dev`，并同步提交更新后的 `pyproject.toml` 与 `uv.lock`。
5. 保持 Git 历史按阶段清晰推进，Commit 说明准确概括改动。
