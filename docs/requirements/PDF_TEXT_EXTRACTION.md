# PDF Text Extraction Standard

This project uses a two-step approach for requirement PDFs:
1. Try `pdftotext` first.
2. Use OCR (`pdftoppm` + `tesseract`) only if extracted text is empty or unreadable.

## 1) Primary extraction (text-based PDF)

```bash
pdftotext "<input.pdf>" "<input.txt>"
```

Example:

```bash
pdftotext "docs/requirements/feature-x/sources/spec.pdf" \
  "docs/requirements/feature-x/sources/spec.txt"
```

Output policy:
- Save `.txt` next to the source PDF.
- Use the same base filename.

## 2) OCR fallback (image/scanned PDF)

Convert PDF pages to PNG:

```bash
pdftoppm -png "<input.pdf>" "/tmp/ocr_page"
```

Run OCR for each page:

```bash
for p in /tmp/ocr_page-*.png; do
  tesseract "$p" "${p%.png}" -l eng >/dev/null 2>&1
done
```

Combine page outputs into one file:

```bash
cat /tmp/ocr_page-*.txt > "<output.txt>"
```

Cleanup:

```bash
rm -f /tmp/ocr_page-*.png /tmp/ocr_page-*.txt
```

## Fallback criteria

Use OCR if at least one condition is true:
- Output `.txt` is empty or almost empty.
- Content looks like binary/garbled text.
- Key headings and acceptance criteria are not readable.
