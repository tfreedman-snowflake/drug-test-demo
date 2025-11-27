#!/usr/bin/env python3
"""
Drug Test PDF Generator

Generates realistic drug test result PDFs for testing document extraction.
Creates multi-page PDFs (2-4 pages) with drug tables that span across pages to test
document extraction algorithms, particularly for handling table continuations.
"""

import random
import string
from datetime import datetime, timedelta
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, PageBreak, Image, Frame, PageTemplate
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from io import BytesIO
import os

try:
    import fitz  # PyMuPDF
    from PIL import Image as PILImage
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False


class DrugTestPDFGenerator:
    def __init__(self, output_dir="generated_pdfs"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Load drug list
        self.drug_categories = self._load_drug_list()
        
        # Sample names for generating test patients
        self.first_names = ["JOHN", "JANE", "ROBERT", "MARY", "MICHAEL", "PATRICIA", 
                           "DAVID", "JENNIFER", "WILLIAM", "LINDA", "RICHARD", "ELIZABETH",
                           "THOMAS", "SARAH", "CHARLES", "JESSICA", "DANIEL", "KAREN"]
        self.last_names = ["SMITH", "JOHNSON", "WILLIAMS", "BROWN", "JONES", "GARCIA",
                          "MILLER", "DAVIS", "RODRIGUEZ", "MARTINEZ", "HERNANDEZ", "LOPEZ"]
        self.middle_names = ["JAMES", "MARIE", "LEE", "ANNE", "LYNN", "RAY", "MICHAEL",
                            "ELIZABETH", "JOSEPH", "ROSE"]
        
        self.providers = ["Scott Warren", "Dr. Amanda Chen", "Dr. Robert Mills", 
                         "Dr. Sarah Peterson", "Dr. Michael Thompson"]
        self.practices = ["Kathryn Test Practice 1 - Staging", "Medical Center Testing",
                         "Community Health Center", "Primary Care Associates"]
        
    def _load_drug_list(self):
        """Parse druglist.txt and organize by category"""
        categories = {}
        current_category = None
        
        with open('druglist.txt', 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                if line.startswith('##'):
                    # New category
                    current_category = line.replace('##', '').strip()
                    categories[current_category] = []
                elif line.startswith('#'):
                    # Single # is just a comment, skip
                    continue
                elif line.startswith('-'):
                    # Drug item
                    drug = line.replace('-', '').strip()
                    if current_category:
                        categories[current_category].append(drug)
        
        return categories
    
    def _map_to_table_category(self, category):
        """Map drug list categories to table display names"""
        mapping = {
            "Natural and Semi-Synthetic Opioids": "NATURAL AND SEMI-SYNTHETIC OPIOIDS",
            "Synthetic Opioids": "SYNTHETIC OPIOIDS",
            "Benzodiazepines": "BENZODIAZEPINES",
            "Stimulants": "STIMULANTS",
            "SSRIs / SNRIs": "SSRIs / SNRIs",
            "Antipsychotics": "ANTIPSYCHOTICS",
            "Other Medications": "OTHER",
            "Illicit Substances": "ILLICITS",
            "Fentanyl Analogues": "FENTANYL ANALOGUES",
            "Illicit Synthetic Opioids": "ILLICITS - SYNTHETIC OPIOIDS",
            "Illicit Benzodiazepines": "ILLICITS - BENZODIAZEPINES",
            "Synthetic Cannabinoids (Spice)": "ILLICITS - SYNTHETIC CANNABINOIDS (Spice)",
            "Cathinones (Bath Salts)": "ILLICITS - CATHINONES (Bath salts)",
            "Novel Psychoactive Substances": "NOVEL PSYCHOACTIVE SUBSTANCES",
            "Recreational Substances": "RECREATIONAL SUBSTANCES"
        }
        return mapping.get(category, category.upper())
    
    def _generate_patient_data(self):
        """Generate random patient information"""
        first = random.choice(self.first_names)
        middle = random.choice(self.middle_names)
        last = random.choice(self.last_names)
        
        # Generate dates
        collected_date = datetime.now() - timedelta(days=random.randint(5, 30))
        received_date = collected_date + timedelta(days=random.randint(1, 3))
        tested_date = received_date + timedelta(days=random.randint(1, 5))
        completed_date = tested_date + timedelta(days=random.randint(0, 2))
        
        # Generate IDs
        specimen_id = f"MH{random.randint(10000000, 99999999):08d}"
        accession_id = f"AB{random.randint(10000000, 99999999):08d}"
        npi = f"{random.randint(1000000000, 9999999999):010d}"
        
        # DOB
        dob = datetime.now() - timedelta(days=random.randint(18*365, 80*365))
        
        return {
            "name": f"{last}, {first} {middle}",
            "dob": dob.strftime("%m/%d/%Y"),
            "specimen_id": specimen_id,
            "accession_id": accession_id,
            "provider": random.choice(self.providers),
            "npi": npi,
            "practice": random.choice(self.practices),
            "collected": collected_date.strftime("%m/%d/%y"),
            "received": received_date.strftime("%m/%d/%y %I:%M %p"),
            "tested": tested_date.strftime("%m/%d/%y"),
            "completed": completed_date.strftime("%m/%d/%y"),
            "report_date": completed_date.strftime("%m/%d/%Y")
        }
    
    def _select_drugs_for_test(self, min_drugs=30, max_drugs=100):
        """
        Select a subset of drugs to include in this test.
        Not all tests include all drugs - this creates variability.
        """
        selected = {}
        all_categories = list(self.drug_categories.keys())
        
        # Always include some core categories
        core_categories = [
            "Natural and Semi-Synthetic Opioids",
            "Synthetic Opioids",
            "Benzodiazepines",
            "Illicit Substances"
        ]
        
        # Randomly include other categories
        optional_categories = [cat for cat in all_categories if cat not in core_categories]
        if optional_categories:
            num_optional = random.randint(1, len(optional_categories))
            included_categories = core_categories + random.sample(optional_categories, num_optional)
        else:
            included_categories = core_categories
        
        total_drugs = 0
        for category in included_categories:
            drugs = self.drug_categories[category]
            # Include 40-100% of drugs from each category
            num_to_include = random.randint(int(len(drugs) * 0.4), len(drugs))
            selected[category] = random.sample(drugs, num_to_include)
            total_drugs += num_to_include
        
        # Adjust to meet min/max requirements
        while total_drugs < min_drugs:
            # Add more drugs
            cat = random.choice(included_categories)
            available = [d for d in self.drug_categories[cat] if d not in selected[cat]]
            if available:
                selected[cat].append(random.choice(available))
                total_drugs += 1
        
        while total_drugs > max_drugs:
            # Remove some drugs
            cat = random.choice(included_categories)
            if len(selected[cat]) > 1:
                selected[cat].pop()
                total_drugs -= 1
        
        return selected
    
    def _generate_cutoff_values(self):
        """Generate realistic cutoff values for different drugs"""
        cutoffs = {
            # Opioids
            "Codeine": 50, "Morphine": 50, "Hydrocodone": 50, "Norhydrocodone": 50,
            "Hydromorphone": 50, "Oxycodone": 50, "Noroxycodone": 50, "Oxymorphone": 50,
            "Buprenorphine": 5, "Norbuprenorphine": 20,
            
            # Synthetic Opioids
            "Fentanyl": 1, "Norfentanyl": 8, "Methadone": 100,
            "EDDP (Methadone metabolite)": 100, "Tramadol": 100,
            "O-desmethyl-tramadol": 100, "N-desmethyl-tramadol": 100,
            "Tapentadol": 50, "Meperidine": 50, "Normeperidine": 50,
            
            # Benzodiazepines
            "Alpha-Hydroxyalprazolam": 20, "7-Amino-Clonazepam": 20,
            "Lorazepam": 40, "Nordiazepam": 40, "Temazepam": 50, "Oxazepam": 40,
            
            # Stimulants
            "Amphetamine": 100, "Methamphetamine": 100, "Methylphenidate": 50,
            "Ritalinic Acid": 50,
            
            # SSRIs/SNRIs
            "Citalopram/Escitalopram": 25,
            "N-Desmethylcitalopram/N-Desmethylescitalopram": 25,
            "Hydroxybupropion": 50, "Duloxetine": 25, "Fluoxetine": 25,
            "Norfluoxetine": 25, "Paroxetine": 25, "Sertraline": 10,
            "Trazodone": 10, "Venlafaxine": 100, "Desmethylvenlafaxine": 100,
            
            # Antipsychotics
            "Aripiprazole": 5, "OPC-3373": 15, "Clozapine": 25,
            "N-desmethylclozapine": 25, "Haloperidol": 5,
            "Haloperidol metabolite": 5, "Olanzapine": 25,
            "Quetiapine": 25, "Norquetiapine": 25, "Risperidone": 10,
            "Hydroxyrisperidone": 25,
            
            # Other
            "Gabapentin": 1000, "Pregabalin": 400, "Lamotrigine": 50,
            "Ketamine": 50, "Norketamine": 50, "Naltrexone": 10,
            "Naltrexol (Naltrexone metabolite)": 10, "Naloxone": 20,
            "cZolpidem (Zolpidem metabolite)": 10, "Carisoprodol": 100,
            "Meprobamate": 100, "Pentobarbital": 200, "Phenobarbital": 200,
            "Secobarbital": 200, "Butalbital": 200, "Amitriptyline": 50,
            "Nortriptyline": 50, "Imipramine": 50, "Desipramine": 50,
            "Cyclobenzaprine": 50, "Dextromethorphan": 50,
            "Levorphanol / Dextrorphan": 50, "Phentermine": 50,
            
            # Illicits
            "Cocaine metabolite": 50, "cTHC (Marijuana metabolite)": 15,
            "MDMA": 100, "6-MAM (Heroin metabolite)": 10, "Phencyclidine": 10,
            
            # Fentanyl Analogues
            "Acetyl fentanyl": 2, "Acetyl norfentanyl": 5, "Acryl fentanyl": 1,
            "Carfentanil": 2, "Para-fluorofentanyl": 1,
            
            # Illicit Synthetic Opioids
            "2-methyl AP-237": 10, "Brorphine": 15, "Metonitazene": 5,
            
            # Illicit Benzos
            "8-aminoclonazolam": 10, "Etizolam": 10, "Alpha-hydroxyetizolam": 10,
            "Flualprazolam": 10, "Flubromazolam": 10,
            
            # Synthetic Cannabinoids
            "4F-MDMB-BUTICA": 4, "5F-ADB-M7": 4, "5F-MDMB-PICA": 4,
            "AB-FUBINACA-M3": 4, "ADB-4en-PINACA": 4, "ADB-BUTINACA": 4,
            "MDMB-4en-PINACA": 4, "MDMB-4en-PINACA-BA": 4, "MDMB-BUTINACA": 4,
            
            # Cathinones
            "Eutylone": 10, "Methylone": 3,
            
            # Novel Psychoactive
            "Xylazine": 10, "4-hydroxy Xylazine": 10,
            
            # Recreational
            "Mitragynine (Kratom alkaloid)": 1, "7-OH-Mitragynine (Kratom alkaloid)": 1,
            "Ethyl Glucuronide": 500, "Ethyl Sulfate": 500
        }
        return cutoffs
    
    def _generate_test_results(self, selected_drugs):
        """Generate test outcomes (mostly negative, some positive)"""
        cutoffs = self._generate_cutoff_values()
        results = []
        
        for category, drugs in selected_drugs.items():
            for drug in drugs:
                # 90% negative, 10% positive
                outcome = "Negative" if random.random() < 0.9 else "Positive"
                
                # For positive results, generate a measured value
                measured = ""
                creatinine_normalized = ""
                if outcome == "Positive":
                    cutoff = cutoffs.get(drug, 50)
                    # Generate value above cutoff
                    measured = str(random.randint(int(cutoff * 1.5), int(cutoff * 10)))
                    creatinine_normalized = str(random.randint(int(cutoff * 0.5), int(cutoff * 5)))
                
                results.append({
                    "category": self._map_to_table_category(category),
                    "drug": drug,
                    "method": "LC-MS/MS",
                    "outcome": outcome,
                    "measured": measured,
                    "creatinine": creatinine_normalized,
                    "cutoff": cutoffs.get(drug, 50)
                })
        
        # Sort by category order and then alphabetically within category
        category_order = [
            "NATURAL AND SEMI-SYNTHETIC OPIOIDS",
            "SYNTHETIC OPIOIDS",
            "BENZODIAZEPINES",
            "STIMULANTS",
            "SSRIs / SNRIs",
            "ANTIPSYCHOTICS",
            "OTHER",
            "ILLICITS",
            "FENTANYL ANALOGUES",
            "ILLICITS - SYNTHETIC OPIOIDS",
            "ILLICITS - BENZODIAZEPINES",
            "ILLICITS - SYNTHETIC CANNABINOIDS (Spice)",
            "ILLICITS - CATHINONES (Bath salts)",
            "NOVEL PSYCHOACTIVE SUBSTANCES",
            "RECREATIONAL SUBSTANCES"
        ]
        
        def sort_key(item):
            try:
                cat_idx = category_order.index(item["category"])
            except ValueError:
                cat_idx = 999
            return (cat_idx, item["drug"])
        
        results.sort(key=sort_key)
        return results
    
    def _create_header_page(self, canvas, doc, patient_data):
        """Create the first page with consistency and validity results"""
        canvas.saveState()
        
        # Logo placeholder (top left) - Generic name
        canvas.setFont("Helvetica-Bold", 10)
        canvas.drawString(0.5*inch, 10.5*inch, "LABORATORY")
        canvas.drawString(0.5*inch, 10.3*inch, "TESTING")
        
        # Title (center)
        canvas.setFont("Helvetica-Bold", 18)
        canvas.drawString(3.5*inch, 10.5*inch, "DRUG TEST UDT")
        canvas.setFont("Helvetica-Bold", 14)
        canvas.drawString(3.8*inch, 10.2*inch, "Test Report")
        canvas.setFont("Helvetica", 10)
        canvas.drawString(3.3*inch, 9.95*inch, "Consistency and Validity Results")
        
        # Hotline (top right)
        canvas.setFont("Helvetica-Bold", 10)
        canvas.drawString(6.5*inch, 10.5*inch, "Support Hotline")
        canvas.setFont("Helvetica-Bold", 12)
        canvas.drawString(6.5*inch, 10.3*inch, "800.123.4567")
        
        # Patient Information (left side)
        y = 9.5*inch
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(0.5*inch, y, "Patient Name:")
        canvas.setFont("Helvetica", 9)
        canvas.drawString(1.5*inch, y, patient_data["name"])
        
        y -= 0.2*inch
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(0.5*inch, y, "Patient SSN:")
        
        y -= 0.2*inch
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(0.5*inch, y, "Patient DOB:")
        canvas.setFont("Helvetica", 9)
        canvas.drawString(1.5*inch, y, patient_data["dob"])
        
        y -= 0.3*inch
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(0.5*inch, y, f"Requesting Provider: {patient_data['provider']}")
        
        y -= 0.15*inch
        canvas.drawString(0.5*inch, y, f"NPI: {patient_data['npi']}")
        
        y -= 0.15*inch
        canvas.drawString(0.5*inch, y, f"Requesting Practice: {patient_data['practice']}")
        
        # Specimen Information (right side)
        y = 9.5*inch
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(6*inch, y, "Specimen Outcome: NEGATIVE")
        
        y -= 0.2*inch
        canvas.drawString(6*inch, y, "Specimen Validity Outcome:")
        y -= 0.15*inch
        canvas.drawString(6*inch, y, "NORMAL")
        
        y = 9.3*inch
        canvas.setFont("Helvetica", 9)
        canvas.drawString(4*inch, y, f"Specimen ID: {patient_data['specimen_id']}")
        
        y -= 0.2*inch
        canvas.drawString(4*inch, y, f"Accession ID: {patient_data['accession_id']}")
        
        y -= 0.2*inch
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(4*inch, y, "Original Report (Final)")
        
        y -= 0.15*inch
        canvas.setFont("Helvetica", 8)
        canvas.drawString(4*inch, y, f"{patient_data['report_date']} Original (Final)")
        
        # Collection dates (right side)
        y = 8.6*inch
        canvas.drawString(6.5*inch, y, f"Collected: {patient_data['collected']}")
        
        y -= 0.15*inch
        canvas.drawString(6.5*inch, y, f"Received: {patient_data['received']}")
        
        y -= 0.15*inch
        canvas.drawString(6.5*inch, y, f"Tested: {patient_data['tested']}")
        
        y -= 0.15*inch
        canvas.drawString(6.5*inch, y, f"Completed: {patient_data['completed']}")
        
        # Consistent Results Section
        y -= 0.5*inch
        canvas.setFillColor(colors.black)
        canvas.rect(0.5*inch, y-0.15*inch, 7.5*inch, 0.2*inch, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(0.6*inch, y-0.1*inch, 
                         "CONSISTENT RESULTS- REPORTED MEDICATION DETECTED (PARENT DRUG AND/OR METABOLITE)")
        
        canvas.setFillColor(colors.black)
        y -= 0.4*inch
        # Table headers
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(0.6*inch, y, "REPORTED MEDICATION")
        canvas.drawString(2.5*inch, y, "ANTICIPATED")
        canvas.drawString(2.6*inch, y-0.1*inch, "POSITIVE(S)")
        canvas.drawString(3.5*inch, y, "TEST")
        canvas.drawString(3.5*inch, y-0.1*inch, "OUTCOME")
        canvas.drawString(4.3*inch, y, "TEST RESULT")
        canvas.drawString(4.3*inch, y-0.1*inch, "(ng/mL)")
        canvas.drawString(5.3*inch, y, "DETECTION WINDOW¹")
        canvas.drawString(6.5*inch, y, "COMMENTS")
        
        y -= 0.3*inch
        canvas.setFont("Helvetica", 8)
        canvas.drawString(0.6*inch, y, "NONE REPORTED")
        
        # Inconsistent Results Section
        y -= 0.5*inch
        canvas.setFillColor(colors.black)
        canvas.rect(0.5*inch, y-0.15*inch, 7.5*inch, 0.2*inch, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(0.6*inch, y-0.1*inch,
                         "INCONSISTENT RESULTS - REPORTED MEDICATION NOT DETECTED (NEITHER PARENT DRUG NOR METABOLITE)")
        
        canvas.setFillColor(colors.black)
        y -= 0.4*inch
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(0.6*inch, y, "REPORTED MEDICATION")
        canvas.drawString(2.5*inch, y, "ANTICIPATED")
        canvas.drawString(2.6*inch, y-0.1*inch, "POSITIVE(S)")
        canvas.drawString(3.5*inch, y, "TEST")
        canvas.drawString(3.5*inch, y-0.1*inch, "OUTCOME")
        canvas.drawString(5*inch, y, "DETECTION WINDOW¹")
        canvas.drawString(6.5*inch, y, "COMMENTS")
        
        y -= 0.3*inch
        canvas.setFont("Helvetica", 8)
        canvas.drawString(0.6*inch, y, "NONE REPORTED")
        
        # Inconsistent Results² Section
        y -= 0.5*inch
        canvas.setFillColor(colors.black)
        canvas.rect(0.5*inch, y-0.15*inch, 7.5*inch, 0.2*inch, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(0.6*inch, y-0.1*inch,
                         "INCONSISTENT RESULTS²- ANALYTE DETECTED BUT NO CORRESPONDING MEDICATION REPORTED")
        
        canvas.setFillColor(colors.black)
        y -= 0.4*inch
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(0.6*inch, y, "DETECTED ANALYTE")
        canvas.drawString(2.5*inch, y, "TEST")
        canvas.drawString(2.5*inch, y-0.1*inch, "OUTCOME")
        canvas.drawString(3.5*inch, y, "TEST RESULT")
        canvas.drawString(3.5*inch, y-0.1*inch, "(ng/mL)")
        canvas.drawString(5*inch, y, "DETECTION WINDOW¹")
        canvas.drawString(6.5*inch, y, "COMMENTS")
        
        y -= 0.3*inch
        canvas.setFont("Helvetica", 8)
        canvas.drawString(0.6*inch, y, "NONE")
        
        # Footnote
        y -= 0.3*inch
        canvas.setFont("Helvetica", 7)
        footnote = ("(1) The following may affect detection window: elimination half-life of the analyte, administered dose, "
                   "acute versus chronic drug use, drug interactions, sensitivity of the detection method, cutoff levels and")
        canvas.drawString(0.5*inch, y, footnote)
        y -= 0.12*inch
        footnote2 = ("physiological differences between patients. (2) If prescribed medications are not reported to the lab "
                    "on the test requisition form, any positive results will appear in the inconsistent results section. Please")
        canvas.drawString(0.5*inch, y, footnote2)
        y -= 0.12*inch
        canvas.drawString(0.5*inch, y, 
                         "call the Support Hotline if you would like to amend a test requisition to include medications not reported.")
        
        # Specimen Validity Results Section
        y -= 0.5*inch
        canvas.setFillColor(colors.black)
        canvas.rect(0.5*inch, y-0.15*inch, 3.5*inch, 0.2*inch, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(0.6*inch, y-0.1*inch, "SPECIMEN VALIDITY RESULTS")
        
        # Validity table
        canvas.setFillColor(colors.black)
        y -= 0.3*inch
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(0.6*inch, y, "TEST")
        canvas.drawString(0.6*inch, y-0.12*inch, "(MEASUREMENT UNIT)")
        canvas.drawString(1.8*inch, y, "TEST")
        canvas.drawString(1.8*inch, y-0.12*inch, "OUTCOME")
        canvas.drawString(2.5*inch, y, "MEASURED")
        canvas.drawString(2.5*inch, y-0.12*inch, "RESULT")
        canvas.drawString(3.2*inch, y, "REFERENCE")
        canvas.drawString(3.2*inch, y-0.12*inch, "RANGE")
        
        validity_tests = [
            ("CREATININE (mg/dL)", "Normal", "64.3", ">20 mg/dL"),
            ("OXIDANT (ug/mL)", "Normal", "0", "<200 ug/mL"),
            ("pH", "Normal", "6.1", "4.5 - 9.5"),
            ("SPECIFIC GRAVITY\n(NONE)", "Normal", "1.009", "1.003 - 1.035")
        ]
        
        y -= 0.25*inch
        canvas.setFont("Helvetica", 8)
        for test, outcome, result, range_val in validity_tests:
            canvas.drawString(0.6*inch, y, test)
            canvas.drawString(1.8*inch, y, outcome)
            canvas.drawString(2.5*inch, y, result)
            canvas.drawString(3.2*inch, y, range_val)
            y -= 0.2*inch
        
        # Other Reported Medications box (right side of validity)
        y_box_top = y + 0.8*inch
        canvas.setFillColor(colors.black)
        canvas.rect(4.2*inch, y_box_top-0.15*inch, 3.8*inch, 0.2*inch, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(4.3*inch, y_box_top-0.1*inch,
                         "OTHER REPORTED PRESCRIBED MEDICATIONS (NOT")
        y_box_top -= 0.15*inch
        canvas.drawString(4.3*inch, y_box_top-0.1*inch,
                         "TESTED BY LC-MS/MS OR NOT QUANTIFIED)")
        
        canvas.setFillColor(colors.black)
        y_box_top -= 0.3*inch
        canvas.setFont("Helvetica", 8)
        canvas.drawString(4.3*inch, y_box_top, "NONE")
        
        # Bottom disclaimer
        y -= 0.3*inch
        canvas.setFont("Helvetica", 6)
        disclaimer = ("The consistency section provides interpretive assistance based on available data, but may not cover all drug use "
                     "scenarios or clinical circumstances. In making treatment decisions, it should be used in the context")
        canvas.drawString(0.5*inch, y, disclaimer)
        y -= 0.1*inch
        disclaimer2 = ("of a clinical evaluation. Consultation is available through Support Hotline. The medication information reported here "
                      "and on the test requisition form has been provided by the requesting provider and has not been")
        canvas.drawString(0.5*inch, y, disclaimer2)
        y -= 0.1*inch
        canvas.drawString(0.5*inch, y,
                         "verified by the laboratory. The consistency section utilizes LC-MS/MS test results and does not include results for EIA, ELISA or Chemical assays.")
        
        canvas.restoreState()
    
    def _create_full_results_table(self, results):
        """Create the complete results table that will flow across pages"""
        # Track current category
        current_category = None
        table_data = []
        category_rows = []  # Track which rows are category headers
        
        # Add table header - use smaller style for headers
        header_style = ParagraphStyle(
            'header',
            parent=getSampleStyleSheet()['Normal'],
            fontSize=7,
            leading=8,
            alignment=TA_CENTER
        )
        header_row = [
            Paragraph("<b>TEST</b>", header_style),
            Paragraph("<b>TEST<br/>METHOD</b>", header_style),
            Paragraph("<b>TEST<br/>OUTCOME</b>", header_style),
            Paragraph("<b>MEASURED<br/>RESULTS<br/>(ng/mL)</b>", header_style),
            Paragraph("<b>CREATININE<br/>NORMALIZED<br/>RESULTS<br/>(ng/mg)</b>", header_style),
            Paragraph("<b>CUTOFF<br/>(ng/mL)</b>", header_style)
        ]
        table_data.append(header_row)
        
        # Add all results
        text_style = ParagraphStyle(
            'drugname',
            parent=getSampleStyleSheet()['Normal'],
            fontSize=7,
            leading=8
        )
        
        for result in results:
            # Check if we need a category header
            if result["category"] != current_category:
                current_category = result["category"]
                # Add category row
                category_row = [
                    current_category,  # Use plain text instead of Paragraph
                    "", "", "", "", ""
                ]
                table_data.append(category_row)
                category_rows.append(len(table_data) - 1)  # Track this row index
            
            # Add drug row - use Paragraph for drug name to allow wrapping
            drug_row = [
                Paragraph(result["drug"], text_style),
                result["method"],
                result["outcome"],
                result["measured"],
                result["creatinine"],
                str(result["cutoff"])
            ]
            table_data.append(drug_row)
        
        # Create table - wider TEST column to accommodate long names
        col_widths = [2.0*inch, 0.7*inch, 0.7*inch, 0.75*inch, 0.95*inch, 0.6*inch]
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        
        # Table styling
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),  # Center header text
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),   # Left-align body text
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('TOPPADDING', (0, 0), (-1, 0), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 3),
            ('TOPPADDING', (0, 1), (-1, -1), 3),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])
        
        # Style category rows
        for row_idx in category_rows:
            style.add('BACKGROUND', (0, row_idx), (-1, row_idx), colors.black)
            style.add('TEXTCOLOR', (0, row_idx), (-1, row_idx), colors.white)
            style.add('SPAN', (0, row_idx), (-1, row_idx))
            style.add('FONTNAME', (0, row_idx), (-1, row_idx), 'Helvetica-Bold')
            style.add('FONTSIZE', (0, row_idx), (-1, row_idx), 8)
        
        table.setStyle(style)
        return table
    
    def generate_pdf(self, filename, num_pages=None):
        """Generate a complete drug test PDF"""
        if num_pages is None:
            num_pages = random.randint(2, 4)
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Generate patient data
        patient_data = self._generate_patient_data()
        
        # Select drugs for this test
        # Adjust range based on desired number of pages
        if num_pages == 2:
            selected_drugs = self._select_drugs_for_test(20, 40)
        elif num_pages == 3:
            selected_drugs = self._select_drugs_for_test(40, 70)
        else:  # 4+ pages
            selected_drugs = self._select_drugs_for_test(70, 100)
        
        # Generate test results
        results = self._generate_test_results(selected_drugs)
        
        # Create PDF
        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=0.75*inch,
            bottomMargin=0.5*inch
        )
        
        story = []
        page_width, page_height = letter
        
        # Create custom canvas for header page
        class HeaderPageCanvas(canvas.Canvas):
            def __init__(self, *args, **kwargs):
                self.patient_data = kwargs.pop('patient_data', {})
                self.generator = kwargs.pop('generator', None)
                canvas.Canvas.__init__(self, *args, **kwargs)
                self._saved_page_states = []
                self.on_first_page = True
            
            def showPage(self):
                self._saved_page_states.append(dict(self.__dict__))
                self._startPage()
            
            def save(self):
                num_pages = len(self._saved_page_states) + 1
                for i, state in enumerate(self._saved_page_states):
                    self.__dict__.update(state)
                    if i == 0:
                        self.generator._create_header_page(self, None, self.patient_data)
                    self.draw_page_info(self.patient_data, i + 1, num_pages)
                    canvas.Canvas.showPage(self)
                
                # Last page
                self.draw_page_info(self.patient_data, num_pages, num_pages)
                canvas.Canvas.showPage(self)
                canvas.Canvas.save(self)
            
            def draw_page_info(self, patient_data, page_num, total_pages):
                """Draw header and footer on each page"""
                page_width, page_height = letter
                
                if page_num > 1:
                    # Header for subsequent pages
                    self.setFont("Helvetica-Bold", 10)
                    self.drawString(0.5*inch, page_height - 0.4*inch, "LABORATORY")
                    self.drawString(0.5*inch, page_height - 0.55*inch, "TESTING")
                    
                    self.setFont("Helvetica-Bold", 16)
                    self.drawString(3*inch, page_height - 0.45*inch, "DRUG TEST UDT")
                    self.setFont("Helvetica-Bold", 12)
                    self.drawString(3.4*inch, page_height - 0.6*inch, "Test Report")
                    self.setFont("Helvetica", 9)
                    self.drawString(3*inch, page_height - 0.75*inch, "LC-MS/MS Tabulated Results")
                    
                    self.setFont("Helvetica-Bold", 10)
                    self.drawString(6.5*inch, page_height - 0.45*inch, "Support Hotline")
                    self.setFont("Helvetica-Bold", 11)
                    self.drawString(6.5*inch, page_height - 0.6*inch, "800.123.4567")
                
                # Footer
                self.setFont("Helvetica", 7)
                footer_text = (f"Drug Testing Laboratory, LLC        "
                              f"123 Laboratory Way, Suite 200, Cityville, CA 90210 - FAX 555.123.4567        "
                              f"Lab Director UDT: Dr. John Anderson, MD, CLIA ID# 99D9999999")
                self.drawString(0.5*inch, 0.4*inch, footer_text)
                self.drawString(0.5*inch, 0.25*inch, 
                               f"Patient Name: {patient_data['name']}")
                self.drawString(4*inch, 0.25*inch,
                               f"Specimen ID: {patient_data['specimen_id']}")
                self.drawString(7*inch, 0.25*inch,
                               f"Page {page_num} of {total_pages}")
        
        # Build document with results tables
        # Add spacer for first page (header page content is drawn by canvas)
        story.append(Spacer(1, 7*inch))
        story.append(PageBreak())
        
        # Add patient info box and validity results on first results page
        info_style = ParagraphStyle(
            'info',
            parent=getSampleStyleSheet()['Normal'],
            fontSize=8,
            leading=10
        )
        
        info_data = [
            [Paragraph("<b>Original Report (Final)</b>", info_style)],
            [Paragraph(f"Specimen Outcome: <b>NEGATIVE</b>", info_style)],
            [Paragraph(f"Validity Outcome: <b>NORMAL</b>", info_style)],
            [Paragraph(f"Specimen Type: <b>Urine</b>", info_style)],
            [Paragraph(f"Specimen ID: <b>{patient_data['specimen_id']}</b>", info_style)],
            [Paragraph(f"Accession ID: <b>{patient_data['accession_id']}</b>", info_style)],
            [""],
            [Paragraph(f"<b>Patient Name: {patient_data['name']}</b>", info_style)],
            [""],
            [Paragraph(f"Patient SSN:", info_style)],
            [Paragraph(f"DOB: {patient_data['dob']}", info_style)],
            [""],
            [Paragraph(f"Requesting Provider: {patient_data['provider']}", info_style)],
            [Paragraph(f"NPI: {patient_data['npi']}", info_style)],
            [Paragraph(f"Requesting Practice: {patient_data['practice']}", info_style)],
        ]
        
        info_table = Table(info_data, colWidths=[3*inch])
        info_table.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
            ('RIGHTPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        
        # Validity results table (left side on first results page)
        validity_results = [
            ["TEST\n(MEASUREMENT UNIT)", "TEST\nOUTCOME", "MEASURED\nRESULT", "REFERENCE\nRANGE"],
            ["CREATININE (mg/dL)", "Normal", "64.3", ">20 mg/dL"],
            ["OXIDANT (ug/mL)", "Normal", "0", "<200 ug/mL"],
            ["pH", "Normal", "6.1", "4.5 - 9.5"],
            ["SPECIFIC GRAVITY\n(NONE)", "Normal", "1.009", "1.003 - 1.035"]
        ]
        
        validity_table = Table(validity_results, colWidths=[1.3*inch, 0.9*inch, 0.9*inch, 1*inch])
        validity_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        # Medications reported box
        meds_style = ParagraphStyle(
            'meds',
            parent=getSampleStyleSheet()['Normal'],
            fontSize=7,
            leading=9,
            alignment=TA_CENTER
        )
        meds_data = [
            [Paragraph("<b>OTHER REPORTED PRESCRIBED MEDICATIONS (NOT TESTED BY LC-MS/MS OR NOT QUANTIFIED)</b>", 
                      meds_style)],
            ["NONE"],
            [""],
            [Paragraph("(2) The medications reported here and on the test requisition form have not been<br/>"
                      "verified by the laboratory.", 
                      ParagraphStyle('small', fontSize=6, leading=8))]
        ]
        
        meds_table = Table(meds_data, colWidths=[4*inch])
        meds_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.black),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ]))
        
        # Add validity and meds as a combined table
        story.append(Spacer(1, 0.2*inch))
        combined_data = [[validity_table, info_table]]
        combined_table = Table(combined_data, colWidths=[4.1*inch, 3.4*inch])
        combined_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(combined_table)
        story.append(Spacer(1, 0.15*inch))
        story.append(meds_table)
        story.append(Spacer(1, 0.15*inch))
        
        # Add the complete results table (will flow across pages automatically)
        results_table = self._create_full_results_table(results)
        story.append(results_table)
        
        # Build PDF
        doc.build(story, canvasmaker=lambda *args, **kwargs: HeaderPageCanvas(
            *args, patient_data=patient_data, generator=self, **kwargs
        ))
        
        return filepath


def pdf_to_images(pdf_path, output_dir="pdf_previews"):
    """Convert PDF pages to images for visualization using PyMuPDF"""
    if not PYMUPDF_AVAILABLE:
        print("Warning: PyMuPDF not installed. Install with: pip install PyMuPDF Pillow")
        return []
    
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # Open the PDF
        pdf_document = fitz.open(pdf_path)
        image_paths = []
        
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        
        for page_num in range(len(pdf_document)):
            # Get the page
            page = pdf_document[page_num]
            
            # Render page to an image (matrix for scaling, 2.0 = 200 DPI approximately)
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            
            # Save as PNG
            output_path = os.path.join(output_dir, f"{base_name}_page_{page_num+1}.png")
            pix.save(output_path)
            image_paths.append(output_path)
            print(f"  Page {page_num+1} saved to: {output_path}")
        
        pdf_document.close()
        return image_paths
    except Exception as e:
        print(f"Error converting PDF to images: {e}")
        import traceback
        traceback.print_exc()
        return []


def main():
    """Generate multiple test PDFs"""
    generator = DrugTestPDFGenerator(output_dir="generated_pdfs")
    
    print("Generating drug test PDFs...")
    
    # Generate PDFs of varying lengths
    configurations = [
        ("test_2page_minimal.pdf", 2),
        ("test_2page_standard.pdf", 2),
        ("test_3page_medium.pdf", 3),
        ("test_3page_varied.pdf", 3),
        ("test_4page_comprehensive.pdf", 4),
        ("test_4page_full.pdf", 4),
    ]
    
    generated_files = []
    for filename, num_pages in configurations:
        filepath = generator.generate_pdf(filename, num_pages)
        print(f"Generated: {filepath}")
        generated_files.append(filepath)
    
    # Generate some random ones
    for i in range(4):
        filename = f"test_random_{i+1}.pdf"
        filepath = generator.generate_pdf(filename)
        print(f"Generated: {filepath}")
        generated_files.append(filepath)
    
    print(f"\nAll PDFs generated in '{generator.output_dir}' directory")
    print("\nThese PDFs feature:")
    print("- Realistic drug test report layouts")
    print("- Tables that span multiple pages with category headers")
    print("- Variable drug selection (not all tests include all drugs)")
    print("- 2-4 pages per document")
    print("- Proper page headers, footers, and specimen information")
    
    # Optionally convert first PDF to images for preview
    if PYMUPDF_AVAILABLE and generated_files:
        print("\n" + "="*60)
        print("Converting first PDF to images for preview...")
        print("="*60)
        pdf_to_images(generated_files[0])


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--preview":
        # Preview mode: convert existing PDFs to images
        import glob
        pdf_files = glob.glob("generated_pdfs/*.pdf")
        
        if not pdf_files:
            print("No PDFs found in generated_pdfs/")
        else:
            print(f"Converting {len(pdf_files)} PDFs to images...")
            for pdf_file in pdf_files:
                print(f"\n{pdf_file}:")
                pdf_to_images(pdf_file)
    else:
        main()

