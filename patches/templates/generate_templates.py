#!/usr/bin/env python3
"""Generate LibreFluent Modern Open-Source Office Templates (.docx, .xlsx, .pptx)
plus clean blank OOXML starter files for Linux File Manager right-click
("Create New Document -> Word / Excel / PowerPoint" in Nemo/Nautilus/Thunar).
Uses Python stdlib only.
"""

from __future__ import annotations

import argparse
import xml.sax.saxutils as sax
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_TEMPLATES_OUT = ROOT_DIR / "patches" / "templates" / "built"
DEFAULT_FM_OUT = ROOT_DIR / "patches" / "desktop" / "filemanager-templates"


def write_zip(dest: Path, files: dict[str, str]) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path, content in files.items():
            zf.writestr(rel_path, content.encode("utf-8"))


def build_docx(dest: Path, body_xml: str, default_font: str = "Calibri", default_sz: int = 22) -> None:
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
    styles = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault><w:rPr>
      <w:rFonts w:ascii="{default_font}" w:hAnsi="{default_font}" w:cs="{default_font}"/>
      <w:sz w:val="{default_sz}"/>
      <w:color w:val="201F1E"/>
    </w:rPr></w:rPrDefault>
    <w:pPrDefault><w:pPr>
      <w:spacing w:after="120" w:line="276" w:lineRule="auto"/>
    </w:pPr></w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
  <w:style w:type="paragraph" w:styleId="Title">
    <w:name w:val="Title"/>
    <w:pPr><w:spacing w:after="80"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Cambria" w:hAnsi="Cambria"/><w:b/><w:color w:val="185ABD"/><w:sz w:val="44"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:pPr>
      <w:spacing w:before="240" w:after="80"/>
      <w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="185ABD"/></w:pBdr>
    </w:pPr>
    <w:rPr><w:rFonts w:ascii="Cambria" w:hAnsi="Cambria"/><w:b/><w:color w:val="185ABD"/><w:sz w:val="28"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:pPr><w:spacing w:before="160" w:after="60"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:color w:val="2B579A"/><w:sz w:val="24"/></w:rPr>
  </w:style>
</w:styles>"""
    document = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {body_xml}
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


def p(text: str, style: str | None = None, bold: bool = False, color: str | None = None, sz: int | None = None) -> str:
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    rpr_parts = []
    if bold:
        rpr_parts.append("<w:b/>")
    if color:
        rpr_parts.append(f'<w:color w:val="{color}"/>')
    if sz:
        rpr_parts.append(f'<w:sz w:val="{sz}"/>')
    rpr = f"<w:rPr>{''.join(rpr_parts)}</w:rPr>" if rpr_parts else ""
    return f"<w:p>{ppr}<w:r>{rpr}<w:t xml:space=\"preserve\">{sax.escape(text)}</w:t></w:r></w:p>"


def table(rows: list[list[str]], header_fill: str = "185ABD") -> str:
    xml_rows = []
    for r_idx, row in enumerate(rows):
        cells = []
        for col in row:
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{header_fill}"/>' if r_idx == 0 else ""
            rpr = '<w:rPr><w:b/><w:color w:val="FFFFFF"/></w:rPr>' if r_idx == 0 else ""
            cells.append(f"""<w:tc><w:tcPr>{shd}</w:tcPr><w:p><w:r>{rpr}<w:t>{sax.escape(col)}</w:t></w:r></w:p></w:tc>""")
        xml_rows.append(f"<w:tr>{''.join(cells)}</w:tr>")
    return f"""<w:tbl>
      <w:tblPr><w:tblBorders>
        <w:top w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>
        <w:bottom w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>
        <w:left w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>
        <w:right w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>
        <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>
        <w:insideV w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>
      </w:tblBorders></w:tblPr>
      {''.join(xml_rows)}
    </w:tbl>"""


def build_xlsx(dest: Path, sheet_name: str, rows_xml: str) -> None:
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
    workbook = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets><sheet name="{sax.escape(sheet_name)}" sheetId="1" r:id="rId1"/></sheets>
</workbook>"""
    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="3">
    <font><sz val="11"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><color rgb="FF107C41"/><name val="Calibri"/></font>
  </fonts>
  <fills count="4">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF107C41"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFEBF7F0"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border/>
    <border><bottom style="thin"><color rgb="FFBFBFBF"/></bottom></border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="3">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="3" fontId="2" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyNumberFormat="1"/>
  </cellXfs>
</styleSheet>"""
    sheet1 = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <cols>
    <col min="1" max="1" width="28" customWidth="1"/>
    <col min="2" max="5" width="18" customWidth="1"/>
  </cols>
  <sheetData>{rows_xml}</sheetData>
</worksheet>"""
    write_zip(dest, {
        "[Content_Types].xml": content_types,
        "_rels/.rels": rels,
        "xl/_rels/workbook.xml.rels": wb_rels,
        "xl/workbook.xml": workbook,
        "xl/styles.xml": styles,
        "xl/worksheets/sheet1.xml": sheet1,
    })


def build_pptx(dest: Path, slides: list[tuple[str, list[str], str]]) -> None:
    """Build a widescreen 16:9 PPTX. Each slide is (title, bullets, accent_hex)."""
    overrides = [
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
    ]
    pres_rels = []
    sld_ids = []
    files: dict[str, str] = {}

    for idx, (title, bullets, accent) in enumerate(slides, start=1):
        overrides.append(
            f'<Override PartName="/ppt/slides/slide{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        )
        pres_rels.append(
            f'<Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{idx}.xml"/>'
        )
        sld_ids.append(f'<p:sldId id="{255 + idx}" r:id="rId{idx}"/>')

        bullet_ps = "".join(
            f"""<a:p><a:pPr marL="228600" indent="-228600"><a:buChar char="•"/></a:pPr>
            <a:r><a:rPr lang="id-ID" sz="2000"><a:solidFill><a:srgbClr val="323130"/></a:solidFill><a:latin typeface="Calibri"/></a:rPr>
            <a:t>{sax.escape(b)}</a:t></a:r></a:p>"""
            for b in bullets
        )
        files[f"ppt/slides/slide{idx}.xml"] = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr/>
      <!-- Top Fluent Accent Bar -->
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="AccentBar"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr>
          <a:xfrm><a:off x="0" y="0"/><a:ext cx="12192000" cy="228600"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
          <a:solidFill><a:srgbClr val="{accent}"/></a:solidFill>
        </p:spPr>
      </p:sp>
      <!-- Title Box -->
      <p:sp>
        <p:nvSpPr><p:cNvPr id="3" name="Title"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr>
          <a:xfrm><a:off x="762000" y="685800"/><a:ext cx="10668000" cy="1143000"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
        </p:spPr>
        <p:txBody>
          <a:bodyPr/><a:lstStyle/>
          <a:p><a:r><a:rPr lang="id-ID" sz="3600" b="1"><a:solidFill><a:srgbClr val="{accent}"/></a:solidFill><a:latin typeface="Calibri"/></a:rPr><a:t>{sax.escape(title)}</a:t></a:r></a:p>
        </p:txBody>
      </p:sp>
      <!-- Content Box -->
      <p:sp>
        <p:nvSpPr><p:cNvPr id="4" name="Body"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr>
          <a:xfrm><a:off x="762000" y="2057400"/><a:ext cx="10668000" cy="4114800"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
        </p:spPr>
        <p:txBody><a:bodyPr/><a:lstStyle/>{bullet_ps}</p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:sld>"""

    files["[Content_Types].xml"] = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  {''.join(overrides)}
</Types>"""
    files["_rels/.rels"] = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""
    files["ppt/_rels/presentation.xml.rels"] = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{''.join(pres_rels)}</Relationships>"""
    files["ppt/presentation.xml"] = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:sldIdLst>{''.join(sld_ids)}</p:sldIdLst>
  <p:sldSz cx="12192000" cy="6858000"/>
  <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>"""
    write_zip(dest, files)


def generate_all(templates_dir: Path, fm_dir: Path) -> None:
    # 1. CV Modern ATS (.docx)
    build_docx(
        templates_dir / "CV_Modern_ATS.docx",
        "".join([
            p("NAMA LENGKAP ANDA", style="Title"),
            p("Jakarta, Indonesia  •  email@contoh.com  •  +62 812-0000-0000  •  linkedin.com/in/nama", color="605E5C", sz=20),
            p("Ringkasan Profesional", style="Heading1"),
            p("Profesional berpengalaman dalam pengembangan perangkat lunak dan manajemen proyek dengan fokus efisiensi operasional dan solusi open-source modern."),
            p("Pengalaman Kerja", style="Heading1"),
            p("Software Engineer — PT Teknologi Nusantara (2023 – Sekarang)", style="Heading2"),
            p("• Mengoptimalkan sistem internal sehingga menurunkan biaya operasional hingga 35%."),
            p("• Memimpin migrasi alur kerja dokumen tim menuju ekosistem Linux open-source yang ringan."),
            p("Pendidikan", style="Heading1"),
            p("S1 Teknik Informatika — Universitas Contoh (2019 – 2023) | IPK 3.80 / 4.00"),
            p("Keahlian Utama", style="Heading1"),
            p("Linux Administration  •  Python  •  SQL  •  Analisis Data  •  Manajemen Proyek"),
        ]),
    )

    # 2. Makalah / Skripsi Akademik (.docx)
    build_docx(
        templates_dir / "Makalah_Skripsi_Akademik.docx",
        "".join([
            p("JUDUL MAKALAH ATAU SKRIPSI AKADEMIK", style="Title"),
            p("Disusun oleh: Nama Mahasiswa (NIM 00000000) — Program Studi / Fakultas — 2026", color="605E5C"),
            p("BAB I — PENDAHULUAN", style="Heading1"),
            p("1.1 Latar Belakang", style="Heading2"),
            p("Tuliskan latar belakang masalah penelitian secara ringkas, terstruktur, dan didukung data aktual."),
            p("1.2 Rumusan Masalah & Tujuan", style="Heading2"),
            p("1. Bagaimana merancang solusi yang efisien, ringan, dan kompatibel lintas platform?"),
            p("BAB II — METODOLOGI PENELITIAN", style="Heading1"),
            p("Jelaskan metode pengumpulan data, arsitektur sistem, serta metrik evaluasi yang digunakan."),
            p("BAB III — HASIL & PEMBAHASAN", style="Heading1"),
            table([
                ["Variabel Uji", "Kondisi Awal", "Setelah Perbaikan", "Selisih"],
                ["Waktu Muat (ms)", "1200", "980", "-18.3%"],
                ["Penggunaan RAM (MB)", "350", "220", "-37.1%"],
            ]),
            p("DAFTAR PUSTAKA", style="Heading1"),
            p("[1] Penulis, A. (2025). Judul Referensi Ilmiah. Nama Jurnal / Penerbit."),
        ]),
        default_font="Times New Roman",
        default_sz=24,
    )

    # 3. Laporan Bisnis Modern (.docx)
    build_docx(
        templates_dir / "Laporan_Bisnis_Modern.docx",
        "".join([
            p("LAPORAN KINERJA KUARTALAN", style="Title"),
            p("Periode: Q4 2026  |  Divisi Operasional & Teknologi", color="605E5C"),
            p("Ringkasan Eksekutif", style="Heading1"),
            p("Dokumen ini merangkum pencapaian target utama, efisiensi anggaran, serta rencana prioritas kuartal berikutnya."),
            p("Indikator Kinerja Utama (KPI)", style="Heading1"),
            table([
                ["Metrik", "Target", "Realisasi", "Status"],
                ["Adopsi Pengguna", "1.000", "1.240", "Tercapai (+24%)"],
                ["Efisiensi Biaya Lisensi", "Rp 50 Jt", "Rp 65 Jt", "Melebihi Target"],
                ["Kepuasan Pengguna", "85%", "91%", "Sangat Baik"],
            ]),
            p("Rencana Tindak Lanjut", style="Heading1"),
            p("1. Perluasan implementasi template standar lintas divisi."),
            p("2. Evaluasi bulanan berbasis metrik performa dan umpan balik pengguna."),
        ]),
    )

    # 4. Laporan Keuangan Otomatis (.xlsx)
    build_xlsx(
        templates_dir / "Laporan_Keuangan_Otomatis.xlsx",
        "Keuangan Bulanan",
        """
    <row r="1">
      <c r="A1" t="inlineStr" s="1"><is><t>Kategori Pengeluaran</t></is></c>
      <c r="B1" t="inlineStr" s="1"><is><t>Anggaran (Rp)</t></is></c>
      <c r="C1" t="inlineStr" s="1"><is><t>Realisasi (Rp)</t></is></c>
      <c r="D1" t="inlineStr" s="1"><is><t>Selisih (Rp)</t></is></c>
      <c r="E1" t="inlineStr" s="1"><is><t>Status</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>Operasional &amp; Internet</t></is></c>
      <c r="B2"><v>1500000</v></c><c r="C2"><v>1350000</v></c>
      <c r="D2"><f>B2-C2</f></c>
      <c r="E2"><f>IF(D2&gt;=0,"Aman","Over Budget")</f></c>
    </row>
    <row r="3">
      <c r="A3" t="inlineStr"><is><t>Konsumsi &amp; Transportasi</t></is></c>
      <c r="B3"><v>2500000</v></c><c r="C3"><v>2200000</v></c>
      <c r="D3"><f>B3-C3</f></c>
      <c r="E3"><f>IF(D3&gt;=0,"Aman","Over Budget")</f></c>
    </row>
    <row r="4">
      <c r="A4" t="inlineStr"><is><t>Perangkat &amp; Cloud</t></is></c>
      <c r="B4"><v>1000000</v></c><c r="C4"><v>800000</v></c>
      <c r="D4"><f>B4-C4</f></c>
      <c r="E4"><f>IF(D4&gt;=0,"Aman","Over Budget")</f></c>
    </row>
    <row r="5">
      <c r="A5" t="inlineStr" s="2"><is><t>TOTAL</t></is></c>
      <c r="B5" s="2"><f>SUM(B2:B4)</f></c>
      <c r="C5" s="2"><f>SUM(C2:C4)</f></c>
      <c r="D5" s="2"><f>SUM(D2:D4)</f></c>
      <c r="E5" s="2"><f>IF(D5&gt;=0,"SURPLUS","DEFISIT")</f></c>
    </row>""",
    )

    # 5. Tracker Proyek Tim (.xlsx)
    build_xlsx(
        templates_dir / "Tracker_Proyek_Tim.xlsx",
        "Tracker Proyek",
        """
    <row r="1">
      <c r="A1" t="inlineStr" s="1"><is><t>Tugas / Deliverable</t></is></c>
      <c r="B1" t="inlineStr" s="1"><is><t>PIC</t></is></c>
      <c r="C1" t="inlineStr" s="1"><is><t>Prioritas</t></is></c>
      <c r="D1" t="inlineStr" s="1"><is><t>Progress (%)</t></is></c>
      <c r="E1" t="inlineStr" s="1"><is><t>Status</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>Desain UI &amp; Template</t></is></c>
      <c r="B2" t="inlineStr"><is><t>Tim Desain</t></is></c>
      <c r="C2" t="inlineStr"><is><t>Tinggi</t></is></c>
      <c r="D2"><v>100</v></c>
      <c r="E2"><f>IF(D2=100,"Selesai","Berjalan")</f></c>
    </row>
    <row r="3">
      <c r="A3" t="inlineStr"><is><t>Pengujian Kompatibilitas</t></is></c>
      <c r="B3" t="inlineStr"><is><t>Tim QA</t></is></c>
      <c r="C3" t="inlineStr"><is><t>Tinggi</t></is></c>
      <c r="D3"><v>80</v></c>
      <c r="E3"><f>IF(D3=100,"Selesai","Berjalan")</f></c>
    </row>
    <row r="4">
      <c r="A4" t="inlineStr"><is><t>Dokumentasi &amp; Rilis</t></is></c>
      <c r="B4" t="inlineStr"><is><t>Tim Produk</t></is></c>
      <c r="C4" t="inlineStr"><is><t>Sedang</t></is></c>
      <c r="D4"><v>60</v></c>
      <c r="E4"><f>IF(D4=100,"Selesai","Berjalan")</f></c>
    </row>
    <row r="5">
      <c r="A5" t="inlineStr" s="2"><is><t>RATA-RATA PROGRESS</t></is></c>
      <c r="B5" s="2" t="inlineStr"><is><t>-</t></is></c>
      <c r="C5" s="2" t="inlineStr"><is><t>-</t></is></c>
      <c r="D5" s="2"><f>AVERAGE(D2:D4)</f></c>
      <c r="E5" s="2"><f>IF(D5&gt;=80,"On Track","Perlu Fokus")</f></c>
    </row>""",
    )

    # 6. Pitch Deck Modern 16:9 (.pptx)
    build_pptx(
        templates_dir / "Pitch_Deck_Modern_16x9.pptx",
        [
            ("JUDUL PRESENTASI MODERN", ["Subjudul atau deskripsi singkat proyek Anda", "Nama Pembicara  •  Organisasi  •  2026"], "185ABD"),
            ("Masalah & Peluang Utama", ["Hambatan utama pengguna saat ini yang ingin diselesaikan", "Mengapa solusi baru yang ringan dan terbuka dibutuhkan sekarang", "Dampak langsung terhadap produktivitas dan efisiensi biaya"], "C43E1C"),
            ("Solusi & Keunggulan Produk", ["Tampilan familier sehingga kurva belajar mendekati nol", "Kompatibilitas penuh dokumen lintas platform tanpa berantakan", "100% Open Source, ringan, dan bebas biaya lisensi berulang"], "107C41"),
            ("Roadmap Implementasi", ["Tahap 1: Fondasi, uji coba tim inti, dan benchmark performa", "Tahap 2: Template standar, integrasi desktop, dan pelatihan cepat", "Tahap 3: Distribusi luas dan pemeliharaan otomatis via CI"], "0078D4"),
            ("Terima Kasih & Diskusi", ["Hubungi kami: tim@contoh.org", "Demo langsung & sesi tanya jawab"], "185ABD"),
        ],
    )

    # 7. Clean blank File Manager Right-Click starter files (~/Templates/)
    build_docx(fm_dir / "Word Document.docx", "<w:p/>")
    build_xlsx(fm_dir / "Excel Spreadsheet.xlsx", "Sheet1", "")
    build_pptx(fm_dir / "PowerPoint Presentation.pptx", [("Klik untuk menambahkan judul", ["Tambahkan subjudul atau poin utama di sini"], "C43E1C")])

    print(f"[OK] Generated 6 modern templates in {templates_dir}")
    print(f"[OK] Generated 3 File Manager New-Document templates in {fm_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate LibreFluent templates and File Manager New-Document files")
    parser.add_argument("--templates-dir", type=Path, default=DEFAULT_TEMPLATES_OUT)
    parser.add_argument("--fm-dir", type=Path, default=DEFAULT_FM_OUT)
    args = parser.parse_args()
    generate_all(args.templates_dir, args.fm_dir)


if __name__ == "__main__":
    main()
