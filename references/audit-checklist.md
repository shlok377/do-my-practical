# PDF Audit Checklist

Run both checks before presenting any PDF to the student.

## 1. Deterministic Script Audit
Execute inside `do-my-practical-pdf:latest`:
```bash
docker run --rm -v "$PWD:/work" -w /work do-my-practical-pdf:latest \
  python3 /opt/dmp/audit_pdf.py \
  --pdf "<ExportName>.pdf" \
  --html report.html \
  --expect "<RollNo>" \
  --expect "<P_ID>"
```
Verify exit code `0`. The script confirms:
- PDF opens cleanly with `pypdf` and has `>= 1` page.
- Extracted text is non-empty and includes expected roll number / practical ID substrings.
- Every `<pre><code>` block in `report.html` contains zero unescaped child HTML tags.
- Every `<img>` tag points to an existing non-empty image file.

## 2. Independent Review Pass
When the runtime supports subagents, dispatch a fresh subagent against this checklist (or perform a clean self-check inspecting the PDF/HTML/outputs directly):

1. **Identity & Metadata**: Student name, roll no, subject code, subject name, and practical ID match `personal.yaml` and `profile.md`.
2. **Pattern Completeness**: Every section required by the subject's `pdf_pattern` (`standard` or `extended`) and `learnings.md` is present with real content (no `TODO` or placeholder text).
3. **Code Integrity**: Every file in `src/` intended for submission appears verbatim in `Source Code`, with HTML/angle-bracket characters visible literally.
4. **Output Authenticity**: Every figure in `Output` is legible, unclipped, matches the real run of `src/`, and uses the right surface (`references/output-capture.md`).
5. **Visual Pagination**: No awkward mid-figure splits, empty trailing pages, or clipped code lines.

Return `APPROVED` or `REVISION_REQUIRED` with concrete fixes before notifying the student.
