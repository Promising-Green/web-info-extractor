# web-info-extractor

一个使用 `uv`、`requests` 和 `beautifulsoup4` 实现的简单网页信息提取工具，用于 OSSDT-26 Assignment3。

给定网页 URL，输出网页标题、有效超链接的绝对 URL 列表（按首次出现顺序去重，仅保留 HTTP/HTTPS）及去重后的链接数量。

## 运行

```bash
uv run web-info-extractor https://example.com/
```

不带参数运行时会从标准输入读取 URL。

## 测试与质量检查

```bash
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```
