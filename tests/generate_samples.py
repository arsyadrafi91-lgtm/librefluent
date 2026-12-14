#!/usr/bin/env python3
"""Generate clean, valid OOXML sample documents (.docx, .xlsx, .pptx)
using MS Office default fonts (Calibri, Cambria, Arial, Times New Roman)
for compatibility testing and performance benchmarking.
Uses Python stdlib only (no external packages required).
"""

import os
import zipfile
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "sample-docs"


def write_zip(dest: Path, files: dict[str, str]) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path, content in files.items():
            zf.writestr(rel_path, content.encode("utf-8"))


def make_sample_docx(dest: Path) -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    doc_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
        <w:sz w:val="22"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:rPr>
      <w:rFonts w:ascii="Cambria" w:hAnsi="Cambria"/>
      <w:b/>
      <w:color w:val="2F5496"/>
      <w:sz w:val="32"/>
    </w:rPr>
  </w:style>
</w:styles>"""

    # Build a realistic multi-paragraph + table document testing Calibri, Cambria, Arial, TNR
    paragraphs = []
    paragraphs.append("""
    <w:p>
      <w:pPr><w:pStyle w:val="Heading1"/></w:pPr>
      <w:r><w:t>Laporan Uji Kompatibilitas Dokumen OOXML (LibreFluent)</w:t></w:r>
    </w:p>""")

    fonts_test = [
        ("Calibri", "Paragraf ini menggunakan font Calibri 11pt (default Microsoft Word). Panjang baris harus konsisten agar tata letak tidak bergeser saat dibuka di Linux."),
        ("Cambria", "Paragraf ini menggunakan font Cambria 11pt untuk heading dan naskah formal. Substitusi metrik Caladea menjaga lebar karakter tetap presisi."),
        ("Arial", "Paragraf ini menggunakan font Arial 11pt yang umum pada dokumen kantor dan formulir."),
        ("Times New Roman", "Paragraf ini menggunakan Times New Roman 12pt yang sering dipakai pada skripsi, jurnal, dan surat resmi."),
    ]
    for font_name, body in fonts_test:
        paragraphs.append(f"""
    <w:p>
      <w:r>
        <w:rPr><w:rFonts w:ascii="{font_name}" w:hAnsi="{font_name}"/><w:b/></w:rPr>
        <w:t xml:space="preserve">[{font_name}] </w:t>
      </w:r>
      <w:r>
        <w:rPr><w:rFonts w:ascii="{font_name}" w:hAnsi="{font_name}"/></w:rPr>
        <w:t>{body}</w:t>
      </w:r>
    </w:p>""")

    # Add a compact structured table
    table_rows = []
    headers = ["Komponen", "Target Pengalaman", "Format", "Status"]
    data = [
        ["Writer", "Word Ribbon + Shortcuts", ".docx", "Phase 1"],
        ["Calc", "Excel Ribbon + Formulas", ".xlsx", "Phase 1"],
        ["Impress", "PowerPoint 16:9 Ribbon", ".pptx", "Phase 1"],
        ["Fonts", "Metric-Compatible Pack", "Fontconfig", "Phase 1"],
    ]
    for row_idx, row in enumerate([headers] + data):
        cells = []
        for col in row:
            bold = "<w:b/>" if row_idx == 0 else ""
            cells.append(f"""
        <w:tc>
          <w:p><w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>{bold}</w:rPr><w:t>{col}</w:t></w:r></w:p>
        </w:tc>""")
        table_rows.append(f"<w:tr>{''.join(cells)}</w:tr>")

    table_xml = f"""
    <w:tbl>
      <w:tblPr>
        <w:tblBorders>
          <w:top w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
          <w:bottom w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
          <w:left w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
          <w:right w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
          <w:insideH w:val="single" w:sz="4" w:space="0" w:color="D9D9D9"/>
          <w:insideV w:val="single" w:sz="4" w:space="0" w:color="D9D9D9"/>
        </w:tblBorders>
      </w:tblPr>
      {''.join(table_rows)}
    </w:tbl>"""

    document = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {''.join(paragraphs)}
    {table_xml}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
    </w:sectPr>
  </w:body>
</w:document>"""

    write_zip(dest, {
        "[Content_Types].xml": content_types,
        "_rels/.rels": rels,
        "word/_rels/document.xml.rels": doc_rels,
        "word/styles.xml": styles,
        "word/document.xml": document,
    })


def make_sample_xlsx(dest: Path) -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>"""

    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    wb_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    workbook = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Anggaran" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""

    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><sz val="11"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><name val="Calibri"/></font>
  </fonts>
  <fills count="1"><fill><patternFill patternType="none"/></fill></fills>
  <borders count="1"><border/></borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="2">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>
  </cellXfs>
</styleSheet>"""

    sheet1 = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    <row r="1">
      <c r="A1" t="inlineStr" s="1"><is><t>Item</t></is></c>
      <c r="B1" t="inlineStr" s="1"><is><t>Qty</t></is></c>
      <c r="C1" t="inlineStr" s="1"><is><t>Harga</t></is></c>
      <c r="D1" t="inlineStr" s="1"><is><t>Subtotal</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>Lisensi Open Source</t></is></c>
      <c r="B2"><v>10</v></c>
      <c r="C2"><v>0</v></c>
      <c r="D2"><f>B2*C2</f></c>
    </row>
    <row r="3">
      <c r="A3" t="inlineStr"><is><t>Pelatihan Migrasi</t></is></c>
      <c r="B3"><v>5</v></c>
      <c r="C3"><v>150000</v></c>
      <c r="D3"><f>B3*C3</f></c>
    </row>
    <row r="4">
      <c r="A4" t="inlineStr"><is><t>Dukungan Tim</t></is></c>
      <c r="B4"><v>2</v></c>
      <c r="C4"><v>250000</v></c>
      <c r="D4"><f>B4*C4</f></c>
    </row>
    <row r="5">
      <c r="A5" t="inlineStr" s="1"><is><t>Total</t></is></c>
      <c r="B5"><f>SUM(B2:B4)</f></c>
      <c r="C5"><f>AVERAGE(C2:C4)</f></c>
      <c r="D5"><f>SUM(D2:D4)</f></c>
    </row>
    <row r="6">
      <c r="A6" t="inlineStr" s="1"><is><t>Status</t></is></c>
      <c r="B6"><f>IF(D5&gt;1000000,"Hemat","Efisien")</f></c>
    </row>
  </sheetData>
</worksheet>"""

    write_zip(dest, {
        "[Content_Types].xml": content_types,
        "_rels/.rels": rels,
        "xl/_rels/workbook.xml.rels": wb_rels,
        "xl/workbook.xml": workbook,
        "xl/styles.xml": styles,
        "xl/worksheets/sheet1.xml": sheet1,
    })


def make_sample_pptx(dest: Path) -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>
</Types>"""

    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""

    pres_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>
</Relationships>"""

    presentation = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst>
  <p:sldSz cx="12192000" cy="6858000"/>
  <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>"""

    slide1 = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr/>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr>
          <a:xfrm><a:off x="914400" y="1371600"/><a:ext cx="10363200" cy="1828800"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
        </p:spPr>
        <p:txBody>
          <a:bodyPr/>
          <a:lstStyle/>
          <a:p>
            <a:r>
              <a:rPr lang="id-ID" sz="4000" b="1"><a:latin typeface="Calibri"/></a:rPr>
              <a:t>LibreFluent: Open-Source Office Suite</a:t>
            </a:r>
          </a:p>
          <a:p>
            <a:r>
              <a:rPr lang="id-ID" sz="2000"><a:latin typeface="Calibri"/></a:rPr>
              <a:t>Ringan, familier, dan kompatibel penuh untuk migrasi ke Linux.</a:t>
            </a:r>
          </a:p>
        </p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:sld>"""

    write_zip(dest, {
        "[Content_Types].xml": content_types,
        "_rels/.rels": rels,
        "ppt/_rels/presentation.xml.rels": pres_rels,
        "ppt/presentation.xml": presentation,
        "ppt/slides/slide1.xml": slide1,
    })


def main() -> None:
    make_sample_docx(OUT_DIR / "sample_word.docx")
    make_sample_xlsx(OUT_DIR / "sample_excel.xlsx")
    make_sample_pptx(OUT_DIR / "sample_powerpoint.pptx")
    print(f"Generated OOXML test samples in {OUT_DIR}")


if __name__ == "__main__":
    main()
