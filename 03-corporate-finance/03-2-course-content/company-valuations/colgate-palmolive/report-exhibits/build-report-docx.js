// Build the Word version of final-report.md in the layout of the SolarWinds report: title page, contents,
// Roboto body text, navy headings, exhibits with captions.
// Run from the company folder:  NODE_PATH=<dir with the docx package>/node_modules node report-exhibits/build-report-docx.js [output.docx]
// Markdown conventions read here: "% " title lines, [[TOC]], "## " and "### " headings, tables, "- " bullets,
// "[Exhibit N: caption | file.png]". A logo at report-exhibits/colgate-logo.png, if present, goes on the title page.
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, ImageRun,
        HeadingLevel, AlignmentType, LevelFormat, Footer, PageNumber, PageBreak, TableOfContents } = require("docx");

const out = process.argv[2] || "final-report.docx";
const FONT = "Roboto", INK = "1F2933", NAVY = "1F3A5F", GREY = "5B6770";
const MARGIN = 1296, W = 12240 - 2 * MARGIN;
const LOGO = "report-exhibits/colgate-logo.png";

const md = fs.readFileSync("final-report.md", "utf8").replace(/^---[\s\S]*?---\s*/, "");
const lines = md.split("\n");

function runs(text, base = {}) {
  const parts = []; const re = /(\*\*[^*]+\*\*|\*[^*]+\*)/g; let last = 0, m;
  const run = (t, extra = {}) => new TextRun({ text: t, font: FONT, color: INK, ...base, ...extra });
  while ((m = re.exec(text))) {
    if (m.index > last) parts.push(run(text.slice(last, m.index)));
    const s = m[0];
    parts.push(s.startsWith("**") ? run(s.slice(2, -2), { bold: true }) : run(s.slice(1, -1), { italics: true }));
    last = m.index + s.length;
  }
  if (last < text.length) parts.push(run(text.slice(last)));
  return parts;
}
const plain = s => s.replace(/\*\*/g, "").replace(/\*/g, "");
const border = { style: BorderStyle.SINGLE, size: 4, color: "C9CED6" };
const borders = { top: border, bottom: border, left: border, right: border };

function table(rows) {
  const n = rows[0].length;
  const headed = rows[0].some(c => c.trim() !== "");
  const weight = Array.from({ length: n }, (_, c) => Math.min(60, Math.max(8, ...rows.map(r => plain(r[c] || "").length))));
  const tot = weight.reduce((a, b) => a + b, 0);
  const widths = weight.map(w => Math.round(W * w / tot)); widths[n - 1] += W - widths.reduce((a, b) => a + b, 0);
  const body = headed ? rows : rows.slice(1);
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: widths,
    rows: body.map((r, i) => new TableRow({ tableHeader: headed && i === 0, cantSplit: true, children: r.map((cell, c) => new TableCell({
      width: { size: widths[c], type: WidthType.DXA }, borders, margins: { top: 60, bottom: 60, left: 100, right: 100 },
      shading: headed && i === 0 ? { type: ShadingType.CLEAR, fill: "E8EDF4", color: "auto" } : undefined,
      children: [new Paragraph({ spacing: { before: 0, after: 0 }, children: runs(cell, { size: 19, bold: headed && i === 0 ? true : undefined }) })] })) })) });
}

const body = []; let i = 0;
const titles = [];
while (i < lines.length && (lines[i].startsWith("% ") || !lines[i].trim())) { if (lines[i].startsWith("% ")) titles.push(lines[i].slice(2)); i++; }
body.push(new Paragraph({ spacing: { before: 2400, after: 0 }, children: [] }));
titles.forEach((t, k) => body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 120, line: 276 },
  children: [new TextRun({ text: t, font: k === 0 ? "Roboto SemiBold" : FONT, size: 36, color: "000000" })] })));
if (fs.existsSync(LOGO)) {
  body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600, after: 0 },
    children: [new ImageRun({ type: "png", data: fs.readFileSync(LOGO), transformation: { width: 320, height: 60 },
      altText: { title: "Colgate-Palmolive logo", description: "Colgate-Palmolive logo", name: "logo" } })] }));
}
body.push(new Paragraph({ children: [new PageBreak()] }));

while (i < lines.length) {
  const l = lines[i];
  if (!l.trim()) { i++; continue; }
  if (l.trim() === "[[TOC]]") {
    body.push(new TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-2" }));
    body.push(new Paragraph({ children: [new PageBreak()] })); i++; continue;
  }
  if (l.startsWith("### ")) { body.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: l.slice(4), font: FONT, color: NAVY, size: 26 })] })); i++; continue; }
  if (l.startsWith("## ")) { body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: l.slice(3), font: FONT, color: NAVY, size: 32 })] })); i++; continue; }
  if (l.startsWith("|")) {
    const rows = [];
    while (i < lines.length && lines[i].startsWith("|")) {
      const cells = lines[i].split("|").slice(1, -1).map(s => s.trim());
      if (!/^[-: ]+$/.test(cells.join(""))) rows.push(cells);
      i++;
    }
    body.push(table(rows)); body.push(new Paragraph({ spacing: { before: 0, after: 120 }, children: [] })); continue;
  }
  if (l.startsWith("- ")) { body.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { before: 0, after: 80, line: 276 }, children: runs(l.slice(2), { size: 21 }) })); i++; continue; }
  const ex = /^\[(Exhibit \d+: [^|]+)\|\s*([^\]]+)\]$/.exec(l.trim());
  if (ex) {
    body.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 60 }, children: [new TextRun({ text: ex[1].trim(), font: FONT, color: GREY, size: 21 })] }));
    body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200 },
      children: [new ImageRun({ type: "png", data: fs.readFileSync("report-exhibits/" + ex[2].trim()), transformation: { width: 624, height: 321 },
        altText: { title: ex[1].trim(), description: ex[1].trim(), name: ex[2].trim() } })] }));
    i++; continue;
  }
  body.push(new Paragraph({ spacing: { before: 0, after: 120, line: 276 }, children: runs(l, { size: 21 }) })); i++;
}

const doc = new Document({
  creator: "Charlcye Mitchell", title: titles.join(" — "), features: { updateFields: true },
  styles: { default: { document: { run: { font: FONT, size: 21, color: INK } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 32, color: NAVY }, paragraph: { spacing: { before: 280, after: 100 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, color: NAVY }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } }] },
  numbering: { config: [{ reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18, color: GREY })] })] }) },
    children: body }] });
Packer.toBuffer(doc).then(b => { fs.writeFileSync(out, b); console.log("wrote", out, b.length, "bytes;", body.length, "blocks"); });
