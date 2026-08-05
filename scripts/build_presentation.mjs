import fs from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

process.on("uncaughtException", (error) => {
  console.error("PRESENTATION_BUILD_ERROR", error?.message ?? error);
  if (error?.stack) console.error(error.stack.split("\n").slice(0, 12).join("\n"));
  process.exitCode = 1;
});
process.on("unhandledRejection", (error) => {
  console.error("PRESENTATION_BUILD_REJECTION", error?.message ?? error);
  if (error?.stack) console.error(error.stack.split("\n").slice(0, 12).join("\n"));
  process.exitCode = 1;
});

const require = createRequire(import.meta.url);
const { Presentation, PresentationFile } = require("@oai/artifact-tool");
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(SCRIPT_DIR, "..");
const OUTPUT_DIR = path.join(ROOT, "outputs");
const QA_DIR = path.join(ROOT, "assets", "qa", "presentation");
const data = JSON.parse(await fs.readFile(path.join(ROOT, "reports", "artifact_payload.json"), "utf8"));

const W = 1280;
const H = 720;
const C = {
  bg: "#F5F3EE",
  ink: "#242424",
  muted: "#70757D",
  teal: "#218A82",
  tealLight: "#DCEDEA",
  coral: "#C45B4B",
  coralLight: "#F3DFDA",
  blue: "#4D67E8",
  blueLight: "#E5E9FB",
  white: "#FFFFFF",
  line: "#D9D7D0",
};
const m = data.metrics;
const atRisk = data.segments.find((row) => row.segment === "At risk");

const deck = Presentation.create({ slideSize: { width: W, height: H } });

function rect(slide, x, y, width, height, fill, options = {}) {
  return slide.shapes.add({
    geometry: options.geometry ?? "rect",
    position: { left: x, top: y, width, height },
    fill,
    line: { style: "solid", fill: options.line ?? fill, width: options.lineWidth ?? 0 },
    ...(options.shadow ? { shadow: options.shadow } : {}),
    ...(options.geometry === "roundRect" ? { borderRadius: options.borderRadius ?? "rounded-xl" } : {}),
  });
}

function text(slide, content, x, y, width, height, options = {}) {
  const box = slide.shapes.add({
    geometry: "textbox",
    position: { left: x, top: y, width, height },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  box.text = content;
  box.text.style = {
    fontFamily: options.fontFamily ?? "Aptos",
    fontSize: options.fontSize ?? 18,
    color: options.color ?? C.ink,
    bold: options.bold ?? false,
    italic: options.italic ?? false,
    alignment: options.align ?? "left",
    verticalAlignment: options.valign ?? "top",
  };
  return box;
}

function addHeader(slide, eyebrow, title, page) {
  slide.background.fill = C.bg;
  rect(slide, 56, 42, 1168, 3, C.teal);
  text(slide, eyebrow.toUpperCase(), 56, 58, 600, 24, { fontSize: 12, bold: true, color: C.teal });
  text(slide, title, 56, 88, 1070, 66, { fontSize: 34, bold: true, color: C.ink });
  text(slide, String(page).padStart(2, "0"), 1164, 58, 60, 24, { fontSize: 12, bold: true, color: C.muted, align: "right" });
}

function addFooter(slide, dark = false) {
  const colour = dark ? "#BFC3C9" : C.muted;
  text(slide, "ONUR USALAN · BUSINESS ANALYST PORTFOLIO", 56, 678, 480, 18, { fontSize: 9, bold: true, color: colour });
  text(slide, "linkedin.com/in/onurusalan", 860, 678, 364, 18, { fontSize: 9, color: colour, align: "right" });
}

function addNotes(slide, lines) {
  slide.speakerNotes.textFrame.setText([
    ...lines,
    "",
    "[Sources]",
    ...lines.sources.map((source) => `- ${source}`),
    "[/Sources]",
  ]);
  slide.speakerNotes.setVisible(true);
}

function metricCard(slide, x, y, width, label, value, accent, note = "") {
  rect(slide, x, y, width, 126, C.white, { geometry: "roundRect", line: C.line, lineWidth: 1, shadow: "shadow-sm" });
  rect(slide, x, y, 8, 126, accent, { geometry: "roundRect" });
  text(slide, label.toUpperCase(), x + 22, y + 18, width - 38, 20, { fontSize: 11, bold: true, color: C.muted });
  text(slide, value, x + 22, y + 45, width - 38, 42, { fontSize: 29, bold: true, color: C.ink });
  if (note) text(slide, note, x + 22, y + 91, width - 38, 24, { fontSize: 10, color: C.muted });
}

function sourceLines(...urls) {
  return urls;
}

async function imageBytes(imagePath) {
  const bytes = await fs.readFile(imagePath);
  return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
}

// Slide 1 — Cover
{
  const slide = deck.slides.add();
  slide.background.fill = C.ink;
  rect(slide, 56, 56, 118, 4, C.teal);
  text(slide, "PROJECT 01 / DECISION SYSTEM", 56, 78, 420, 22, { fontSize: 12, bold: true, color: C.teal });
  text(slide, "E-Commerce Sales,\nCancellations &\nCustomer Value", 56, 124, 590, 232, { fontSize: 46, bold: true, color: C.white });
  text(slide, "A traceable Business Analyst portfolio case built on 1.07 million real transaction lines.", 58, 382, 520, 82, { fontSize: 20, color: "#D6D8DC" });
  rect(slide, 58, 500, 520, 1, "#5A5E63");
  text(slide, "Python · SQL · SQLite · Excel · Requirements · UAT", 58, 520, 520, 26, { fontSize: 13, bold: true, color: C.white });
  text(slide, "Onur Usalan", 58, 568, 220, 28, { fontSize: 17, bold: true, color: C.white });
  text(slide, "2009-12-01 → 2011-12-09", 58, 601, 330, 22, { fontSize: 12, color: "#BFC3C9" });

  const dashboard = await imageBytes(path.join(ROOT, "reports", "executive_dashboard.png"));
  slide.images.add({
    blob: dashboard,
    contentType: "image/png",
    alt: "Executive dashboard showing sales trend, market concentration and cancellation rate",
    fit: "cover",
    position: { left: 676, top: 78, width: 548, height: 308 },
    geometry: "roundRect",
    borderRadius: "rounded-xl",
  });
  metricCard(slide, 676, 420, 168, "Net sales", "£19.5m", C.teal, "not profit");
  metricCard(slide, 860, 420, 168, "Orders", "41,938", C.blue, "completed invoices");
  metricCard(slide, 1044, 420, 180, "Cancel / gross", "7.3%", C.coral, "value exposure");
  addFooter(slide, true);
  const notes = ["Open with the decision question, not the software stack.", "State that the project is an educational portfolio case."];
  notes.sources = sourceLines("https://archive.ics.uci.edu/dataset/502/online+retail+ii", "https://doi.org/10.24432/C5CG6D");
  addNotes(slide, notes);
}

// Slide 2 — Scope correction
{
  const slide = deck.slides.add();
  addHeader(slide, "01 / Judgment before analysis", "The strongest choice was the metric I refused to invent.", 2);
  rect(slide, 56, 190, 342, 126, C.coralLight, { geometry: "roundRect", line: C.coral, lineWidth: 1 });
  text(slide, "ORIGINAL BRIEF", 78, 211, 250, 18, { fontSize: 11, bold: true, color: C.coral });
  text(slide, "Profitability", 78, 243, 280, 38, { fontSize: 28, bold: true });
  text(slide, "Requested outcome", 78, 286, 250, 18, { fontSize: 10, color: C.muted });
  rect(slide, 56, 338, 342, 126, C.white, { geometry: "roundRect", line: C.line, lineWidth: 1 });
  text(slide, "SOURCE EVIDENCE", 78, 359, 250, 18, { fontSize: 11, bold: true, color: C.muted });
  text(slide, "No cost / COGS", 78, 391, 280, 38, { fontSize: 28, bold: true });
  text(slide, "Only quantity and unit price", 78, 434, 250, 18, { fontSize: 10, color: C.muted });
  rect(slide, 56, 486, 342, 126, C.tealLight, { geometry: "roundRect", line: C.teal, lineWidth: 1 });
  text(slide, "IMPLEMENTED SCOPE", 78, 507, 250, 18, { fontSize: 11, bold: true, color: C.teal });
  text(slide, "Sales + cancellations", 78, 539, 290, 34, { fontSize: 25, bold: true });
  text(slide, "+ customer value", 78, 575, 250, 22, { fontSize: 15, bold: true, color: C.teal });

  text(slide, "Why this matters", 478, 194, 420, 34, { fontSize: 23, bold: true });
  const bullets = [
    "A synthetic margin would create false precision.",
    "Net sales is not profit, recognised revenue or cash.",
    "The corrected scope still supports commercial and operational decisions.",
    "The limitation is repeated in the KPI dictionary, workbook and deck.",
  ];
  bullets.forEach((bullet, index) => {
    rect(slide, 480, 258 + index * 76, 22, 22, index === 2 ? C.teal : C.ink, { geometry: "roundRect" });
    text(slide, String(index + 1), 480, 260 + index * 76, 22, 18, { fontSize: 10, bold: true, color: C.white, align: "center" });
    text(slide, bullet, 520, 251 + index * 76, 640, 48, { fontSize: 18, color: C.ink });
  });
  addFooter(slide);
  const notes = ["Explain that changing scope is a BA decision, not a missing deliverable.", "Do not call any value in this deck profit."];
  notes.sources = sourceLines("https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

// Slide 3 — Data trust
{
  const slide = deck.slides.add();
  addHeader(slide, "02 / Data trust", "A million rows are useful only when the exceptions remain visible.", 3);
  const stages = [
    { x: 70, value: "1,067,371", label: "source rows", fill: C.blueLight, accent: C.blue },
    { x: 380, value: "1,067,366", label: "valid fact lines", fill: C.tealLight, accent: C.teal },
    { x: 690, value: "5", label: "negative-price lines excluded", fill: C.coralLight, accent: C.coral },
    { x: 1000, value: "0", label: "orphan dimension keys", fill: C.white, accent: C.ink },
  ];
  stages.forEach((stage, index) => {
    rect(slide, stage.x, 204, 220, 136, stage.fill, { geometry: "roundRect", line: stage.accent, lineWidth: 1 });
    text(slide, stage.value, stage.x + 18, 231, 184, 44, { fontSize: 30, bold: true, color: C.ink, align: "center" });
    text(slide, stage.label.toUpperCase(), stage.x + 18, 290, 184, 34, { fontSize: 10, bold: true, color: C.muted, align: "center" });
    if (index < stages.length - 1) {
      rect(slide, stage.x + 229, 270, 62, 3, C.line);
    }
  });
  text(slide, "Exceptions retained as evidence", 70, 392, 430, 30, { fontSize: 22, bold: true });
  const quality = [
    ["22.77%", "lines missing customer ID", "kept in sales; excluded from customer KPIs"],
    ["6.30%", "duplicate-candidate lines", "flagged; not deleted without a line key"],
    ["0.41%", "lines missing description", "stock code retained; description labelled unavailable"],
  ];
  quality.forEach((row, i) => {
    const y = 446 + i * 62;
    text(slide, row[0], 70, y, 120, 30, { fontSize: 21, bold: true, color: i === 0 ? C.coral : C.teal });
    text(slide, row[1], 205, y + 2, 270, 24, { fontSize: 15, bold: true });
    text(slide, row[2], 505, y + 2, 640, 28, { fontSize: 14, color: C.muted });
  });
  addFooter(slide);
  const notes = ["Describe why duplicate candidates are flagged rather than removed.", "The five excluded lines have negative unit prices."];
  notes.sources = sourceLines("https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

// Slide 4 — KPI contract
{
  const slide = deck.slides.add();
  addHeader(slide, "03 / Metric contract", "One equation keeps every artifact honest.", 4);
  metricCard(slide, 56, 194, 304, "Gross sales", "£20.97m", C.teal, "positive valid sale lines");
  text(slide, "−", 374, 231, 48, 60, { fontSize: 42, bold: true, color: C.muted, align: "center" });
  metricCard(slide, 430, 194, 304, "Cancellation amount", "£1.53m", C.coral, "absolute cancellation value");
  text(slide, "=", 748, 231, 48, 60, { fontSize: 42, bold: true, color: C.muted, align: "center" });
  metricCard(slide, 804, 194, 304, "Net sales", "£19.45m", C.blue, "explicitly not profit");
  rect(slide, 1128, 194, 96, 126, C.ink, { geometry: "roundRect" });
  text(slide, "NOT\nPROFIT", 1132, 228, 88, 56, { fontSize: 14, bold: true, color: C.white, align: "center" });

  const definitions = [
    ["41,938", "Completed orders", "Distinct valid sale invoices"],
    ["£500", "Average order value", "Gross sales / completed orders"],
    ["7.3%", "Cancellation value rate", "Cancellation amount / gross sales"],
    ["72.4%", "Repeat customer rate", "Known active customers with 2+ orders"],
  ];
  definitions.forEach((row, i) => {
    const x = 56 + i * 292;
    rect(slide, x, 386, 268, 166, C.white, { geometry: "roundRect", line: C.line, lineWidth: 1 });
    text(slide, row[0], x + 18, 409, 232, 40, { fontSize: 27, bold: true, color: i === 2 ? C.coral : C.ink });
    text(slide, row[1], x + 18, 459, 232, 24, { fontSize: 14, bold: true });
    text(slide, row[2], x + 18, 497, 232, 40, { fontSize: 12, color: C.muted });
  });
  text(slide, "Each KPI has a numerator, denominator, grain, inclusion rule and caveat in the workbook dictionary.", 56, 602, 1000, 28, { fontSize: 15, bold: true, color: C.teal });
  addFooter(slide);
  const notes = ["Pause on the difference between cancellation value rate and a product return rate.", "AOV uses gross sales by design; this is documented in the KPI dictionary."];
  notes.sources = sourceLines("https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

// Slide 5 — Star schema
{
  const slide = deck.slides.add();
  addHeader(slide, "04 / Analytical model", "Line-grain facts; reusable dimensions; traceable decisions.", 5);
  // Connectors first.
  rect(slide, 328, 276, 560, 3, C.line);
  rect(slide, 605, 206, 3, 306, C.line);
  rect(slide, 326, 438, 564, 3, C.line);
  // Central fact and four dimensions.
  rect(slide, 450, 260, 320, 198, C.ink, { geometry: "roundRect" });
  text(slide, "FACT_TRANSACTIONS", 478, 286, 264, 24, { fontSize: 14, bold: true, color: C.teal });
  text(slide, "One valid source line", 478, 322, 264, 34, { fontSize: 24, bold: true, color: C.white });
  text(slide, "invoice · timestamp · keys\nquantity · price · commercial units\ngross · cancel · adjustment · net\nstatus · sheet · source row", 478, 361, 264, 94, { fontSize: 16, color: "#D6D8DC" });
  const dims = [
    [90, 218, "DIM_DATE", "calendar and reporting periods", C.blueLight, C.blue],
    [890, 218, "DIM_PRODUCT", "stock code and description", C.tealLight, C.teal],
    [90, 410, "DIM_CUSTOMER", "known ID; key 0 = unknown", C.coralLight, C.coral],
    [890, 410, "DIM_COUNTRY", "market label", C.white, C.ink],
  ];
  dims.forEach(([x, y, label, note, fill, accent]) => {
    rect(slide, x, y, 240, 116, fill, { geometry: "roundRect", line: accent, lineWidth: 1 });
    text(slide, label, x + 20, y + 22, 200, 24, { fontSize: 14, bold: true, color: accent });
    text(slide, note, x + 20, y + 58, 200, 38, { fontSize: 13, color: C.ink });
  });
  text(slide, "Controls", 90, 576, 110, 24, { fontSize: 14, bold: true, color: C.teal });
  text(slide, "0 orphan keys  ·  £0 net-sales identity delta  ·  indexed SQLite views  ·  source-row lineage", 200, 575, 930, 28, { fontSize: 14, color: C.ink });
  addFooter(slide);
  const notes = ["Explain the transaction-line grain before naming the dimensions.", "The model follows a standard fact/dimension pattern and retains source lineage."];
  notes.sources = sourceLines("https://learn.microsoft.com/en-us/power-bi/guidance/star-schema", "https://www.sqlite.org/docs.html", "https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

// Slide 6 — Monthly trend
{
  const slide = deck.slides.add();
  addHeader(slide, "05 / Performance pattern", "Demand builds into November; the final month is partial.", 6);
  const categories = data.monthly.map((row) => row.month);
  const values = data.monthly.map((row) => row.net_sales);
  slide.charts.add("line", {
    position: { left: 56, top: 188, width: 830, height: 400 },
    categories,
    series: [{ name: "Net sales", values, fill: C.teal }],
    hasLegend: false,
    dataLabels: { showValue: false },
    xAxis: { textStyle: { fontSize: 9 }, axisType: "textAxis" },
    yAxis: { numberFormatCode: "£0.0,,\"m\"", majorGridlines: { style: "solid", fill: C.line, width: 1 }, min: 0 },
  });
  metricCard(slide, 930, 204, 294, "Peak net-sales month", "2011-11", C.teal, "£1.46m observed net sales");
  metricCard(slide, 930, 354, 294, "Partial-period warning", "9 days", C.coral, "2011-12 is not a full month");
  rect(slide, 930, 504, 294, 92, C.white, { geometry: "roundRect", line: C.line, lineWidth: 1 });
  text(slide, "Decision", 950, 523, 100, 18, { fontSize: 11, bold: true, color: C.teal });
  text(slide, "Use peak periods for capacity and stock scenarios—not causal campaign claims.", 950, 548, 250, 38, { fontSize: 13, bold: true });
  addFooter(slide);
  const notes = ["Call out November 2010 and November 2011 as observed peaks.", "Explicitly exclude December 2011 from like-for-like full-month comparison."];
  notes.sources = sourceLines("https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

// Slide 7 — Market concentration
{
  const slide = deck.slides.add();
  addHeader(slide, "06 / Market concentration", "Scale and dependency point to the same market.", 7);
  const topCountries = data.countries.slice(0, 8);
  slide.charts.add("bar", {
    position: { left: 56, top: 188, width: 760, height: 420 },
    categories: topCountries.map((row) => row.country),
    series: [{ name: "Net sales", values: topCountries.map((row) => row.net_sales), fill: C.blue }],
    hasLegend: false,
    dataLabels: { showValue: false },
    xAxis: { textStyle: { fontSize: 10 } },
    yAxis: { numberFormatCode: "£0.0,,\"m\"", majorGridlines: { style: "solid", fill: C.line, width: 1 }, min: 0 },
  });
  rect(slide, 862, 188, 362, 192, C.ink, { geometry: "roundRect" });
  text(slide, "85.2%", 892, 220, 302, 64, { fontSize: 46, bold: true, color: C.white });
  text(slide, "of gross sales comes from\nthe United Kingdom", 892, 296, 302, 54, { fontSize: 18, color: "#D6D8DC" });
  rect(slide, 862, 406, 362, 168, C.tealLight, { geometry: "roundRect", line: C.teal, lineWidth: 1 });
  text(slide, "Decision implication", 890, 430, 290, 22, { fontSize: 13, bold: true, color: C.teal });
  text(slide, "Protect the core market while testing expansion with AOV, repeat behaviour and cancellation guardrails—not sales share alone.", 890, 470, 290, 78, { fontSize: 16, bold: true });
  addFooter(slide);
  const notes = ["Frame UK dominance as both scale and concentration risk.", "Country comparisons are not adjusted for currency, tax or market size."];
  notes.sources = sourceLines("https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

// Slide 8 — Cancellation and customer value
{
  const slide = deck.slides.add();
  addHeader(slide, "07 / Two management lenses", "Cancellation exposure and customer value need different actions.", 8);
  slide.charts.add("bar", {
    position: { left: 56, top: 194, width: 650, height: 370 },
    categories: data.monthly.map((row) => row.month),
    series: [{ name: "Cancellation value rate", values: data.monthly.map((row) => row.cancellation_value_rate), fill: C.coral }],
    hasLegend: false,
    dataLabels: { showValue: false },
    xAxis: { textStyle: { fontSize: 8 } },
    yAxis: { numberFormatCode: "0%", majorGridlines: { style: "solid", fill: C.line, width: 1 }, min: 0 },
  });
  text(slide, "Monthly cancellation value rate (%)", 76, 574, 420, 22, { fontSize: 12, bold: true, color: C.muted });
  metricCard(slide, 748, 194, 220, "Repeat customers", "72.4%", C.teal, "known active IDs");
  metricCard(slide, 992, 194, 232, "ID value coverage", "84.6%", C.blue, "gross sales linked to ID");
  metricCard(slide, 748, 350, 220, "At-risk segment", `${atRisk.customers}`, C.coral, "rule-based RFM customers");
  metricCard(slide, 992, 350, 232, "At-risk net sales", `£${(atRisk.net_sales / 1_000_000).toFixed(2)}m`, C.coral, "observed; not predicted loss");
  rect(slide, 748, 514, 476, 86, C.white, { geometry: "roundRect", line: C.line, lineWidth: 1 });
  text(slide, "Action boundary", 770, 530, 130, 18, { fontSize: 11, bold: true, color: C.coral });
  text(slide, "Investigate causes; use control groups and consent checks before customer outreach.", 770, 554, 422, 34, { fontSize: 14, bold: true });
  addFooter(slide);
  const notes = ["The final month's high cancellation rate uses a nine-day partial denominator and must be interpreted cautiously.", "RFM is a transparent prioritisation rule, not a churn prediction."];
  notes.sources = sourceLines("https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

// Slide 9 — Recommendations
{
  const slide = deck.slides.add();
  addHeader(slide, "08 / From finding to controlled action", "Every recommendation has evidence, a measure and a guardrail.", 9);
  const columns = [56, 136, 430, 760, 1016];
  const widths = [76, 278, 314, 240, 208];
  ["PRIORITY", "ACTION", "EVIDENCE", "MEASURE", "GUARDRAIL"].forEach((label, i) => {
    text(slide, label, columns[i], 180, widths[i], 20, { fontSize: 10, bold: true, color: C.muted });
  });
  const rows = [
    ["P1", "Cancellation root-cause sample", "£1.53m recorded cancellation; reason code absent", "Cancellation value + reason coverage", "No causal label before validation", C.coral],
    ["P1", "Peak-period capacity scenario", "November is the observed sales peak in both cycles", "Net sales, orders, service time", "Exclude partial months from baseline", C.teal],
    ["P2", "Controlled at-risk retention test", `${atRisk.customers} known customers in rule-based at-risk group`, "Incremental repeat purchase", "Consent + control group + stop rule", C.blue],
    ["P3", "Extend the data contract", "No COGS, fulfilment status or reason code", "Coverage of new governed fields", "Do not backfill synthetic profit", C.ink],
  ];
  rows.forEach((row, index) => {
    const y = 216 + index * 100;
    rect(slide, 48, y - 10, 1176, 86, C.white, { geometry: "roundRect", line: C.line, lineWidth: 1 });
    rect(slide, 56, y + 8, 56, 46, row[5], { geometry: "roundRect" });
    text(slide, row[0], 56, y + 20, 56, 20, { fontSize: 13, bold: true, color: C.white, align: "center" });
    text(slide, row[1], 136, y + 3, 278, 54, { fontSize: 15, bold: true });
    text(slide, row[2], 430, y + 3, 300, 58, { fontSize: 13, color: C.muted });
    text(slide, row[3], 760, y + 3, 224, 58, { fontSize: 13, bold: true });
    text(slide, row[4], 1016, y + 3, 190, 58, { fontSize: 12, color: C.muted });
  });
  text(slide, "These are proposed actions for a portfolio scenario—not claims that an intervention produced business impact.", 56, 630, 1020, 26, { fontSize: 13, bold: true, color: C.coral });
  addFooter(slide);
  const notes = ["Use this slide to demonstrate the finding → option → measure → guardrail chain.", "No recommendation is presented as realised impact."];
  notes.sources = sourceLines("https://www.iiba.org/globalassets/business-analysis-resources/the-business-analysis-standard/files/the-business-analysis-standard.pdf", "https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

// Slide 10 — Close
{
  const slide = deck.slides.add();
  slide.background.fill = C.ink;
  rect(slide, 56, 48, 112, 4, C.teal);
  text(slide, "09 / PORTFOLIO EVIDENCE", 56, 70, 400, 22, { fontSize: 12, bold: true, color: C.teal });
  text(slide, "What this project proves", 56, 112, 720, 62, { fontSize: 42, bold: true, color: C.white });
  text(slide, "Not just that the charts work—why the decision can be trusted.", 56, 176, 760, 40, { fontSize: 18, color: "#D6D8DC" });
  const proof = [
    ["Problem framing", "Scope changed when evidence contradicted the brief"],
    ["Technical delivery", "Python pipeline · SQL · SQLite star schema"],
    ["Data governance", "KPI contract · quality log · source lineage"],
    ["BA discipline", "BRD · user stories · UAT · RTM · process model"],
    ["Executive communication", "Dashboard · Excel management pack · sourced deck"],
    ["Responsible analysis", "No invented profit, causality or business impact"],
  ];
  proof.forEach((item, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    const x = 56 + col * 592;
    const y = 254 + row * 104;
    rect(slide, x, y, 560, 80, "#303235", { geometry: "roundRect", line: "#4A4D52", lineWidth: 1 });
    rect(slide, x + 16, y + 17, 8, 46, i % 3 === 0 ? C.teal : i % 3 === 1 ? C.blue : C.coral, { geometry: "roundRect" });
    text(slide, item[0], x + 42, y + 13, 220, 22, { fontSize: 14, bold: true, color: C.white });
    text(slide, item[1], x + 42, y + 40, 486, 30, { fontSize: 12, color: "#BFC3C9" });
  });
  rect(slide, 56, 594, 1168, 1, "#4A4D52");
  text(slide, "Repository-ready package", 56, 616, 340, 28, { fontSize: 17, bold: true, color: C.teal });
  text(slide, "README · reproducible build · tests · final artifacts", 390, 619, 530, 24, { fontSize: 13, color: C.white });
  text(slide, "linkedin.com/in/onurusalan", 930, 619, 294, 24, { fontSize: 13, bold: true, color: C.white, align: "right" });
  addFooter(slide, true);
  const notes = ["Close on evidence and judgment, not a generic thank-you.", "If presenting in an interview, open the repository after this slide and show one control test."];
  notes.sources = sourceLines("https://www.iiba.org/globalassets/business-analysis-resources/the-business-analysis-standard/files/the-business-analysis-standard.pdf", "https://archive.ics.uci.edu/dataset/502/online+retail+ii");
  addNotes(slide, notes);
}

await fs.mkdir(OUTPUT_DIR, { recursive: true });
await fs.mkdir(QA_DIR, { recursive: true });

for (const [index, slide] of deck.slides.items.entries()) {
  const stem = `slide-${String(index + 1).padStart(2, "0")}`;
  const png = await deck.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(QA_DIR, `${stem}.png`), new Uint8Array(await png.arrayBuffer()));
  const layout = await slide.export({ format: "layout" });
  await fs.writeFile(path.join(QA_DIR, `${stem}.layout.json`), await layout.text(), "utf8");
}

const montage = await deck.export({ format: "webp", montage: true, scale: 1 });
await fs.writeFile(path.join(QA_DIR, "deck-montage.webp"), new Uint8Array(await montage.arrayBuffer()));

const inspection = await deck.inspect({
  kind: "slide,textbox,shape,image,chart,notes,layout",
  maxChars: 18000,
});
await fs.writeFile(path.join(QA_DIR, "inspection.ndjson"), inspection.ndjson, "utf8");

const pptx = await PresentationFile.exportPptx(deck);
await pptx.save(path.join(OUTPUT_DIR, "PROJE_01_EXECUTIVE_PRESENTATION.pptx"));
console.log(`Presentation created with ${deck.slides.items.length} slides.`);
console.log(`Output: ${path.join(OUTPUT_DIR, "PROJE_01_EXECUTIVE_PRESENTATION.pptx")}`);
