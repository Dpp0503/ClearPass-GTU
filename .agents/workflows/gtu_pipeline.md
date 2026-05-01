---
description: Automatically fetch, parse, deduplicate, and generate an AI study guide for a GTU subject.
---

When the user asks to run the GTU pipeline, follow these exact automation steps:

1. Look in the user's prompt to identify the `subject_code` (e.g. 3160714) and the `years` (e.g. W2022, S2022). If they haven't provided them, ask!
2. Run `python pdf_mcp_server/syllabus_download.py {subject_code}` using `run_command`.
3. Run `python pdf_mcp_server/download.py` using `run_command`.
4. Use `send_command_input` to feed the `subject_code` into the active terminal, and then feed the `years`. Wait until Phase 1 successfully downloads the PDFs.
5. Run `python pdf_mcp_server/extract.py {subject_code}` using `run_command`.
6. Run `python pdf_mcp_server/parser.py {subject_code}` using `run_command`.
7. Run `python pdf_mcp_server/text_normalization.py {subject_code}` using `run_command`.
8. Run `python pdf_mcp_server/semantics.py {subject_code}` using `run_command`.
9. Finally, run `python pdf_mcp_server/bot.py {subject_code}` using `run_command`. Wait for the UI automation process to finish building the guide. 
10. Confirm if `{subject_code}_Master_Guide.md` was successfully created and display a brief summary of the final Markdown artifact to the user!