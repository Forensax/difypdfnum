# PDF Page Counter (Dify Plugin)

This is a Dify Tool plugin for workflow/chatflow nodes.

It accepts an uploaded PDF file and returns its page count.

## Features

- Input: one uploaded PDF file
- Optional input: `files_url` (can be mapped from workflow environment variables)
- Output variables:
  - `page_count` (integer)
  - `file_name` (string)
  - `file_size_bytes` (integer)
- Also returns text and JSON messages for easy debugging

## Quick Start

1. Install dependencies.
2. Copy `.env.example` to `.env` and fill your remote debug values.
3. Set `FILES_URL` to your Dify external URL (for example `https://dify.example.com`).
   This is required in some environments where uploaded file URLs are relative paths.
4. Run plugin in development mode:

```bash
python -m main
```

## Workflow Usage Tip

If your Dify deployment returns relative file URLs (such as `/files/...`), set the tool node input `files_url`
from workflow environment variables, for example `{{#env.FILES_URL#}}`.

## Package Plugin

```bash
dify plugin package ./
```
