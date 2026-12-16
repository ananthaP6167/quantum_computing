// build_poc_doc.js — convert the PoC scoping markdown to a paginated docx
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  LevelFormat, BorderStyle, PageOrientation, ImageRun,
  Table, TableRow, TableCell, WidthType, ShadingType,
} = require("docx");

const SRC = process.argv[2];
const OUT = process.argv[3];

const md = fs.readFileSync(SRC, "utf-8");

// --- Inline parser: splits a string of markdown into TextRuns honoring **bold**, *italic*, `code`.
function inlineRuns(text, baseOpts = {}) {
  const runs = [];
  // Tokenize: match **...**, *...*, `...`, or any other text up to the next marker.
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|[^*`]+)/g;
  let m;
  while ((m = re.exec(text)) !== null) {
    const tok = m[1];
    if (tok.startsWith("**") && tok.endsWith("**") && tok.length > 4) {
      runs.push(new TextRun({ text: tok.slice(2, -2), bold: true, ...baseOpts }));
    } else if (tok.startsWith("*") && tok.endsWith("*") && tok.length > 2) {
      runs.push(new TextRun({ text: tok.slice(1, -1), italics: true, ...baseOpts }));
    } else if (tok.startsWith("`") && tok.endsWith("`") && tok.length > 2) {
      runs.push(new TextRun({ text: tok.slice(1, -1), font: "Consolas", ...baseOpts }));
    } else {
      runs.push(new TextRun({ text: tok, ...baseOpts }));
    }
  }
  return runs;
}

// --- Build children array from MD lines.
const lines = md.split("\n");
const children = [];

// Horizontal rule paragraph (used for ----- separators)
function hRule() {
  return new Paragraph({
    border: {
      bottom: { style: BorderStyle.SINGLE, size: 6, color: "999999", space: 6 },
    },
    spacing: { before: 120, after: 240 },
  });
}

let i = 0;
let h2Count = 0; // counter for H2 headings; first H2 gets no page break to avoid blank page after title
while (i < lines.length) {
  const raw = lines[i];
  const line = raw.trim();

  // Skip blank lines
  if (line === "") { i++; continue; }

  // Explicit page break marker: <!-- pagebreak --> or <!-- PAGEBREAK -->
  if (/^<!--\s*pagebreak\s*-->$/i.test(line)) {
    children.push(new Paragraph({
      pageBreakBefore: true,
      children: [new TextRun("")],
    }));
    i++; continue;
  }

  // Horizontal rule
  if (/^-{3,}$/.test(line)) { children.push(hRule()); i++; continue; }

  // Image: ![alt](path) — width auto-sized to ~6 inches, height proportional
  // Path is interpreted relative to the markdown file's directory.
  const imageMatch = line.match(/^!\[([^\]]*)\]\(([^)]+)\)$/);
  if (imageMatch) {
    const imagePath = imageMatch[2];
    const fullPath = imagePath.startsWith("/") ? imagePath : require("path").join(require("path").dirname(SRC), imagePath);
    if (fs.existsSync(fullPath)) {
      const imageBuffer = fs.readFileSync(fullPath);
      // Read PNG dimensions from header bytes (PNG IHDR chunk starts at byte 16, 8 bytes for width+height)
      let width = 600, height = 400; // sensible defaults
      try {
        if (imageBuffer.slice(1, 4).toString() === "PNG") {
          width = imageBuffer.readUInt32BE(16);
          height = imageBuffer.readUInt32BE(20);
        }
      } catch (e) { /* fall back to defaults */ }
      // Scale to fit ~6 inches (576 px at 96 DPI), preserve aspect ratio
      const targetWidth = 576;
      const scale = targetWidth / width;
      children.push(new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 240, after: 120 },
        children: [
          new ImageRun({
            data: imageBuffer,
            type: "png",
            transformation: { width: targetWidth, height: Math.round(height * scale) },
          }),
        ],
      }));
    }
    i++; continue;
  }

  // Markdown table: pipe-delimited rows; first row is header; second row is separator (|---|---|)
  // Consume contiguous block of pipe-leading lines.
  if (line.startsWith("|") && i + 1 < lines.length && /^\s*\|[\s:|-]+\|\s*$/.test(lines[i + 1])) {
    const tableLines = [];
    while (i < lines.length && lines[i].trim().startsWith("|")) {
      tableLines.push(lines[i].trim());
      i++;
    }
    // Parse: first line = header; second = separator (skip); remaining = body
    function splitCells(row) {
      // Strip leading/trailing |, then split on |
      const trimmed = row.replace(/^\|/, "").replace(/\|$/, "");
      return trimmed.split("|").map(c => c.trim());
    }
    const headerCells = splitCells(tableLines[0]);
    const bodyRows = tableLines.slice(2).map(splitCells);
    const nCols = headerCells.length;

    // Column widths: equal split across content width (9360 DXA = 6.5 inches for US Letter w/ 1" margins)
    const tableWidthDXA = 9360;
    const colWidth = Math.floor(tableWidthDXA / nCols);
    const colWidths = Array(nCols).fill(colWidth);
    // Adjust last column to make sum exact
    colWidths[nCols - 1] = tableWidthDXA - colWidth * (nCols - 1);

    const border = { style: BorderStyle.SINGLE, size: 4, color: "999999" };
    const cellBorders = { top: border, bottom: border, left: border, right: border };

    function makeCell(text, isHeader, colIdx) {
      return new TableCell({
        borders: cellBorders,
        width: { size: colWidths[colIdx], type: WidthType.DXA },
        shading: isHeader ? { fill: "E8E8E8", type: ShadingType.CLEAR } : undefined,
        margins: { top: 80, bottom: 80, left: 120, right: 120 },
        children: [new Paragraph({
          spacing: { before: 0, after: 0 },
          children: inlineRuns(text, isHeader ? { bold: true, size: 18 } : { size: 18 }),
        })],
      });
    }

    const tableRows = [];
    tableRows.push(new TableRow({
      tableHeader: true,
      cantSplit: true,
      children: headerCells.map((c, idx) => makeCell(c, true, idx)),
    }));
    for (const row of bodyRows) {
      tableRows.push(new TableRow({
        cantSplit: true,
        children: row.map((c, idx) => makeCell(c, false, idx)),
      }));
    }
    children.push(new Table({
      width: { size: tableWidthDXA, type: WidthType.DXA },
      columnWidths: colWidths,
      rows: tableRows,
    }));
    // Add a small spacer paragraph after the table
    children.push(new Paragraph({ spacing: { before: 80, after: 80 }, children: [new TextRun("")] }));
    continue;
  }

  // H1
  if (line.startsWith("# ") && !line.startsWith("## ")) {
    children.push(new Paragraph({
      heading: HeadingLevel.HEADING_1,
      children: inlineRuns(line.slice(2)),
    }));
    i++; continue;
  }
  // H2 — top-level section heading. Page breaks only on major sections (the natural reader pauses);
  // shorter sections flow as continuations to avoid wasted bottom whitespace.
  if (line.startsWith("## ") && !line.startsWith("### ")) {
    const headingText = line.slice(3).trim();
    const majorSectionMarkers = ["1. Introduction", "4. Results", "6. Discussion", "References"];
    const isMajorSection = majorSectionMarkers.some(m => headingText.startsWith(m));
    children.push(new Paragraph({
      heading: HeadingLevel.HEADING_2,
      pageBreakBefore: isMajorSection,
      children: inlineRuns(headingText),
    }));
    i++; continue;
  }
  // H3
  if (line.startsWith("### ") && !line.startsWith("#### ")) {
    children.push(new Paragraph({
      heading: HeadingLevel.HEADING_3,
      children: inlineRuns(line.slice(4)),
    }));
    i++; continue;
  }

  // Blockquote: collect consecutive "> " lines, render as italic indented
  if (line.startsWith(">")) {
    const blockLines = [];
    while (i < lines.length && lines[i].trim().startsWith(">")) {
      let t = lines[i].trim().slice(1).trim();
      blockLines.push(t);
      i++;
    }
    // Group blockquote into paragraphs split on internal blank lines
    let buf = [];
    const flush = () => {
      if (buf.length === 0) return;
      const text = buf.join(" ").trim();
      if (text) {
        children.push(new Paragraph({
          children: inlineRuns(text, { italics: true }),
          indent: { left: 720 },
          spacing: { before: 80, after: 80 },
        }));
      }
      buf = [];
    };
    for (const bl of blockLines) {
      if (bl === "") flush(); else buf.push(bl);
    }
    flush();
    continue;
  }

  // Unordered list item
  if (/^[-*] /.test(line)) {
    children.push(new Paragraph({
      numbering: { reference: "bullets", level: 0 },
      children: inlineRuns(line.slice(2)),
      spacing: { before: 60, after: 60 },
    }));
    i++; continue;
  }

  // Numbered list item
  if (/^\d+\.\s/.test(line)) {
    children.push(new Paragraph({
      numbering: { reference: "numbers", level: 0 },
      children: inlineRuns(line.replace(/^\d+\.\s/, "")),
      spacing: { before: 60, after: 60 },
    }));
    i++; continue;
  }

  // Plain paragraph (collect continuation lines until blank line or special marker)
  const buf = [line];
  let j = i + 1;
  while (j < lines.length) {
    const next = lines[j].trim();
    if (next === "") break;
    if (/^#{1,6} /.test(next)) break;
    if (/^-{3,}$/.test(next)) break;
    if (next.startsWith(">")) break;
    if (/^[-*] /.test(next)) break;
    if (/^\d+\.\s/.test(next)) break;
    if (/^<!--\s*pagebreak\s*-->$/i.test(next)) break;
    if (/^!\[/.test(next)) break;
    if (next.startsWith("|")) break;
    buf.push(next);
    j++;
  }
  // Detect inline-heading lead-in: paragraph starts with **...** followed by content.
  // These should stay with the next paragraph (keepNext) so they never orphan at page bottom.
  const paragraphText = buf.join(" ");
  const hasInlineHeading = /^\*\*[^*]+\*\*/.test(paragraphText);
  children.push(new Paragraph({
    children: inlineRuns(paragraphText),
    spacing: { before: 80, after: 80, line: 300 },
    alignment: AlignmentType.LEFT,
    keepNext: hasInlineHeading,
    keepLines: hasInlineHeading,
  }));
  i = j;
}

// --- Build the document
const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } }, // 11pt
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: "Arial", color: "1F3A5F" },
        paragraph: { spacing: { before: 360, after: 200 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Arial", color: "1F3A5F" },
        paragraph: { spacing: { before: 280, after: 140 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 22, bold: true, font: "Arial", color: "333333" },
        paragraph: { spacing: { before: 200, after: 100 }, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bullets",
        levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "numbers",
        levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 }, // US Letter
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
      },
    },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(OUT, buf);
  console.log("WROTE " + OUT + " (" + buf.length + " bytes, " + children.length + " paragraphs)");
});
