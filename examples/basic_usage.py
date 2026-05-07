"""
Basic usage example for the Prompt Database system

This script demonstrates:
1. Initializing the database
2. Adding templates with sample documents
3. Identifying templates from new documents
4. Retrieving prompts for extraction
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.prompt_database import PromptDatabase
from src.utils import create_sample_document
from loguru import logger


def main():
    """Basic usage demonstration"""
    
    logger.info("=" * 60)
    logger.info("Prompt Database - Basic Usage Example")
    logger.info("=" * 60)
    
    # Initialize the database
    logger.info("\n1. Initializing Prompt Database...")
    db = PromptDatabase()
    
    # Add Commercial Invoice Template A
    logger.info("\n2. Adding Commercial Invoice Template A...")
    db.add_template(
        template_id="comm_inv_001",
        template_name="Commercial Invoice - Standard Format A",
        document_type="Commercial Invoice",
        sample_documents=[
            """COMMERCIAL INVOICE

Invoice No: INV-2024-001
Date: 2024-01-15

SHIPPER/EXPORTER:
ABC Trading Company
123 Export Street
New York, NY 10001, USA

CONSIGNEE/IMPORTER:
XYZ Corporation Ltd
456 Import Avenue
London, UK W1A 1AA

DESCRIPTION OF GOODS:
1. Electronic Components - Model A123 - Qty: 100 - Unit Price: $10.00 - Total: $1,000.00
2. Circuit Boards - Model B456 - Qty: 50 - Unit Price: $30.00 - Total: $1,500.00

TOTAL AMOUNT: $2,500.00 USD

Payment Terms: 30 Days Net
Shipping Terms: FOB New York
""",
            """COMMERCIAL INVOICE

Invoice Number: CI-2024-045
Invoice Date: 2024-02-20

From: ABC Trading Company, USA
To: XYZ Corporation Ltd, UK

Items:
- Product Code: EC-001, Description: Electronic Components, Quantity: 200, Price: $2000
- Product Code: CB-002, Description: Circuit Boards, Quantity: 100, Price: $3000

Total Value: $5,000.00 USD
Payment: Letter of Credit
Incoterms: CIF London
""",
            """COMMERCIAL INVOICE
INV-2024-089 | Date: March 15, 2024

SHIPPER: ABC Trading Company, New York, USA
CONSIGNEE: XYZ Corporation Ltd, London, UK

MERCHANDISE:
Electronic Components (HS Code: 8542.31) - $3,500
Circuit Boards (HS Code: 8534.00) - $4,200

INVOICE TOTAL: $7,700.00 USD
Terms: 45 Days Net, FOB Origin
"""
        ],
        prompt_text="""You are a document extraction expert. Extract the following information from this commercial invoice:

1. Invoice Number/ID
2. Invoice Date
3. Shipper/Exporter Name and Address
4. Consignee/Importer Name and Address
5. List of items/goods with:
   - Description
   - Quantity
   - Unit Price
   - Total Price
6. Total Invoice Amount
7. Currency
8. Payment Terms
9. Shipping Terms/Incoterms

Return the extracted data in a structured JSON format that matches the provided schema. If a field is not found in the document, set its value to null.""",
        extraction_schema={
            "invoice_number": "string",
            "invoice_date": "string (YYYY-MM-DD format)",
            "shipper": {
                "name": "string",
                "address": "string"
            },
            "consignee": {
                "name": "string",
                "address": "string"
            },
            "items": [
                {
                    "description": "string",
                    "quantity": "number",
                    "unit_price": "number",
                    "total_price": "number"
                }
            ],
            "total_amount": "number",
            "currency": "string (ISO code)",
            "payment_terms": "string",
            "shipping_terms": "string"
        },
        system_message="You are an expert in extracting structured data from commercial invoices. Be precise and accurate.",
        version="1.0",
        description="Standard commercial invoice format used by US exporters"
    )
    
    # Add Commercial Invoice Template B (different format)
    logger.info("\n3. Adding Commercial Invoice Template B...")
    db.add_template(
        template_id="comm_inv_002",
        template_name="Commercial Invoice - European Format",
        document_type="Commercial Invoice",
        sample_documents=[
            """RECHNUNG / COMMERCIAL INVOICE

Rechnungsnummer: DE-2024-001
Datum: 15.01.2024

VERKÄUFER:
Deutsche Export GmbH
Hauptstraße 100
10115 Berlin, Germany

KÄUFER:
International Imports Ltd
High Street 50
London W1A 1AA, UK

WAREN:
Pos. 1: Maschinen Teile A100 - Menge: 50 Stk - Preis: €200.00 - Gesamt: €10,000.00
Pos. 2: Werkzeuge Set B200 - Menge: 25 Stk - Preis: €150.00 - Gesamt: €3,750.00

GESAMTBETRAG: €13,750.00 EUR
MwSt: 0% (Export)

Zahlungsbedingungen: 30 Tage netto
Lieferbedingungen: FCA Berlin
""",
            """FACTURA COMERCIAL

No. Factura: ES-2024-125
Fecha: 20/02/2024

EXPORTADOR:
Deutsche Export GmbH, Berlin, Deutschland

IMPORTADOR:
International Imports Ltd, London, UK

DESCRIPCIÓN:
1. Maquinaria Industrial - Cantidad: 10 - €5,000
2. Herramientas - Cantidad: 30 - €4,500

TOTAL: €9,500.00 EUR
Pago: Transferencia Bancaria
Entrega: Ex Works Berlin
"""
        ],
        prompt_text="""Extract structured information from this European-format commercial invoice. The invoice may be in German, Spanish, or English. Extract:

1. Invoice Number
2. Date
3. Seller/Exporter information
4. Buyer/Importer information
5. Line items with descriptions, quantities, and prices
6. Total amount and currency
7. VAT/Tax information
8. Payment terms
9. Delivery terms

Format the output as JSON matching the schema. Handle multilingual content appropriately.""",
        extraction_schema={
            "invoice_number": "string",
            "date": "string",
            "seller": {
                "name": "string",
                "address": "string",
                "country": "string"
            },
            "buyer": {
                "name": "string",
                "address": "string",
                "country": "string"
            },
            "items": [
                {
                    "position": "number",
                    "description": "string",
                    "quantity": "number",
                    "unit_price": "number",
                    "total": "number"
                }
            ],
            "total_amount": "number",
            "currency": "string",
            "vat_rate": "string",
            "payment_terms": "string",
            "delivery_terms": "string"
        },
        system_message="You are an expert in extracting data from European commercial invoices. Handle multilingual content.",
        version="1.0",
        description="European-style invoices, may include German, Spanish, or other EU languages"
    )
    
    # Add Packing List Template
    logger.info("\n4. Adding Packing List Template...")
    db.add_template(
        template_id="packing_list_001",
        template_name="Packing List - Standard Format",
        document_type="Packing List",
        sample_documents=[
            """PACKING LIST

Packing List No: PL-2024-001
Date: January 15, 2024

SHIPPER: ABC Trading Company
CONSIGNEE: XYZ Corporation Ltd

Invoice Reference: INV-2024-001

PACKAGE DETAILS:
Carton 1: Weight: 25 kg, Dimensions: 50x40x30 cm
Contents: Electronic Components (100 pcs)

Carton 2: Weight: 30 kg, Dimensions: 60x50x40 cm
Contents: Circuit Boards (50 pcs)

TOTAL PACKAGES: 2 Cartons
TOTAL WEIGHT: 55 kg
TOTAL VOLUME: 0.18 CBM
""",
            """PACKING LIST
PL#: 2024-PL-045 | Date: 02/20/2024

Shipper: ABC Trading Company, USA
Consignee: XYZ Corp, UK
Related Invoice: CI-2024-045

Package Summary:
- Box 1: 40kg, 80x60x50cm, Contents: Electronic Parts (200 units)
- Box 2: 45kg, 80x60x50cm, Contents: Circuit Boards (100 units)
- Box 3: 35kg, 70x50x40cm, Contents: Accessories & Cables

Total: 3 boxes, 120kg, 0.38m³
"""
        ],
        prompt_text="""Extract packing information from this packing list:

1. Packing List Number
2. Date
3. Shipper name
4. Consignee name
5. Related Invoice Number (if mentioned)
6. Package details for each package:
   - Package number/identifier
   - Weight
   - Dimensions
   - Contents/Description
7. Summary totals:
   - Total number of packages
   - Total weight
   - Total volume

Return as structured JSON.""",
        extraction_schema={
            "packing_list_number": "string",
            "date": "string",
            "shipper_name": "string",
            "consignee_name": "string",
            "related_invoice": "string",
            "packages": [
                {
                    "package_id": "string",
                    "weight": "string",
                    "dimensions": "string",
                    "contents": "string"
                }
            ],
            "totals": {
                "total_packages": "number",
                "total_weight": "string",
                "total_volume": "string"
            }
        },
        system_message="You are an expert in extracting data from packing lists.",
        version="1.0",
        description="Standard packing list format for international shipments"
    )
    
    # List all templates
    logger.info("\n5. Listing all templates in database...")
    templates = db.list_templates()
    logger.info(f"Found {len(templates)} templates:")
    for template in templates:
        logger.info(f"  - {template['template_id']}: {template['template_name']} ({template['document_type']})")
    
    # Test 1: Identify a US-style commercial invoice
    logger.info("\n" + "=" * 60)
    logger.info("TEST 1: Identifying a new US-style Commercial Invoice")
    logger.info("=" * 60)
    
    test_doc_1 = """COMMERCIAL INVOICE

Invoice No: INV-2024-999
Date: November 29, 2025

SHIPPER/EXPORTER:
ABC Trading Company
123 Export Street
New York, NY 10001, USA

CONSIGNEE/IMPORTER:
Global Imports Inc
789 Business Blvd
Toronto, ON M5H 2N2, Canada

DESCRIPTION OF GOODS:
1. Laptop Computers - Model LP-2024 - Qty: 25 - Unit Price: $800.00 - Total: $20,000.00
2. Wireless Mice - Model WM-100 - Qty: 50 - Unit Price: $25.00 - Total: $1,250.00

TOTAL AMOUNT: $21,250.00 USD

Payment Terms: 60 Days Net
Shipping Terms: FOB New York
"""
    
    result_1 = db.extract_from_document(test_doc_1, document_type="Commercial Invoice")
    
    logger.info(f"\n📊 Results:")
    logger.info(f"  Template ID: {result_1['template_id']}")
    logger.info(f"  Confidence: {result_1['confidence']:.2%}")
    logger.info(f"  Version: {result_1['version']}")
    logger.info(f"  Processing Time: {result_1['processing_time_ms']:.2f}ms")
    logger.info(f"\n  Prompt Preview: {result_1['prompt'][:150]}...")
    
    # Test 2: Identify a European-style invoice
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: Identifying a European-style Commercial Invoice")
    logger.info("=" * 60)
    
    test_doc_2 = """RECHNUNG / COMMERCIAL INVOICE

Rechnungsnummer: DE-2024-555
Datum: 29.11.2025

VERKÄUFER:
Deutsche Export GmbH
Hauptstraße 100
10115 Berlin, Germany

KÄUFER:
Nordic Trading AS
Storgata 25
0184 Oslo, Norway

WAREN:
Pos. 1: Industriemaschinen Typ X500 - Menge: 5 Stk - Preis: €8,000.00 - Gesamt: €40,000.00
Pos. 2: Ersatzteile Set - Menge: 10 Stk - Preis: €500.00 - Gesamt: €5,000.00

GESAMTBETRAG: €45,000.00 EUR
MwSt: 0% (Export außerhalb EU)

Zahlungsbedingungen: 45 Tage netto
Lieferbedingungen: DDP Oslo
"""
    
    result_2 = db.extract_from_document(test_doc_2, document_type="Commercial Invoice")
    
    logger.info(f"\n📊 Results:")
    logger.info(f"  Template ID: {result_2['template_id']}")
    logger.info(f"  Confidence: {result_2['confidence']:.2%}")
    logger.info(f"  Version: {result_2['version']}")
    logger.info(f"  Alternatives: {[c['template_id'] for c in result_2['candidates'][1:]]}")
    
    # Test 3: Identify a packing list
    logger.info("\n" + "=" * 60)
    logger.info("TEST 3: Identifying a Packing List")
    logger.info("=" * 60)
    
    test_doc_3 = """PACKING LIST

Packing List No: PL-2024-777
Date: November 29, 2025

SHIPPER: Tech Exports LLC
CONSIGNEE: Electronics Retail Corp

Invoice Reference: INV-2024-999

PACKAGE DETAILS:
Box 1: Weight: 35 kg, Dimensions: 60x50x40 cm
Contents: Laptop Computers (25 units)

Box 2: Weight: 8 kg, Dimensions: 40x30x20 cm
Contents: Wireless Mice (50 units)

TOTAL PACKAGES: 2 Boxes
TOTAL WEIGHT: 43 kg
TOTAL VOLUME: 0.144 CBM
"""
    
    result_3 = db.extract_from_document(test_doc_3)
    
    logger.info(f"\n📊 Results:")
    logger.info(f"  Template ID: {result_3['template_id']}")
    logger.info(f"  Confidence: {result_3['confidence']:.2%}")
    logger.info(f"  Document Type: {result_3['candidates'][0]['document_type']}")
    
    # Show statistics
    logger.info("\n" + "=" * 60)
    logger.info("TEMPLATE STATISTICS")
    logger.info("=" * 60)
    
    for template in templates:
        stats = db.get_template_stats(template['template_id'])
        logger.info(f"\n{template['template_id']}:")
        logger.info(f"  Total Uses: {stats['usage_stats']['total_uses']}")
        logger.info(f"  Avg Confidence: {stats['usage_stats']['avg_confidence']:.2%}")
    
    logger.info("\n" + "=" * 60)
    logger.info("✓ Example completed successfully!")
    logger.info("=" * 60)
    
    # Close database connection
    db.close()


if __name__ == "__main__":
    main()


