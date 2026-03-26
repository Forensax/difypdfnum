import io
import os
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from pypdf import PdfReader


class PdfPageCountTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        upload_file = tool_parameters.get("file")
        if upload_file is None:
            raise ValueError("`file` is required.")

        file_name = getattr(upload_file, "filename", "")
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
