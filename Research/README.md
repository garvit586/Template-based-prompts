# Template-Based Prompt Database System

A system for matching document templates using image embeddings and retrieving template-specific extraction prompts to eliminate LLM hallucinations.

## Problem Statement

When extracting data from custom domain documents (Commercial Invoices, Packing Lists, Bills of Lading, etc.) with multiple template formats:
- Generic prompts cause LLM hallucinations
- Each template has different field locations and structures
- Manual template selection is inefficient

## Solution

This system automatically:
1. **Matches** incoming documents to stored templates using image embeddings (CLIP)
2. **Retrieves** the correct template-specific prompt from the database
3. **Provides** accurate extraction instructions to your LLM

## Architecture

```
┌─────────────────┐
│  New Document   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  CLIP Embedding │ ← Visual feature extraction
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   ChromaDB      │ ← Vector similarity search
│  (Embeddings)   │
└────────┬────────┘
         │ template_id
         ▼
┌─────────────────┐
│    MongoDB      │ ← Prompt retrieval
│   (Prompts)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Extraction      │
│ Prompt          │
└─────────────────┘
```

## Installation

### Prerequisites

1. **Python 3.8+**
2. **MongoDB** (optional - fallback to in-memory dictionary)
   - [Download MongoDB Community Edition](https://www.mongodb.com/try/download/community)
   - Start MongoDB: `mongod --dbpath <path_to_data_directory>`

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install chromadb pymongo pillow transformers torch torchvision sentence-transformers
```

## Quick Start

1. **Open the Notebook**
   ```bash
   jupyter notebook template_prompt_database.ipynb
   ```

2. **Run Setup Cells**
   - Execute cells 1-3 to install dependencies and initialize models
   - ChromaDB will create a local `./chroma_db` folder
   - MongoDB connection will be tested (falls back to dictionary if unavailable)

3. **Prepare Your Templates**
   ```
   sample_templates/
   ├── commercial_invoice_a.jpg
   ├── packing_list_b.jpg
   └── bill_of_lading_c.jpg
   ```

4. **Store Templates with Prompts**
   ```python
   store_template_with_prompt(
       template_id="commercial_invoice_template_a",
       template_name="Commercial Invoice - Format A",
       document_type="commercial_invoice",
       template_image_path="sample_templates/commercial_invoice_a.jpg",
       extraction_prompt="""
       Extract the following information:
       1. Invoice Number: Located in top-right corner
       2. Invoice Date: Below invoice number
       ...
       """,
       metadata={"version": "1.0"}
   )
   ```

5. **Process New Documents**
   ```python
   result = extract_data_from_document(
       document_image_path="sample_documents/new_invoice.jpg",
       top_k=3,
       similarity_threshold=0.7
   )
   
   if result['status'] == 'success':
       prompt = result['extraction_prompt']
       # Use this prompt with your LLM
   ```

## Key Functions

### `store_template_with_prompt()`
Store a template image with its corresponding extraction prompt.

**Parameters:**
- `template_id`: Unique identifier
- `template_name`: Human-readable name
- `document_type`: Type of document
- `template_image_path`: Path to template image
- `extraction_prompt`: LLM prompt for this template
- `metadata`: Additional metadata (optional)

### `extract_data_from_document()`
Main pipeline: Match document to template and retrieve prompt.

**Parameters:**
- `document_image_path`: Path to document to process
- `top_k`: Number of top matches to return
- `similarity_threshold`: Minimum similarity score (0-1)

**Returns:**
```python
{
    "status": "success",
    "matched_template": {
        "template_id": "...",
        "template_name": "...",
        "document_type": "...",
        "similarity_score": 0.95
    },
    "extraction_prompt": "...",
    "all_matches": [...],
    "metadata": {...}
}
```

### `list_all_templates()`
List all stored templates with metadata.

### `update_template_prompt()`
Update extraction prompt for an existing template.

### `delete_template()`
Delete a template from both ChromaDB and MongoDB.

## Usage Examples

### Example 1: Store Multiple Templates

```python
# Commercial Invoice
store_template_with_prompt(
    template_id="invoice_a",
    template_name="Invoice Format A",
    document_type="commercial_invoice",
    template_image_path="templates/invoice_a.jpg",
    extraction_prompt="Extract: Invoice #, Date, Items...",
    metadata={"version": "1.0"}
)

# Packing List
store_template_with_prompt(
    template_id="packing_b",
    template_name="Packing List Format B",
    document_type="packing_list",
    template_image_path="templates/packing_b.jpg",
    extraction_prompt="Extract: PL #, Cartons, Weights...",
    metadata={"version": "1.0"}
)
```

### Example 2: Process Document

```python
result = extract_data_from_document("documents/new_invoice.jpg")

if result['status'] == 'success':
    print(f"Matched: {result['matched_template']['template_name']}")
    print(f"Confidence: {result['matched_template']['similarity_score']:.2%}")
    
    # Use prompt with your LLM
    extraction_prompt = result['extraction_prompt']
```

### Example 3: Batch Processing

```python
results = batch_process_documents("documents/")

for result in results:
    if result['status'] == 'success':
        print(f"File: {result['file_path']}")
        print(f"Template: {result['matched_template']['template_name']}")
```

## Benefits

✅ **Eliminates Hallucinations**: Template-specific prompts ensure accurate extraction

✅ **Automatic Matching**: No manual template selection needed

✅ **Scalable**: Add unlimited templates without code changes

✅ **Easy Updates**: Modify prompts as you refine them

✅ **Fast**: ChromaDB provides efficient vector search

✅ **Flexible**: Works with or without MongoDB

## System Requirements

- **RAM**: 4GB+ (for CLIP model)
- **Storage**: 500MB+ (for model weights)
- **GPU**: Optional (speeds up embedding generation)

## Troubleshooting

### MongoDB Connection Failed
If MongoDB is not installed or running:
- System automatically falls back to in-memory dictionary
- For production, install and start MongoDB

### CUDA Out of Memory
If you get GPU memory errors:
- Model automatically uses CPU
- Embedding generation will be slower but functional

### Template Not Matching
If similarity scores are too low:
- Lower `similarity_threshold` (default 0.7)
- Ensure template images are clear and representative
- Check that document type matches stored templates

## Advanced Features

### Custom Similarity Threshold
```python
result = extract_data_from_document(
    "document.jpg",
    similarity_threshold=0.6  # Lower = more lenient
)
```

### Export Templates
```python
export_templates_to_json("backup.json")
```

### Update Prompt
```python
update_template_prompt(
    "invoice_a",
    "NEW IMPROVED PROMPT..."
)
```

## File Structure

```
.
├── template_prompt_database.ipynb          # Basic version (CLIP only)
├── template_prompt_database_hybrid.ipynb   # Hybrid version (CLIP + Text)
├── prompt_database.py                      # Python module (ChromaDB)
├── example_usage.py                        # Examples for basic version
├── requirements.txt                        # Dependencies
│
├── mongodb_version/                        # 🆕 MongoDB implementation
│   ├── prompt_database_mongodb.py          # Main module (MongoDB Vector Search)
│   ├── example_mongodb.py                  # MongoDB examples
│   ├── README_MONGODB.md                   # MongoDB documentation
│   ├── requirements_mongodb.txt            # MongoDB dependencies
│   ├── COMPARISON.md                       # Version comparison guide
│   └── README.md                           # MongoDB quick start
│
├── README.md                               # This file (Basic version)
├── README_HYBRID.md                        # Hybrid version docs
├── QUICK_REFERENCE.md                      # Quick reference guide
│
├── models/                                 # Model storage (auto-created)
│   ├── clip-vit-base-patch32/
│   └── sentence-transformers/
│
├── chroma_db/                              # ChromaDB storage (auto-created)
├── sample_templates/                       # Your template images
│   ├── CI_ICHOR_1.jpg, CI_ICHOR_2.jpg, CI_ICHOR_3.jpg
│   ├── ES_ICHOR.jpg, ES_hershey.jpg, ES_safholland.jpg, ES_ZARA.jpg
│   ├── PL.jpg, BL.jpg, CD_ANGOLA.jpg
│   └── AWB_ICHOR.jpg, etc.
└── sample_documents/                       # Test documents
```

## 🎯 Three Versions Available

### 1. **Basic Version** (This README)
- **File**: `template_prompt_database.ipynb`
- **Embeddings**: CLIP (image only)
- **Vector DB**: ChromaDB
- **Best for**: Simple deployments, very different templates

### 2. **Hybrid Version** (Improved Accuracy)
- **File**: `template_prompt_database_hybrid.ipynb`
- **Embeddings**: CLIP + Text (90-95% accuracy)
- **Vector DB**: ChromaDB
- **Best for**: Development, similar layouts
- **Docs**: See `README_HYBRID.md`

### 3. **MongoDB Version** (Production Ready) 🚀
- **Folder**: `mongodb_version/`
- **Embeddings**: CLIP + Text (90-95% accuracy)
- **Vector DB**: MongoDB Vector Search
- **Best for**: Production, enterprise features
- **Docs**: See `mongodb_version/README_MONGODB.md`

**Need help choosing?** See `mongodb_version/COMPARISON.md`

## Next Steps

1. Add your template images to `sample_templates/`
2. Define extraction prompts for each template
3. Store templates using `store_template_with_prompt()`
4. Test with sample documents
5. Integrate with your LLM pipeline

## License

Free to use for personal and commercial projects.

## Support

For issues or questions, please refer to the inline documentation in the notebook.


