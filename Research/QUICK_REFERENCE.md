# Quick Reference Guide

## Installation

```bash
pip install -r requirements.txt
```

Optional: Install and start MongoDB
```bash
# Windows: Download from mongodb.com and start service
# Linux/Mac:
brew install mongodb-community  # Mac
sudo apt install mongodb        # Ubuntu

# Start MongoDB
mongod --dbpath ./mongodb_data
```

## Basic Usage (Jupyter Notebook)

### 1. Initialize

```python
# Run cells 1-8 in the notebook
# This loads models and connects to databases
```

### 2. Store a Template

```python
store_template_with_prompt(
    template_id="invoice_a",
    template_name="Commercial Invoice - Type A",
    document_type="commercial_invoice",
    template_image_path="sample_templates/invoice_a.jpg",
    extraction_prompt="""
    Extract from this invoice:
    - Invoice Number: top-right corner
    - Date: below invoice number
    - Line items: from the table
    Format as JSON.
    """,
    metadata={"version": "1.0"}
)
```

### 3. Process a Document

```python
result = extract_data_from_document(
    document_image_path="sample_documents/new_doc.jpg",
    top_k=3,
    similarity_threshold=0.7
)

if result['status'] == 'success':
    prompt = result['extraction_prompt']
    # Use with your LLM
```

## Basic Usage (Python Module)

```python
from prompt_database import PromptDatabase

# Initialize
db = PromptDatabase()

# Store template
db.store_template(
    template_id="invoice_a",
    template_name="Invoice Type A",
    document_type="commercial_invoice",
    template_image_path="templates/invoice_a.jpg",
    extraction_prompt="Extract invoice data...",
    metadata={"version": "1.0"}
)

# Process document
result = db.extract_from_document("documents/new_invoice.jpg")

if result['status'] == 'success':
    print(f"Match: {result['matched_template']['template_name']}")
    prompt = result['extraction_prompt']
    # Use prompt with your LLM
```

## Common Operations

### List All Templates
```python
templates = list_all_templates()  # Notebook
templates = db.list_templates()    # Module
```

### Update a Prompt
```python
update_template_prompt("invoice_a", "NEW PROMPT...")  # Notebook
db.update_prompt("invoice_a", "NEW PROMPT...")        # Module
```

### Delete a Template
```python
delete_template("invoice_a")  # Notebook
db.delete_template("invoice_a")  # Module
```

### Export Templates
```python
export_templates_to_json("backup.json")  # Notebook
db.export_templates("backup.json")       # Module
```

### Batch Processing
```python
results = batch_process_documents("documents/")  # Notebook
# For module, loop through files manually
```

## Integration with LLMs

### OpenAI GPT-4 Vision

```python
from openai import OpenAI
import base64

# Get prompt from database
result = db.extract_from_document("document.jpg")
prompt = result['extraction_prompt']

# Encode image
with open("document.jpg", "rb") as f:
    image_base64 = base64.b64encode(f.read()).decode()

# Call OpenAI
client = OpenAI(api_key="your-key")
response = client.chat.completions.create(
    model="gpt-4-vision-preview",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}}
        ]
    }],
    max_tokens=1000
)

extracted_data = response.choices[0].message.content
```

### Anthropic Claude

```python
import anthropic
import base64

# Get prompt
result = db.extract_from_document("document.jpg")
prompt = result['extraction_prompt']

# Encode image
with open("document.jpg", "rb") as f:
    image_data = base64.standard_b64encode(f.read()).decode()

# Call Claude
client = anthropic.Anthropic(api_key="your-key")
message = client.messages.create(
    model="claude-3-opus-20240229",
    max_tokens=1024,
    messages=[{
        "role": "user",
        "content": [
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/jpeg",
                    "data": image_data,
                },
            },
            {"type": "text", "text": prompt}
        ],
    }]
)

extracted_data = message.content[0].text
```

## Troubleshooting

### "No matching template found"
- Lower `similarity_threshold` (try 0.6 or 0.5)
- Add more template examples
- Check image quality

### MongoDB connection failed
- System uses in-memory fallback automatically
- For persistence, install and start MongoDB
- Check MongoDB is running: `mongod --version`

### CUDA out of memory
- System automatically uses CPU
- Close other GPU applications
- Restart Python kernel

### Slow embedding generation
- First run downloads CLIP model (~350MB)
- Use GPU if available (much faster)
- Consider caching embeddings

## File Structure

```
.
├── template_prompt_database.ipynb  # Main notebook (USE THIS)
├── prompt_database.py              # Python module (optional)
├── example_usage.py                # Example script
├── requirements.txt                # Dependencies
├── README.md                       # Full documentation
├── QUICK_REFERENCE.md              # This file
├── .gitignore                      # Git ignore rules
│
├── models/                         # CLIP model (auto-downloaded, ~350MB)
│   └── clip-vit-base-patch32/
│
├── sample_templates/               # Your template images
│   ├── invoice_a.jpg
│   ├── packing_list_b.jpg
│   └── bl_c.jpg
│
├── sample_documents/               # Test documents
│   └── test_invoice.jpg
│
└── chroma_db/                      # Auto-created database
```

## Common Parameters

### `similarity_threshold`
- **0.9+**: Very strict matching (same template only)
- **0.7-0.9**: Recommended (similar templates)
- **0.5-0.7**: Lenient (same document type)
- **<0.5**: Too permissive (may match wrong templates)

### `top_k`
- **1**: Return only best match (recommended)
- **3**: Return top 3 matches (for comparison)
- **5+**: Return multiple matches (debugging)

## Tips

1. **Template Images**: Use clear, complete document images
2. **Naming**: Use descriptive template_ids and names
3. **Prompts**: Be specific about field locations
4. **Testing**: Start with 2-3 templates and test thoroughly
5. **Refinement**: Update prompts based on LLM performance
6. **Backup**: Export templates regularly

## Performance

- **Embedding Generation**: 1-2 seconds per image (CPU), 0.1s (GPU)
- **Template Matching**: <0.5 seconds for 100 templates
- **Prompt Retrieval**: <0.1 seconds
- **Total Pipeline**: 1-3 seconds per document

## Support

For issues:
1. Check this guide
2. Read README.md for detailed documentation
3. Review notebook comments
4. Check template matching similarity scores

## Version

Current Version: 1.0
Last Updated: November 2025


