# PDF Page Counter (Dify Plugin)

This is a Dify Tool plugin for workflow/chatflow nodes.

It accepts an uploaded PDF file and returns its page count.

## Features

- Input: one uploaded PDF file
- Output variables:
  - `page_count` (integer)
  - `file_name` (string)
  - `file_size_bytes` (integer)
- Also returns text and JSON messages for easy debugging

## Quick Start

1. Install dependencies.
2. Copy `.env.example` to `.env` and fill your remote debug values.
3. Run plugin in development mode:

```bash
python -m main
```

## Package Plugin

```bash
dify plugin package ./
```
