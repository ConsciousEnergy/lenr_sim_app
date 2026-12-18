/**
 * RFC 4180 CSV cell formatting and an independent row parser for export round-trips.
 * Used by the 50-row enhancement-timeline summary (and stream-as-summary exports).
 */

export function formatCsvCell(value) {
  if (value == null) return '';
  const text = String(value);
  if (/[",\r\n]/.test(text)) {
    return `"${text.replace(/"/g, '""')}"`;
  }
  return text;
}

/**
 * Parse one CSV record (no comment lines). Handles quoted fields and escaped quotes.
 */
export function parseCsvRow(line) {
  const fields = [];
  let current = '';
  let inQuotes = false;

  for (let index = 0; index < line.length; index += 1) {
    const char = line[index];
    if (inQuotes) {
      if (char === '"') {
        if (line[index + 1] === '"') {
          current += '"';
          index += 1;
        } else {
          inQuotes = false;
        }
      } else {
        current += char;
      }
      continue;
    }
    if (char === '"') {
      inQuotes = true;
    } else if (char === ',') {
      fields.push(current);
      current = '';
    } else {
      current += char;
    }
  }
  fields.push(current);
  return fields;
}

/** Split export text into comment header lines and tabular body (header + rows). */
export function splitCommentHeaderAndTable(csvText) {
  const lines = csvText.split(/\r?\n/);
  const tableLines = [];
  for (const line of lines) {
    if (line.startsWith('#') || line.trim() === '') continue;
    tableLines.push(line);
  }
  return tableLines;
}

export function parseCsvTable(csvText) {
  const tableLines = splitCommentHeaderAndTable(csvText);
  if (tableLines.length === 0) {
    return { headers: [], rows: [] };
  }
  const headers = parseCsvRow(tableLines[0]);
  const rows = tableLines.slice(1).map((line) => parseCsvRow(line));
  return { headers, rows };
}