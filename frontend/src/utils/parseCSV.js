import Papa from "papaparse";

const NUMERIC_COLS = [
  "rating", "vader_compound", "vader_pos", "vader_neu", "vader_neg",
  "tb_polarity", "tb_subjectivity", "polarity_score",
];

export function parseCSV(url) {
  return new Promise((resolve, reject) => {
    Papa.parse(url, {
      download: true,
      header: true,
      skipEmptyLines: true,
      complete: ({ data, errors }) => {
        if (errors.length) console.warn("CSV parse warnings:", errors);
        const rows = data.map((row) => {
          const out = { ...row };
          NUMERIC_COLS.forEach((col) => {
            if (out[col] !== undefined && out[col] !== "") {
              out[col] = parseFloat(out[col]);
            }
          });
          out.date = row.date ? new Date(row.date) : null;
          return out;
        });
        resolve(rows);
      },
      error: reject,
    });
  });
}
