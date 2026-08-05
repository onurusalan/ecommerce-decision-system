import fs from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

process.on("uncaughtException", (error) => {
  console.error("WORKBOOK_BUILD_ERROR", error?.message ?? error);
  if (error?.stack) console.error(error.stack.split("\n").slice(0, 12).join("\n"));
  process.exitCode = 1;
});
process.on("unhandledRejection", (error) => {
  console.error("WORKBOOK_BUILD_REJECTION", error?.message ?? error);
  if (error?.stack) console.error(error.stack.split("\n").slice(0, 12).join("\n"));
  process.exitCode = 1;
});

const require = createRequire(import.meta.url);
const { SpreadsheetFile, Workbook } = require("@oai/artifact-tool");

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(SCRIPT_DIR, "..");
const OUTPUT_DIR = path.join(ROOT, "outputs");
const QA_DIR = path.join(ROOT, "assets", "qa", "workbook");
const payload = JSON.parse(
  await fs.readFile(path.join(ROOT, "reports", "artifact_payload.json"), "utf8"),
);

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

function styleSheet(sheet, lastColumn = "N") {
  sheet.showGridLines = false;
  sheet.getRange(`A1:${lastColumn}4`).format = {
    fill: C.bg,
    font: { name: "Aptos", color: C.ink, size: 10 },
    verticalAlignment: "center",
  };
}

function titleBlock(sheet, title, subtitle, lastColumn = "N") {
  sheet.getRange(`A1:${lastColumn}2`).merge();
  sheet.getRange("A1").values = [[title]];
  sheet.getRange("A1").format = {
    fill: C.ink,
    font: { name: "Aptos Display", color: C.white, size: 22, bold: true },
    horizontalAlignment: "left",
    verticalAlignment: "center",
  };
  sheet.getRange("A1").format.rowHeight = 34;
  sheet.getRange(`A3:${lastColumn}3`).merge();
  sheet.getRange("A3").values = [[subtitle]];
  sheet.getRange("A3").format = {
    fill: C.teal,
    font: { name: "Aptos", color: C.white, size: 10, bold: true },
  };
  sheet.getRange("A3").format.rowHeight = 23;
}

function sectionHeader(sheet, range, text) {
  sheet.getRange(range).merge();
  const anchor = range.split(":")[0];
  sheet.getRange(anchor).values = [[text]];
  sheet.getRange(anchor).format = {
    fill: C.tealLight,
    font: { name: "Aptos", color: C.teal, size: 11, bold: true },
    borders: { preset: "outside", style: "thin", color: C.line },
  };
}

function writeTable(sheet, startRow, headers, rows, name) {
  const startCol = 1;
  const endRow = startRow + rows.length;
  const endCol = headers.length;
  const range = sheet.getRangeByIndexes(startRow - 1, startCol - 1, rows.length + 1, headers.length);
  range.values = [headers, ...rows];
  const table = sheet.tables.add(range, true, name);
  table.style = "TableStyleMedium2";
  table.showBandedRows = true;
  table.showFilterButton = true;
  sheet.freezePanes.freezeRows(startRow);
  return { range, startRow, endRow, endCol };
}

function card(sheet, labelRange, valueRange, label, formula, fill, numberFormat) {
  sheet.getRange(labelRange).merge();
  sheet.getRange(valueRange).merge();
  const labelCell = labelRange.split(":")[0];
  const valueCell = valueRange.split(":")[0];
  sheet.getRange(labelCell).values = [[label]];
  sheet.getRange(valueCell).formulas = [[formula]];
  sheet.getRange(labelRange).format = {
    fill,
    font: { name: "Aptos", color: C.muted, size: 9, bold: true },
    borders: { preset: "outside", style: "thin", color: C.line },
    horizontalAlignment: "left",
  };
  sheet.getRange(valueRange).format = {
    fill: C.white,
    font: { name: "Aptos Display", color: C.ink, size: 22, bold: true },
    borders: { preset: "outside", style: "thin", color: C.line },
    horizontalAlignment: "left",
  };
  sheet.getRange(valueRange).setNumberFormat(numberFormat);
}

function plainRows(records, columns) {
  return records.map((record) => columns.map((column) => record[column] ?? null));
}

function round2(value) {
  return value == null ? null : Number(Number(value).toFixed(2));
}

const workbook = Workbook.create();
workbook.comments.setSelf({ displayName: "Onur Usalan" });

// Guide
const guide = workbook.worksheets.add("Guide");
styleSheet(guide, "L");
titleBlock(guide, "E-Commerce Decision System", "Workbook guide · Onur Usalan · Version 1.0", "L");
guide.getRange("A5:H5").merge();
guide.getRange("A5").values = [["How to use this workbook"]];
guide.getRange("A5").format = { font: { size: 18, bold: true, color: C.ink } };
guide.getRange("A7:H14").values = [
  ["1", "Executive Summary", "Start here for the decision view and governed KPIs.", null, null, null, null, null],
  ["2", "Monthly Trend", "Review seasonality; note that 2011-12 is partial.", null, null, null, null, null],
  ["3", "Country Analysis", "Assess market scale and concentration.", null, null, null, null, null],
  ["4", "Stock Code Analysis", "Compare item-code net sales and cancellation exposure; service/charge codes are retained.", null, null, null, null, null],
  ["5", "Customer Analysis", "Use RFM segments as transparent prioritisation—not prediction.", null, null, null, null, null],
  ["6", "Cancellation Analysis", "Select samples for investigation; source has no reason code.", null, null, null, null, null],
  ["7", "Data Quality", "Review issue counts and treatment decisions.", null, null, null, null, null],
  ["8", "Control Totals", "Audit formulas and reconciliation to the analytical pipeline.", null, null, null, null, null],
];
guide.getRange("A7:A14").format = { fill: C.teal, font: { color: C.white, bold: true, size: 12 }, horizontalAlignment: "center" };
guide.getRange("B7:B14").format = { fill: C.white, font: { bold: true, color: C.ink } };
guide.getRange("C7:H14").merge(true);
guide.getRange("C7:H14").format = { fill: C.white, font: { color: C.muted }, wrapText: true };
guide.getRange("A7:H14").format.borders = { preset: "all", style: "thin", color: C.line };
guide.getRange("A16:H18").merge();
guide.getRange("A16").values = [["Important: the dataset has no cost/COGS. Net sales = gross sales − cancellation amount; it is not profit. The workbook shows the top 100 stock-code/customer rows; service and charge codes are intentionally retained. The full model is supplied in SQLite and compressed CSV."]];
guide.getRange("A16:H18").format = { fill: C.coralLight, font: { color: C.ink, bold: true }, wrapText: true, borders: { preset: "outside", style: "thin", color: C.coral } };
guide.getRange("A20:H22").merge();
guide.getRange("A20").values = [["Source: UCI Online Retail II · CC BY 4.0 · https://doi.org/10.24432/C5CG6D"]];
guide.getRange("A20:H22").format = { fill: C.white, font: { color: C.muted, italic: true }, wrapText: true, borders: { preset: "outside", style: "thin", color: C.line } };
guide.getRange("A:A").format.columnWidth = 7;
guide.getRange("B:B").format.columnWidth = 24;
guide.getRange("C:H").format.columnWidth = 13;

// Control Totals first so cross-sheet formulas resolve.
const controls = workbook.worksheets.add("Control Totals");
styleSheet(controls, "H");
titleBlock(controls, "Control Totals", "Pipeline values, formula checks and audit differences", "H");
const m = payload.metrics;
controls.getRange("A5:C18").values = [
  ["Control", "Value", "Definition / check"],
  ["Source rows", m.source_rows, "All rows read from both sheets"],
  ["Valid lines", m.valid_lines, "Rows included in the fact model"],
  ["Invalid lines", m.invalid_lines, "Rows retained in clean file but excluded from KPIs"],
  ["Gross sales", round2(m.gross_sales), "Pipeline control total"],
  ["Cancellation amount", round2(m.cancellation_amount), "Pipeline control total"],
  ["Net sales · pipeline", round2(m.net_sales), "Pipeline control total"],
  ["Net sales · formula", null, "Gross sales − cancellation amount"],
  ["Net sales difference", null, "Expected £0.00"],
  ["Completed orders", m.completed_orders, "Distinct sale invoices"],
  ["AOV · pipeline", round2(m.average_order_value), "Pipeline control total"],
  ["AOV · formula", null, "Gross sales / completed orders"],
  ["AOV difference", null, "Expected £0.00"],
  ["Cancellation value rate", m.cancellation_value_rate, "Cancellation amount / gross sales"],
];
controls.getRange("B12").formulas = [["=ROUND(B9-B10,2)"]];
controls.getRange("B13").formulas = [["=B12-B11"]];
controls.getRange("B16").formulas = [["=ROUND(B9/B14,2)"]];
controls.getRange("B17").formulas = [["=B16-B15"]];
controls.getRange("B18").formulas = [["=B10/B9"]];
controls.getRange("A5:C5").format = { fill: C.ink, font: { color: C.white, bold: true } };
controls.getRange("A6:C18").format.borders = { preset: "all", style: "thin", color: C.line };
controls.getRange("B9:B17").setNumberFormat("£#,##0.00");
controls.getRange("B18").setNumberFormat("0.0%");
controls.getRange("A:A").format.columnWidth = 27;
controls.getRange("B:B").format.columnWidth = 19;
controls.getRange("C:C").format.columnWidth = 46;
controls.getRange("A20:C22").merge();
controls.getRange("A20").values = [["PASS condition: net-sales and AOV differences are zero within currency rounding. SQLite quality checks separately verify zero orphan keys."]];
controls.getRange("A20:C22").format = { fill: C.tealLight, font: { color: C.teal, bold: true }, wrapText: true, borders: { preset: "outside", style: "thin", color: C.teal } };

// Executive summary
const executive = workbook.worksheets.add("Executive Summary");
styleSheet(executive, "N");
titleBlock(executive, "Executive Summary", `${m.date_min} → ${m.date_max} · Decision view`, "N");
card(executive, "A5:C5", "A6:C8", "NET SALES (£m) · NOT PROFIT", "='Control Totals'!B11/1000000", C.tealLight, "0.00");
card(executive, "D5:F5", "D6:F8", "COMPLETED ORDERS", "='Control Totals'!B14", C.blueLight, "#,##0");
card(executive, "G5:I5", "G6:I8", "AVERAGE ORDER VALUE (£)", "=ROUND('Control Totals'!B16,0)", C.tealLight, "#,##0");
card(executive, "J5:L5", "J6:L8", "CANCELLATION / GROSS", "='Control Totals'!B18", C.coralLight, "0.0%");
executive.getRange("M5:N8").merge();
executive.getRange("M5").values = [["Decision cue\nInvestigate cancellation exposure first; validate cause before intervention."]];
executive.getRange("M5:N8").format = { fill: C.ink, font: { color: C.white, bold: true, size: 10 }, wrapText: true, borders: { preset: "outside", style: "thin", color: C.ink } };

const monthlyEnd = 5 + payload.monthly.length;
const trendChart = executive.charts.add("line", { chartType: "line", title: "Monthly net sales (£)", hasLegend: false });
const trendSeries = trendChart.series.add("Net sales");
trendSeries.categoryFormula = `'Monthly Trend'!$A$6:$A$${monthlyEnd}`;
trendSeries.formula = `'Monthly Trend'!$D$6:$D$${monthlyEnd}`;
trendSeries.fill = C.teal;
trendChart.xAxis = { axisType: "textAxis", textStyle: { fontSize: 9 } };
trendChart.yAxis = { numberFormatCode: "£0.0,,\"m\"", majorGridlines: { style: "solid", fill: C.line, width: 1 } };
trendChart.titleTextStyle.fontSize = 13;
trendChart.setPosition("A11", "H28");

const countryChart = executive.charts.add("bar", { chartType: "bar", title: "Top markets by net sales (£)", hasLegend: false });
const countrySeries = countryChart.series.add("Net sales");
countrySeries.categoryFormula = "'Country Analysis'!$A$6:$A$13";
countrySeries.formula = "'Country Analysis'!$D$6:$D$13";
countrySeries.fill = C.blue;
countryChart.xAxis = { numberFormatCode: "£0.0,,\"m\"", majorGridlines: { style: "solid", fill: C.line, width: 1 } };
countryChart.yAxis = { textStyle: { fontSize: 9 } };
countryChart.titleTextStyle.fontSize = 13;
countryChart.setPosition("I11", "N28");
executive.getRange("A30:N31").merge();
executive.getRange("A30").values = [["Interpretation guardrail: 2011-12 is a nine-day partial month. Observed associations do not establish campaign, product or operational causality."]];
executive.getRange("A30:N31").format = { fill: C.coralLight, font: { color: C.ink, bold: true }, wrapText: true, borders: { preset: "outside", style: "thin", color: C.coral } };
executive.getRange("A:N").format.columnWidth = 11;

// Monthly trend data
const monthly = workbook.worksheets.add("Monthly Trend");
styleSheet(monthly, "I");
titleBlock(monthly, "Monthly Trend", "Complete history; December 2011 is partial", "I");
const monthlyHeaders = ["Month", "Gross Sales", "Cancellation Amount", "Net Sales", "Completed Orders", "Cancellation Orders", "Active Customers", "AOV", "Cancellation Rate"];
const monthlyRows = payload.monthly.map((record) => [
  record.month,
  round2(record.gross_sales),
  round2(record.cancellation_amount),
  round2(record.net_sales),
  record.completed_orders,
  record.cancellation_orders,
  record.active_customers,
  round2(record.average_order_value),
  record.cancellation_value_rate,
]);
writeTable(monthly, 5, monthlyHeaders, monthlyRows, "MonthlyKpiTable");
monthly.getRange(`B6:D${monthlyEnd}`).setNumberFormat("£#,##0.00");
monthly.getRange(`E6:G${monthlyEnd}`).setNumberFormat("#,##0");
monthly.getRange(`H6:H${monthlyEnd}`).setNumberFormat("£#,##0.00");
monthly.getRange(`I6:I${monthlyEnd}`).setNumberFormat("0.0%");
monthly.getRange("A:A").format.columnWidth = 13;
monthly.getRange("B:D").format.columnWidth = 18;
monthly.getRange("E:G").format.columnWidth = 17;
monthly.getRange("H:I").format.columnWidth = 18;

// Country analysis
const country = workbook.worksheets.add("Country Analysis");
styleSheet(country, "J");
titleBlock(country, "Country Analysis", "Scale, concentration and cancellation exposure", "J");
const countryHeaders = ["Country", "Gross Sales", "Cancellation Amount", "Net Sales", "Completed Orders", "Active Customers", "Sales Share", "Cumulative Share", "AOV", "Cancellation Rate"];
const countryRows = payload.countries.map((record) => [
  record.country,
  round2(record.gross_sales),
  round2(record.cancellation_amount),
  round2(record.net_sales),
  record.completed_orders,
  record.active_customers,
  record.sales_share,
  record.cumulative_sales_share,
  round2(record.average_order_value),
  record.cancellation_value_rate,
]);
const countryEnd = 5 + countryRows.length;
writeTable(country, 5, countryHeaders, countryRows, "CountryAnalysisTable");
country.getRange(`B6:D${countryEnd}`).setNumberFormat("£#,##0.00");
country.getRange(`E6:F${countryEnd}`).setNumberFormat("#,##0");
country.getRange(`G6:H${countryEnd}`).setNumberFormat("0.0%");
country.getRange(`I6:I${countryEnd}`).setNumberFormat("£#,##0.00");
country.getRange(`J6:J${countryEnd}`).setNumberFormat("0.0%");
country.getRange(`D6:D${countryEnd}`).conditionalFormats.add("dataBar", { color: C.blue, gradient: false });
country.getRange("A:A").format.columnWidth = 23;
country.getRange("B:D").format.columnWidth = 18;
country.getRange("E:J").format.columnWidth = 16;

// Stock-code analysis
const product = workbook.worksheets.add("Stock Code Analysis");
styleSheet(product, "I");
titleBlock(product, "Stock Code Analysis", "Top 100 items by net sales · includes service/charge codes · full model in SQLite", "I");
const productHeaders = ["Stock Code", "Description", "Gross Sales", "Cancellation Amount", "Net Sales", "Net Units", "Completed Orders", "Sales Share", "Cancellation Rate"];
const productRows = payload.products.map((record) => [
  record.stock_code,
  record.description,
  round2(record.gross_sales),
  round2(record.cancellation_amount),
  round2(record.net_sales),
  record.net_units,
  record.completed_orders,
  record.sales_share,
  record.cancellation_value_rate,
]);
const productEnd = 5 + productRows.length;
writeTable(product, 5, productHeaders, productRows, "ProductAnalysisTable");
product.getRange(`C6:E${productEnd}`).setNumberFormat("£#,##0.00");
product.getRange(`F6:G${productEnd}`).setNumberFormat("#,##0");
product.getRange(`H6:I${productEnd}`).setNumberFormat("0.0%");
product.getRange(`E6:E${productEnd}`).conditionalFormats.add("dataBar", { color: C.teal, gradient: false });
product.getRange(`I6:I${productEnd}`).conditionalFormats.add("colorScale", { colors: [C.white, C.coralLight, C.coral] });
product.getRange("A:A").format.columnWidth = 15;
product.getRange("B:B").format.columnWidth = 42;
product.getRange("C:I").format.columnWidth = 17;

// Customer analysis
const customer = workbook.worksheets.add("Customer Analysis");
styleSheet(customer, "L");
titleBlock(customer, "Customer Analysis", "Top 100 by net sales · repository-safe customer references", "L");
const customerHeaders = ["Customer Ref", "Gross Sales", "Cancellation Amount", "Net Sales", "Completed Orders", "Last Purchase", "First Purchase", "Recency Days", "AOV", "R Score", "F Score", "M Score", "Segment"];
const customerRows = payload.customers.map((record) => [
  record.customer_ref,
  round2(record.gross_sales),
  round2(record.cancellation_amount),
  round2(record.net_sales),
  record.completed_orders,
  record.last_purchase ? String(record.last_purchase).slice(0, 10) : null,
  record.first_purchase ? String(record.first_purchase).slice(0, 10) : null,
  record.recency_days,
  round2(record.average_order_value),
  record.recency_score,
  record.frequency_score,
  record.monetary_score,
  record.segment,
]);
const customerEnd = 5 + customerRows.length;
writeTable(customer, 5, customerHeaders, customerRows, "CustomerAnalysisTable");
customer.getRange(`B6:D${customerEnd}`).setNumberFormat("£#,##0.00");
customer.getRange(`E6:E${customerEnd}`).setNumberFormat("#,##0");
customer.getRange(`H6:H${customerEnd}`).setNumberFormat("#,##0");
customer.getRange(`I6:I${customerEnd}`).setNumberFormat("£#,##0.00");
customer.getRange(`D6:D${customerEnd}`).conditionalFormats.add("dataBar", { color: C.teal, gradient: false });
customer.getRange("A:A").format.columnWidth = 15;
customer.getRange("B:E").format.columnWidth = 18;
customer.getRange("F:G").format.columnWidth = 22;
customer.getRange("H:L").format.columnWidth = 14;
customer.getRange("M:M").format.columnWidth = 20;

// Cancellation analysis
const cancel = workbook.worksheets.add("Cancellation Analysis");
styleSheet(cancel, "E");
titleBlock(cancel, "Cancellation Analysis", "Top 100 month-country combinations by cancellation amount", "E");
const cancelHeaders = ["Month", "Country", "Cancellation Amount", "Cancellation Orders", "Cancellation Lines"];
const cancelRows = payload.cancellations.map((record) => [
  record.month,
  record.country,
  round2(record.cancellation_amount),
  record.cancellation_orders,
  record.cancellation_lines,
]);
const cancelEnd = 5 + cancelRows.length;
writeTable(cancel, 5, cancelHeaders, cancelRows, "CancellationAnalysisTable");
cancel.getRange(`C6:C${cancelEnd}`).setNumberFormat("£#,##0.00");
cancel.getRange(`D6:E${cancelEnd}`).setNumberFormat("#,##0");
cancel.getRange(`C6:C${cancelEnd}`).conditionalFormats.add("dataBar", { color: C.coral, gradient: false });
cancel.getRange("A:A").format.columnWidth = 14;
cancel.getRange("B:B").format.columnWidth = 26;
cancel.getRange("C:E").format.columnWidth = 21;

// Data quality
const quality = workbook.worksheets.add("Data Quality");
styleSheet(quality, "E");
titleBlock(quality, "Data Quality", "Measured issues, severity and treatment decisions", "E");
const qualityHeaders = ["Check", "Affected Rows", "Affected %", "Severity", "Treatment"];
const qualityRows = plainRows(payload.quality, ["check", "affected_rows", "affected_pct", "severity", "treatment"]);
const qualityEnd = 5 + qualityRows.length;
writeTable(quality, 5, qualityHeaders, qualityRows, "DataQualityTable");
quality.getRange(`B6:B${qualityEnd}`).setNumberFormat("#,##0");
quality.getRange(`C6:C${qualityEnd}`).setNumberFormat("0.00%");
quality.getRange(`D6:D${qualityEnd}`).conditionalFormats.add("containsText", { text: "Critical", format: { fill: C.coral, font: { color: C.white, bold: true } } });
quality.getRange("A:A").format.columnWidth = 34;
quality.getRange("B:C").format.columnWidth = 17;
quality.getRange("D:D").format.columnWidth = 15;
quality.getRange("E:E").format.columnWidth = 56;

// KPI dictionary
const kpi = workbook.worksheets.add("KPI Dictionary");
styleSheet(kpi, "F");
titleBlock(kpi, "KPI Dictionary", "Governed definitions used across code, SQL, workbook and deck", "F");
const kpiRows = [
  ["Gross sales", "Positive valid sale-line value", "SUM(quantity × unit_price) for status = sale", "Transaction line", "Excludes cancellations and invalid lines; not collected cash"],
  ["Cancellation amount", "Absolute recorded cancellation value", "SUM(ABS(quantity × unit_price)) for status = cancellation", "Transaction line", "No cancellation reason; not necessarily product return"],
  ["Cancellation invoices", "Distinct official cancellation invoices", "COUNT DISTINCT(invoice_no) where invoice starts C", "Invoice", "Not a customer return rate"],
  ["Stock adjustments", "Non-C negative-quantity records", "COUNT DISTINCT(invoice_no) where status = adjustment", "Invoice", "Excluded from cancellation KPIs"],
  ["Net sales", "Sales value after recorded cancellation", "Gross sales − cancellation amount", "Selected context", "Not profit, margin or recognised revenue"],
  ["Completed orders", "Distinct invoices with a valid sale line", "COUNT DISTINCT(invoice_no) where status = sale", "Invoice", "Fulfilment/payment status unavailable"],
  ["Average order value", "Mean gross sales per completed invoice", "Gross sales / completed orders", "Selected context", "Gross, not net, order value"],
  ["Cancellation value rate", "Cancellation value relative to gross sale value", "Cancellation amount / gross sales", "Selected context", "Not a return rate"],
  ["Active identified customers", "Known IDs with a completed order", "COUNT DISTINCT(customer_id) on sale lines", "Customer", "Missing IDs excluded"],
  ["Repeat customer rate", "Active known customers with 2+ orders", "Repeat customers / active identified customers", "Observed period", "Not a retention rate"],
  ["RFM segment", "Transparent prioritisation heuristic", "Quintile scores for recency, frequency, monetary", "Customer", "Not a predictive model"],
];
writeTable(kpi, 5, ["KPI", "Business Definition", "Formula", "Grain", "Caveat"], kpiRows, "KpiDictionaryTable");
kpi.getRange("A:A").format.columnWidth = 26;
kpi.getRange("B:B").format.columnWidth = 38;
kpi.getRange("C:C").format.columnWidth = 48;
kpi.getRange("D:D").format.columnWidth = 18;
kpi.getRange("E:E").format.columnWidth = 52;
kpi.getRange("A5:E16").format.wrapText = true;

// Source and limits
const source = workbook.worksheets.add("Source & Limits");
styleSheet(source, "H");
titleBlock(source, "Source & Limits", "Provenance, licence and interpretation guardrails", "H");
source.getRange("A5:B14").values = [
  ["Item", "Detail"],
  ["Dataset", "Online Retail II"],
  ["Publisher", "UCI Machine Learning Repository"],
  ["Citation", "Chen, D. (2012). Online Retail II [Dataset]."],
  ["DOI", "https://doi.org/10.24432/C5CG6D"],
  ["Licence", "CC BY 4.0"],
  ["Coverage", `${m.date_min} to ${m.date_max}`],
  ["Observed rows", m.source_rows],
  ["Primary limitation", "No product cost/COGS: profitability cannot be calculated."],
  ["Additional limitations", "No cancellation reason, fulfilment status, channel, promotion or consent field. December 2011 is partial."],
];
source.getRange("A5:B5").format = { fill: C.ink, font: { color: C.white, bold: true } };
source.getRange("A6:B14").format = { fill: C.white, wrapText: true, borders: { preset: "all", style: "thin", color: C.line } };
source.getRange("A:A").format.columnWidth = 25;
source.getRange("B:B").format.columnWidth = 85;
source.getRange("A16:B19").merge();
source.getRange("A16").values = [["Responsible-use statement: this is an educational portfolio case using public historical data. Do not attempt to re-identify customers, infer protected traits or present the findings as work commissioned by the retailer."]];
source.getRange("A16:B19").format = { fill: C.coralLight, font: { color: C.ink, bold: true }, wrapText: true, borders: { preset: "outside", style: "thin", color: C.coral } };
workbook.comments.addThread({ cell: source.getRange("B9") }, "Primary source: https://doi.org/10.24432/C5CG6D (accessed 2026-08-05)");

await fs.mkdir(OUTPUT_DIR, { recursive: true });
await fs.mkdir(QA_DIR, { recursive: true });

const sheetNames = workbook.worksheets.items.map((sheet) => sheet.name);
for (const sheetName of sheetNames) {
  const preview = await workbook.render({ sheetName, autoCrop: "all", scale: 1, format: "png" });
  const safeName = sheetName.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  await fs.writeFile(path.join(QA_DIR, `${safeName}.png`), new Uint8Array(await preview.arrayBuffer()));
}

const inspection = await workbook.inspect({
  kind: "workbook,sheet,table,formula,drawing",
  maxChars: 12000,
  tableMaxRows: 4,
  tableMaxCols: 8,
  options: { maxResults: 200 },
});
await fs.writeFile(path.join(QA_DIR, "inspection.ndjson"), inspection.ndjson, "utf8");

const errors = await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  maxChars: 4000,
  options: { useRegex: true, maxResults: 100 },
});
await fs.writeFile(path.join(QA_DIR, "formula-errors.ndjson"), errors.ndjson, "utf8");

const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(path.join(OUTPUT_DIR, "PROJE_01_ECOMMERCE_DECISION_SYSTEM.xlsx"));
console.log(`Workbook created with ${sheetNames.length} sheets.`);
console.log(`Output: ${path.join(OUTPUT_DIR, "PROJE_01_ECOMMERCE_DECISION_SYSTEM.xlsx")}`);
