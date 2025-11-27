# Drug Test PDF Generator

A Python script to generate realistic drug test result PDFs for testing document extraction algorithms, particularly for handling tables that span multiple pages.

## Features

- **Realistic Layout**: Generates PDFs that mimic real drug testing laboratory reports
- **Multi-Page Support**: Creates 2-4 page documents with tables that flow continuously across pages
- **Variable Drug Selection**: Not all tests include all drugs - simulates real-world variability
- **Category Headers**: Black bars with white text for drug categories (e.g., "OPIOIDS", "BENZODIAZEPINES")
- **Proper Page Structure**: Headers, footers, patient information, and specimen validity results
- **Generic Branding**: No trademarked names or real contact information

## Installation

```bash
pip install -r requirements.txt
```

### Requirements
- reportlab >= 4.0.0
- PyMuPDF >= 1.23.0 (for PDF preview generation)
- Pillow >= 10.0.0 (for image handling)

## Usage

### Generate All Test PDFs

```bash
python generate_drug_test_pdfs.py
```

This will create 10 PDFs in the `generated_pdfs/` directory:
- `test_2page_minimal.pdf` (2 pages, ~20-40 drugs)
- `test_2page_standard.pdf` (2 pages, ~20-40 drugs)
- `test_3page_medium.pdf` (3 pages, ~40-70 drugs)
- `test_3page_varied.pdf` (3 pages, ~40-70 drugs)
- `test_4page_comprehensive.pdf` (4 pages, ~70-100 drugs)
- `test_4page_full.pdf` (4 pages, ~70-100 drugs)
- `test_random_1.pdf` through `test_random_4.pdf` (random 2-4 pages)

### Preview Mode

Convert existing PDFs to PNG images for visualization:

```bash
python generate_drug_test_pdfs.py --preview
```

This will create PNG images of each PDF page in the `pdf_previews/` directory.

### Programmatic Usage

```python
from generate_drug_test_pdfs import DrugTestPDFGenerator, pdf_to_images

# Create generator
generator = DrugTestPDFGenerator(output_dir="my_pdfs")

# Generate a specific PDF
pdf_path = generator.generate_pdf("my_test.pdf", num_pages=3)

# Convert to images for preview
images = pdf_to_images(pdf_path, output_dir="my_previews")
```

## Drug List

The `druglist.txt` file contains all available drugs organized by category:

- Natural and Semi-Synthetic Opioids
- Synthetic Opioids
- Benzodiazepines
- Stimulants
- SSRIs / SNRIs
- Antipsychotics
- Other Medications
- Illicit Substances
- Fentanyl Analogues
- Illicit Synthetic Opioids
- Illicit Benzodiazepines
- Synthetic Cannabinoids (Spice)
- Cathinones (Bath Salts)
- Novel Psychoactive Substances
- Recreational Substances

You can modify this file to add or remove drugs as needed.

## Generated PDF Structure

### Page 1: Consistency and Validity Results
- Patient information
- Specimen details (ID, dates, outcome)
- Consistency results sections
- Specimen validity test results (creatinine, oxidant, pH, specific gravity)

### Page 2+: LC-MS/MS Tabulated Results
- Patient info box (right side)
- Specimen validity results (left side)
- Reported medications box
- **Main results table** (flows continuously across pages):
  - TEST (drug name)
  - TEST METHOD (LC-MS/MS)
  - TEST OUTCOME (Negative/Positive)
  - MEASURED RESULTS (ng/mL)
  - CREATININE NORMALIZED RESULTS (ng/mg)
  - CUTOFF (ng/mL)

The table automatically breaks across pages while maintaining:
- Category headers (black bars with white text)
- Consistent formatting
- Proper alignment

## Use Cases

This generator is designed for:

1. **Testing Document Extraction Systems**: Ensure your extraction algorithm correctly handles:
   - Tables spanning multiple pages
   - Category headers interspersed with data rows
   - Variable drug lists (not all tests have all drugs)
   - Different page counts (2-4 pages)

2. **ML Training Data**: Generate synthetic drug test reports for training document understanding models

3. **QA Testing**: Create consistent test data for quality assurance processes

## Customization

### Adjust Number of Drugs
Modify the ranges in `_select_drugs_for_test()`:

```python
if num_pages == 2:
    selected_drugs = self._select_drugs_for_test(20, 40)
elif num_pages == 3:
    selected_drugs = self._select_drugs_for_test(40, 70)
else:  # 4+ pages
    selected_drugs = self._select_drugs_for_test(70, 100)
```

### Modify Table Layout
Adjust column widths in `_create_full_results_table()`:

```python
col_widths = [2.0*inch, 0.7*inch, 0.7*inch, 0.75*inch, 0.95*inch, 0.6*inch]
```

### Change Styling
All table styles are defined using ReportLab's `TableStyle` and can be customized.

## Notes

- Generated PDFs use dummy patient names, provider information, and contact details
- Test results are randomly generated (90% negative, 10% positive)
- Specimen validity results are always normal
- All dates are generated relative to the current date

