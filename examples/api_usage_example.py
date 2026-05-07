"""
Example of using the Prompt Database via REST API
This demonstrates how to interact with the system programmatically
"""

import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"


def check_health():
    """Check if API is running"""
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        print("✓ API is healthy")
        print(f"  {response.json()}")
        return True
    else:
        print("✗ API is not responding")
        return False


def add_template():
    """Add a new template"""
    template_data = {
        "template_id": "api_test_001",
        "template_name": "API Test Invoice",
        "document_type": "Commercial Invoice",
        "sample_documents": [
            "COMMERCIAL INVOICE\nInvoice No: INV-001\nDate: 2024-01-01\nShipper: ABC Corp\nTotal: $1000",
            "COMMERCIAL INVOICE\nInvoice Number: CI-002\nDate: 2024-01-15\nExporter: ABC Corp\nAmount: $2000"
        ],
        "prompt_text": "Extract invoice number, date, shipper, and total amount from this commercial invoice.",
        "extraction_schema": {
            "invoice_number": "string",
            "date": "string",
            "shipper_name": "string",
            "total_amount": "number",
            "currency": "string"
        },
        "system_message": "You are an expert at extracting data from commercial invoices.",
        "version": "1.0",
        "description": "Test template added via API"
    }
    
    response = requests.post(f"{BASE_URL}/templates", json=template_data)
    
    if response.status_code == 201:
        print("✓ Template added successfully")
        print(f"  {response.json()}")
    else:
        print(f"✗ Failed to add template: {response.text}")


def list_templates():
    """List all templates"""
    response = requests.get(f"{BASE_URL}/templates")
    
    if response.status_code == 200:
        templates = response.json()
        print(f"\n✓ Found {len(templates)} templates:")
        for template in templates:
            print(f"  - {template['template_id']}: {template['template_name']}")
    else:
        print(f"✗ Failed to list templates: {response.text}")


def identify_template():
    """Identify template for a document"""
    test_document = """COMMERCIAL INVOICE
    
Invoice No: INV-999
Date: November 29, 2025

SHIPPER:
ABC Corp
123 Main St
New York, NY

CONSIGNEE:
XYZ Ltd
456 High St
London, UK

TOTAL AMOUNT: $5,000 USD
"""
    
    payload = {
        "document_text": test_document,
        "document_type": "Commercial Invoice"
    }
    
    response = requests.post(f"{BASE_URL}/identify", json=payload)
    
    if response.status_code == 200:
        result = response.json()
        print("\n✓ Template identified:")
        print(f"  Template ID: {result['template_id']}")
        print(f"  Confidence: {result['confidence']:.2%}")
        print(f"  Template Name: {result['template_name']}")
    else:
        print(f"✗ Failed to identify template: {response.text}")


def extract_from_document():
    """Full extraction pipeline"""
    test_document = """COMMERCIAL INVOICE
    
Invoice No: INV-999
Date: November 29, 2025

SHIPPER:
ABC Corp
123 Main St
New York, NY

CONSIGNEE:
XYZ Ltd
456 High St
London, UK

ITEMS:
1. Product A - Qty: 10 - Price: $100 - Total: $1,000
2. Product B - Qty: 5 - Price: $200 - Total: $1,000

TOTAL AMOUNT: $2,000 USD
Payment Terms: 30 Days Net
"""
    
    payload = {
        "document_text": test_document
    }
    
    response = requests.post(f"{BASE_URL}/extract", json=payload)
    
    if response.status_code == 200:
        result = response.json()
        print("\n✓ Extraction data ready:")
        print(f"  Template: {result['template_id']}")
        print(f"  Confidence: {result['confidence']:.2%}")
        print(f"  Processing Time: {result['processing_time_ms']:.2f}ms")
        print(f"\n  Prompt Preview:")
        print(f"  {result['prompt'][:150]}...")
        print(f"\n  Extraction Schema:")
        print(f"  {json.dumps(result['extraction_schema'], indent=2)}")
    else:
        print(f"✗ Failed to extract: {response.text}")


def get_template_stats():
    """Get template statistics"""
    template_id = "api_test_001"
    
    response = requests.get(f"{BASE_URL}/templates/{template_id}/stats")
    
    if response.status_code == 200:
        stats = response.json()
        print(f"\n✓ Statistics for {template_id}:")
        print(f"  Total Uses: {stats['usage_stats']['total_uses']}")
        print(f"  Avg Confidence: {stats['usage_stats']['avg_confidence']:.2%}")
    else:
        print(f"✗ Failed to get stats: {response.text}")


def main():
    """Run all API examples"""
    print("=" * 60)
    print("Prompt Database - API Usage Example")
    print("=" * 60)
    print("\nMake sure the API is running:")
    print("  python cli.py api")
    print("\n" + "=" * 60 + "\n")
    
    # Check health
    if not check_health():
        print("\n⚠️  Please start the API first: python cli.py api")
        return
    
    print("\n" + "-" * 60)
    print("1. Adding a template via API")
    print("-" * 60)
    add_template()
    
    print("\n" + "-" * 60)
    print("2. Listing all templates")
    print("-" * 60)
    list_templates()
    
    print("\n" + "-" * 60)
    print("3. Identifying template for a document")
    print("-" * 60)
    identify_template()
    
    print("\n" + "-" * 60)
    print("4. Full extraction pipeline")
    print("-" * 60)
    extract_from_document()
    
    print("\n" + "-" * 60)
    print("5. Getting template statistics")
    print("-" * 60)
    get_template_stats()
    
    print("\n" + "=" * 60)
    print("✓ All API examples completed successfully!")
    print("=" * 60)
    print("\nAPI Documentation: http://localhost:8000/docs")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n⚠️  Error: Could not connect to API")
        print("Please start the API first: python cli.py api")


