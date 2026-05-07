# Quick Start Guide

Get up and running with the Prompt Database in 5 minutes!

## Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt
```

That's it! The system will automatically create the necessary database files on first run.

## Option 1: Run the Example (Recommended)

The fastest way to understand the system:

```bash
python examples/basic_usage.py
```

This will:
- ✅ Create 3 sample templates (Commercial Invoices x2, Packing List x1)
- ✅ Demonstrate template identification on new documents
- ✅ Show confidence scores and matching results
- ✅ Display statistics

**Expected Output:**
```
Prompt Database - Basic Usage Example
1. Initializing Prompt Database...
2. Adding Commercial Invoice Template A...
   ✓ Template 'comm_inv_001' added successfully
   - 3 samples embedded in vector DB
   - Prompt stored in SQL DB
...
TEST 1: Identifying a new US-style Commercial Invoice
📋 Template Identified: comm_inv_001 (confidence: 92.45%)
...
```

## Option 2: Interactive API

Start the REST API server:

```bash
python cli.py api
```

Then open http://localhost:8000/docs for interactive API documentation.

### Try it out:

**1. Add a template:**

```bash
curl -X POST "http://localhost:8000/templates" \
  -H "Content-Type: application/json" \
  -d @templates/commercial_invoice_example.json
```

**2. Identify a document:**

```bash
curl -X POST "http://localhost:8000/identify" \
  -H "Content-Type: application/json" \
  -d '{
    "document_text": "COMMERCIAL INVOICE\nInvoice No: INV-001\n..."
  }'
```

**3. Full extraction pipeline:**

```bash
curl -X POST "http://localhost:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "document_text": "COMMERCIAL INVOICE\nInvoice No: INV-001\n..."
  }'
```

## Option 3: Python Code

Create a file `my_test.py`:

```python
from src.prompt_database import PromptDatabase

# Initialize
db = PromptDatabase()

# Add a template
db.add_template(
    template_id="test_template_001",
    template_name="Test Template",
    document_type="Test Document",
    sample_documents=[
        "This is a test document with invoice INV-001 dated 2024-01-01",
        "Test document INV-002 from January 15, 2024",
    ],
    prompt_text="Extract the invoice number and date from this document.",
    extraction_schema={
        "invoice_number": "string",
        "date": "string"
    }
)

# Process a new document
result = db.extract_from_document(
    "This is a test document with invoice INV-999 dated 2024-11-29"
)

print(f"Template: {result['template_id']}")
print(f"Confidence: {result['confidence']:.2%}")
print(f"Prompt: {result['prompt']}")
```

Run it:

```bash
python my_test.py
```

## Option 4: Command Line

```bash
# Add a template from JSON
python cli.py add templates/commercial_invoice_example.json

# Create a test document file
echo "COMMERCIAL INVOICE
Invoice No: TEST-001
Date: 2024-11-29
Shipper: ABC Company
Consignee: XYZ Corp
Total: $1000 USD" > test_doc.txt

# Identify the template
python cli.py identify test_doc.txt

# Full extraction
python cli.py extract test_doc.txt --output result.json
```

## Understanding the Output

When you run extraction, you'll get:

```python
{
  "template_id": "comm_inv_001",           # Which template matched
  "confidence": 0.92,                       # How confident (0-1)
  "prompt": "Extract the following...",    # The prompt to use with LLM
  "system_message": "You are an expert...", # System message for LLM
  "extraction_schema": {                    # Expected output format
    "invoice_number": "string",
    "date": "string",
    ...
  },
  "version": "1.0",                         # Prompt version
  "candidates": [...]                       # Alternative matches
}
```

## Next Steps

### 1. Add Your Own Templates

Create a JSON file (see `templates/commercial_invoice_example.json` for format):

```json
{
  "template_id": "your_template_id",
  "template_name": "Your Template Name",
  "document_type": "Your Document Type",
  "sample_documents": [
    "Sample document 1...",
    "Sample document 2...",
    "Sample document 3..."
  ],
  "prompt_text": "Your extraction prompt...",
  "extraction_schema": {
    "field1": "type",
    "field2": "type"
  }
}
```

Add it:

```bash
python cli.py add your_template.json
```

### 2. Integrate with Your LLM

```python
import openai
from src.prompt_database import PromptDatabase

# Get extraction info
db = PromptDatabase()
result = db.extract_from_document(your_document_text)

# Use with OpenAI
response = openai.ChatCompletion.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": result['system_message']},
        {"role": "user", "content": f"{result['prompt']}\n\nDocument:\n{your_document_text}"}
    ]
)

extracted_data = response.choices[0].message.content
```

### 3. Monitor Performance

```bash
# View statistics
python cli.py stats your_template_id

# List all templates
python cli.py list
```

## Tips for Success

1. **Provide 3-5 sample documents per template** for best matching
2. **Include variations** of the same template type in samples
3. **Start with distinct templates** before adding similar ones
4. **Check confidence scores** - above 85% is excellent
5. **Use document type filters** when you know the category

## Common Issues

**Issue**: Low confidence scores
- **Solution**: Add more diverse samples for that template

**Issue**: Wrong template identified
- **Solution**: Check if templates are too similar, add distinguishing samples

**Issue**: "No matching template found"
- **Solution**: Add a template for that document type first

## Configuration

Edit `config.yaml` to customize:

```yaml
embedding:
  model_name: "all-MiniLM-L6-v2"  # Fast (default)
  # or "all-mpnet-base-v2"        # Better quality

matching:
  min_confidence: 0.70              # Adjust threshold
  top_k: 3                          # Number of candidates
```

## Getting Help

- **Examples**: Check `examples/basic_usage.py`
- **API Docs**: http://localhost:8000/docs (when API is running)
- **Full README**: See `README.md`
- **Deployment**: See `DEPLOYMENT.md`

## What's Next?

- ✅ Run the example to see it in action
- ✅ Add your own templates
- ✅ Integrate with your LLM
- ✅ Deploy to production (see DEPLOYMENT.md)

---

**You're ready to go!** 🚀

Need help? Read the full documentation in `README.md`.


