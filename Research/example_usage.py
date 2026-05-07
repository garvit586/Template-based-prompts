"""
Example usage of the Prompt Database System

This script demonstrates how to use the PromptDatabase class
to store templates and process documents.
"""

from prompt_database import PromptDatabase
import os


def main():
    print("="*60)
    print("PROMPT DATABASE SYSTEM - EXAMPLE USAGE")
    print("="*60)
    print()
    
    # Initialize the database
    print("[Step 1] Initializing Prompt Database...")
    db = PromptDatabase(
        chroma_path="./chroma_db",
        mongo_uri="mongodb://localhost:27017/",
        model_dir="./models/clip-vit-base-patch32"  # Models stored locally
    )
    print()
    
    # Example 1: Store templates (uncomment when you have template images)
    print("[Step 2] Storing Templates...")
    print("Note: Uncomment the code below and provide your template images\n")
    
    """
    # Store Commercial Invoice Template
    db.store_template(
        template_id="commercial_invoice_a",
        template_name="Commercial Invoice - Format A",
        document_type="commercial_invoice",
        template_image_path="sample_templates/invoice_a.jpg",
        extraction_prompt=\"\"\"
        Extract the following from this Commercial Invoice:
        1. Invoice Number: Top-right corner
        2. Invoice Date: Below invoice number
        3. Seller Company Name: Top-left
        4. Buyer Company Name: After "Bill To:"
        5. Line Items: From table (Description, Quantity, Price, Total)
        6. Total Amount: Bottom-right
        
        Return as structured JSON.
        \"\"\",
        metadata={"version": "1.0", "language": "en"}
    )
    
    # Store Packing List Template
    db.store_template(
        template_id="packing_list_b",
        template_name="Packing List - Format B",
        document_type="packing_list",
        template_image_path="sample_templates/packing_list_b.jpg",
        extraction_prompt=\"\"\"
        Extract the following from this Packing List:
        1. Packing List Number: Top-center
        2. Date: Next to PL number
        3. Shipper: Top-left box
        4. Consignee: Top-right box
        5. Package Details: From table (Carton #, Description, Qty, Weight)
        6. Total Cartons: Bottom section
        
        Return as structured JSON.
        \"\"\",
        metadata={"version": "1.0"}
    )
    
    # Store Bill of Lading Template
    db.store_template(
        template_id="bill_of_lading_c",
        template_name="Bill of Lading - Standard",
        document_type="bill_of_lading",
        template_image_path="sample_templates/bl_c.jpg",
        extraction_prompt=\"\"\"
        Extract the following from this Bill of Lading:
        1. B/L Number: Top-right
        2. Vessel Name: Voyage details section
        3. Port of Loading: Left column
        4. Port of Discharge: Right column
        5. Shipper: Left box after header
        6. Consignee: Right box
        7. Cargo Details: From table (Container #, Packages, Description, Weight)
        
        Return as structured JSON.
        \"\"\",
        metadata={"version": "1.0", "international": True}
    )
    """
    
    # Example 2: List all stored templates
    print("[Step 3] Listing Stored Templates...")
    templates = db.list_templates()
    
    if templates:
        print(f"\nFound {len(templates)} templates:")
        for idx, template in enumerate(templates, 1):
            print(f"\n{idx}. {template['template_name']}")
            print(f"   ID: {template['template_id']}")
            print(f"   Type: {template['document_type']}")
    else:
        print("No templates stored yet. Add your templates first!")
    print()
    
    # Example 3: Process a new document (uncomment when you have test documents)
    print("[Step 4] Processing New Documents...")
    print("Note: Uncomment the code below and provide your test document\n")
    
    """
    test_document = "sample_documents/test_invoice.jpg"
    
    if os.path.exists(test_document):
        print(f"Processing: {test_document}")
        
        result = db.extract_from_document(
            document_image_path=test_document,
            top_k=3,
            similarity_threshold=0.7
        )
        
        print("\n" + "="*60)
        print("RESULT:")
        print("="*60)
        
        if result['status'] == 'success':
            print(f"✅ Match found!")
            print(f"\nTemplate: {result['matched_template']['template_name']}")
            print(f"Document Type: {result['matched_template']['document_type']}")
            print(f"Similarity: {result['matched_template']['similarity_score']:.2%}")
            
            print("\n" + "-"*60)
            print("EXTRACTION PROMPT:")
            print("-"*60)
            print(result['extraction_prompt'])
            print("-"*60)
            
            print("\n💡 You can now use this prompt with your LLM:")
            print("   - OpenAI GPT-4 Vision")
            print("   - Anthropic Claude")
            print("   - Google Gemini")
            print("   - Any vision-capable LLM")
            
        elif result['status'] == 'no_match':
            print(f"❌ No matching template found")
            print(f"Message: {result['message']}")
            print("\nSuggestions:")
            print("- Lower the similarity_threshold")
            print("- Add more templates")
            print("- Ensure document quality is good")
            
        else:
            print(f"❌ Error: {result.get('message', 'Unknown error')}")
    else:
        print(f"Test document not found: {test_document}")
    """
    
    # Example 4: Update a prompt (if needed)
    print("[Step 5] Updating Prompts (optional)...")
    print("Note: Use db.update_prompt() to refine prompts\n")
    
    """
    db.update_prompt(
        template_id="commercial_invoice_a",
        new_prompt=\"\"\"
        UPDATED PROMPT:
        Extract invoice data with improved accuracy...
        \"\"\"
    )
    """
    
    # Example 5: Export templates for backup
    print("[Step 6] Exporting Templates...")
    print("Note: Uncomment to export all templates to JSON\n")
    
    """
    db.export_templates("templates_backup.json")
    """
    
    print("="*60)
    print("EXAMPLE COMPLETE!")
    print("="*60)
    print("\nNext Steps:")
    print("1. Add your template images to 'sample_templates/' folder")
    print("2. Uncomment the template storage code above")
    print("3. Add test documents to 'sample_documents/' folder")
    print("4. Uncomment the processing code above")
    print("5. Run this script: python example_usage.py")
    print()
    print("Or use the Jupyter notebook for interactive testing:")
    print("jupyter notebook template_prompt_database.ipynb")
    print()


if __name__ == "__main__":
    main()


