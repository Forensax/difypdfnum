import io
import os
from collections.abc import Generator
from typing import Any

import httpx
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from pypdf import PdfReader


class PdfPageCountTool(Tool):
    def _normalize_file_url(self, file_url: str, files_url: str | None = None) -> str:
        if file_url.startswith("http://") or file_url.startswith("https://"):
            return file_url

        if file_url.startswith("/"):
            base_url = (files_url or os.getenv("FILES_URL", "")).strip().rstrip("/")
            if not base_url:
                raise ValueError(
                    "Detected relative file URL from Dify. "
                    "Please pass `files_url` from workflow variables or set FILES_URL in plugin .env, "
                    "e.g. https://your-dify-domain"
                )
            return f"{base_url}{file_url}"

        raise ValueError(f"Unsupported file URL: {file_url}")

    def _download_file(self, file_url: str) -> bytes:
        try:
            response = httpx.get(file_url, timeout=30)
            response.raise_for_status()
            return response.content
        except httpx.HTTPError as exc:
            raise ValueError("Failed to download uploaded file from Dify.") from exc

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        upload_file = tool_parameters.get("file")
        if upload_file is None:
            raise ValueError("`file` is required.")

        files_url = tool_parameters.get("files_url")
        if isinstance(files_url, str):
            files_url = files_url.strip() or None
        elif files_url is not None:
            files_url = str(files_url)

        file_name = getattr(upload_file, "filename", "")
        file_url = getattr(upload_file, "url", "")
        file_blob = None

        if file_url:
            normalized_url = self._normalize_file_url(file_url, files_url)
            file_blob = self._download_file(normalized_url)
        else:
            file_blob = getattr(upload_file, "blob", None)

        if not file_name:
            raise ValueError("Uploaded file name is missing.")
        if file_blob is None:
            raise ValueError("Uploaded file content is missing.")

        extension = os.path.splitext(file_name)[1].lower()
        if extension != ".pdf":
            raise ValueError("Only PDF files are supported.")

        try:
            pdf_reader = PdfReader(io.BytesIO(file_blob))
        except Exception as exc:
            raise ValueError("Failed to parse PDF file.") from exc

        if pdf_reader.is_encrypted:
            try:
                pdf_reader.decrypt("")
            except Exception as exc:
                raise ValueError("Encrypted PDF is not supported.") from exc
            if pdf_reader.is_encrypted:
                raise ValueError("Encrypted PDF is not supported.")

        page_count = len(pdf_reader.pages)
        file_size_bytes = len(file_blob)

        result = {
            "file_name": file_name,
            "file_size_bytes": file_size_bytes,
            "page_count": page_count,
        }

        yield self.create_variable_message("file_name", file_name)
        yield self.create_variable_message("file_size_bytes", file_size_bytes)
        yield self.create_variable_message("page_count", page_count)
        yield self.create_json_message(result)
        yield self.create_text_message(f"{file_name} total pages: {page_count}")
