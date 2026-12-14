#!/usr/bin/env python3
"""Zero-dependency Python stdlib OOXML (.docx) exporter for Hebrew legal counsel review packs."""

import argparse
import html
import json
import os
import zipfile


def md_to_ooxml_paragraphs(md_text: str) -> str:
    paras = []
    for raw_line in md_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        is_heading = line.startswith("#")
        clean = line.lstrip("#").strip().replace("**", "").replace("`", "")
        escaped = html.escape(clean)
        ppr = "<w:pPr><w:bidi/><w:jc w:val='right'/></w:pPr>"
        sz = "28" if is_heading else "22"
        bold = "<w:b/>" if is_heading else ""
        rpr = f"<w:rPr><w:rtl/>{bold}<w:sz w:val='{sz}'/></w:rPr>"
        paras.append(f"<w:p>{ppr}<w:r>{rpr}<w:t xml:space='preserve'>{escaped}</w:t></w:r></w:p>")
    return "\n".join(paras)


def export_docx(comp_dir: str, output_docx: str) -> dict:
    sections = []
    gap_p = os.path.join(comp_dir, "gap-analysis.md")
    if os.path.isfile(gap_p):
        with open(gap_p, "r", encoding="utf-8") as f:
            sections.append(("gap-analysis.md", f.read()))

    drafts_dir = os.path.join(comp_dir, "drafts")
    if os.path.isdir(drafts_dir):
        for fn in sorted(os.listdir(drafts_dir)):
            if fn.endswith(".md"):
                with open(os.path.join(drafts_dir, fn), "r", encoding="utf-8") as f:
                    sections.append((fn, f.read()))

    combined_md = "\n\n---\n\n".join(f"# {title}\n\n{body}" for title, body in sections) or "# Compliance Review Pack\n"
    body_xml = md_to_ooxml_paragraphs(combined_md)

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Default Extension="xml" ContentType="application/xml"/>\n'
        '  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>\n'
        '</Types>'
    )

    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>\n'
        '</Relationships>'
    )

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">\n'
        '  <w:body>\n'
        f'    {body_xml}\n'
        '    <w:sectPr><w:bidi/></w:sectPr>\n'
        '  </w:body>\n'
        '</w:document>'
    )

    os.makedirs(os.path.dirname(os.path.abspath(output_docx)), exist_ok=True)
    with zipfile.ZipFile(output_docx, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", document_xml)

    return {"status": "ok", "output_docx": output_docx, "sections_included": [s[0] for s in sections]}


def main() -> int:
    ap = argparse.ArgumentParser(description="Export compliance gap-analysis and Hebrew drafts to .docx for legal counsel.")
    ap.add_argument("--compliance-dir", default="compliance")
    ap.add_argument("--output", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    out = args.output or os.path.join(args.compliance_dir, "lawyer-review-pack.docx")
    res = export_docx(args.compliance_dir, out)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Exported {out} ({len(res['sections_included'])} sections)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
