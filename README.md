# Prompt Database System

A sophisticated prompt management system for template-based document extraction using LLMs. This system combines **vector database** technology for template matching with **SQL storage** for prompt management.

## 🎯 Problem Statement

When extracting data from documents using LLMs, different template formats require different prompts. Using a generic prompt across all templates leads to hallucinations and poor extraction accuracy. This system solves this by:

1. **Storing template-specific prompts** for each document format
2. **Automatically identifying** which template a new document matches
3. **Retrieving the appropriate prompt** for accurate extraction

## 🏗️ Architecture

```
┌─────────────┐
│   New Doc   │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│  Create Embedding   │ (Sentence-BERT)
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  Vector Database    │ (ChromaDB)
│  Find Similar       │ Template matching via
│  Return: template_id│ embedding similarity
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  SQL Database       │ (SQLite)
│  Fetch prompt by    │ Structured prompt storage
│  template_id        │ with versioning
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  LLM Extraction     │
│  with prompt        │
└─────────────────────┘
```

### Why This Architecture?

- **Vector DB (ChromaDB)**: Fast similarity search for template identification
- **SQL DB (SQLite)**: Structured storage for prompts, versioning, and analytics
- **Embedding-Based Matching**: Robust to minor variations in document format
- **Template Versioning**: Track and improve prompts over time

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <your-repo>
cd "Prompt Database"

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from src.prompt_database import PromptDatabase

# Initialize database
db = PromptDatabase()

# Add a template
db.add_template(
    template_id="comm_inv_001",
    template_name="Commercial Invoice - Type A",
    document_type="Commercial Invoice",
    sample_documents=[
        "COMMERCIAL INVOICE\nInvoice No: INV-001\n...",
        "COMMERCIAL INVOICE\nInvoice Number: CI-002\n...",
    ],
    prompt_text="Extract invoice number, date, shipper, consignee...",
    extraction_schema={
        "invoice_number": "string",
        "date": "string",
        "shipper_name": "string",
        # ... more fields
    }
)

# Process a new document
result = db.extract_from_document(your_document_text)

print(f"Template: {result['template_id']}")
print(f"Confidence: {result['confidence']:.2%}")
print(f"Prompt: {result['prompt']}")
```

### Run Example

```bash
python examples/basic_usage.py
```

This will:
- Create sample templates (Commercial Invoices, Packing Lists)
- Demonstrate template identification
- Show confidence scores and matching

## 📚 Usage Methods

### 1. Python API

```python
from src.prompt_database import PromptDatabase

db = PromptDatabase()

# List templates
templates = db.list_templates()

# Identify template
template_id, confidence, candidates = db.identify_template(document_text)

# Get prompt
prompt_data = db.get_prompt(template_id)

# Full pipeline
result = db.extract_from_document(document_text)
```

### 2. Command Line Interface

```bash
# List all templates
python cli.py list

# Add template from JSON file
python cli.py add templates/my_template.json

# Identify template for a document
python cli.py identify documents/invoice.txt

# Full extraction pipeline
python cli.py extract documents/invoice.txt --output result.json

# Show template statistics
python cli.py stats comm_inv_001

# Delete a template
python cli.py delete comm_inv_001

# Start API server
python cli.py api --port 8000
```

### 3. REST API

Start the server:

```bash
python cli.py api
# Or directly:
python -m src.api
```

API endpoints:

```bash
# Health check
GET http://localhost:8000/

# List templates
GET http://localhost:8000/templates

# Add template
POST http://localhost:8000/templates
{
  "template_id": "comm_inv_001",
  "template_name": "Commercial Invoice",
  "document_type": "Commercial Invoice",
  "sample_documents": ["..."],
  "prompt_text": "...",
  "extraction_schema": {...}
}

# Identify template
POST http://localhost:8000/identify
{
  "document_text": "COMMERCIAL INVOICE\n...",
  "document_type": "Commercial Invoice"  // optional
}

# Full extraction pipeline
POST http://localhost:8000/extract
{
  "document_text": "COMMERCIAL INVOICE\n..."
}

# Get template stats
GET http://localhost:8000/templates/{template_id}/stats

# Delete template
DELETE http://localhost:8000/templates/{template_id}
```

API Documentation available at: http://localhost:8000/docs

## 📋 Template File Format

Create a JSON file for your template:

```json
{
  "template_id": "comm_inv_001",
  "template_name": "Commercial Invoice - Standard Format",
  "document_type": "Commercial Invoice",
  "sample_documents": [
    "COMMERCIAL INVOICE\nInvoice No: INV-001\nDate: 2024-01-01\n...",
    "COMMERCIAL INVOICE\nInvoice Number: CI-002\nInvoice Date: 2024-01-15\n..."
  ],
  "prompt_text": "Extract the following information from this commercial invoice:\n1. Invoice Number\n2. Date\n3. Shipper Name\n...",
  "extraction_schema": {
    "invoice_number": "string",
    "date": "string (YYYY-MM-DD)",
    "shipper_name": "string",
    "consignee_name": "string",
    "items": [
      {
        "description": "string",
        "quantity": "number",
        "price": "number"
      }
    ],
    "total_amount": "number",
    "currency": "string"
  },
  "system_message": "You are an expert in extracting structured data from commercial invoices.",
  "version": "1.0",
  "description": "Standard US commercial invoice format"
}
```

## 🔧 Configuration

Edit `config.yaml`:

```yaml
database:
  vector_db_path: "./data/chroma_db"
  sql_db_path: "./data/prompts.db"

embedding:
  model_name: "all-MiniLM-L6-v2"  # Fast and accurate
  # Options:
  # - "all-mpnet-base-v2" (better quality, slower)
  # - "paraphrase-multilingual-MiniLM-L12-v2" (multilingual)

matching:
  top_k: 3
  min_confidence: 0.70
  confidence_thresholds:
    high: 0.85
    medium: 0.70
    low: 0.60
```

## 📊 Features

### Template Management
- ✅ Add templates with sample documents
- ✅ Store multiple samples per template for robustness
- ✅ Version control for prompts
- ✅ Update and delete templates
- ✅ List all templates by document type

### Template Identification
- ✅ Embedding-based similarity search
- ✅ Confidence scoring
- ✅ Top-K candidate ranking
- ✅ Document type filtering
- ✅ Automatic threshold-based classification

### Prompt Management
- ✅ Store prompts with extraction schemas
- ✅ Version tracking
- ✅ System message configuration
- ✅ Active/inactive prompt management

### Analytics & Monitoring
- ✅ Usage statistics per template
- ✅ Confidence score tracking
- ✅ Processing time metrics
- ✅ Success rate monitoring

## 🎯 Use Cases

### 1. Commercial Documents
- Commercial Invoices (different formats)
- Packing Lists
- Bills of Lading
- Certificates of Origin

### 2. Financial Documents
- Bank Statements (different banks)
- Purchase Orders
- Delivery Notes

### 3. Legal Documents
- Contracts (different types)
- Agreements
- Licenses

### 4. Medical Documents
- Lab Reports (different labs)
- Prescriptions
- Medical Records

## 🔍 How It Works

### 1. Template Addition
When you add a template:
1. Sample documents are converted to embeddings using Sentence-BERT
2. Embeddings are stored in ChromaDB with template metadata
3. Prompt and schema are stored in SQLite with versioning

### 2. Document Processing
When processing a new document:
1. Document is converted to embedding
2. ChromaDB finds most similar templates (cosine similarity)
3. System retrieves the prompt for the best match
4. Prompt is ready for LLM extraction

### 3. Confidence Scoring
- **>85%**: High confidence - auto-process
- **70-85%**: Medium confidence - process with logging
- **60-70%**: Low confidence - flag for review
- **<60%**: Very low - manual classification recommended

## 🛠️ Advanced Usage

### Custom Embedding Models

```python
# Use a different embedding model
db = PromptDatabase(
    embedding_model="all-mpnet-base-v2"  # Higher quality
)

# Or for multilingual support
db = PromptDatabase(
    embedding_model="paraphrase-multilingual-MiniLM-L12-v2"
)
```

### Filtering by Document Type

```python
# Only search within specific document type
template_id, confidence, candidates = db.identify_template(
    document_text,
    document_type="Commercial Invoice"
)
```

### Accessing Candidates

```python
result = db.extract_from_document(document_text)

# Check alternative matches
for candidate in result['candidates'][1:]:
    print(f"{candidate['template_id']}: {candidate['confidence']:.2%}")
```

### Template Statistics

```python
stats = db.get_template_stats("comm_inv_001")

print(f"Total uses: {stats['usage_stats']['total_uses']}")
print(f"Average confidence: {stats['usage_stats']['avg_confidence']:.2%}")
```

## 📈 Performance Tips

1. **Sample Quality**: Provide 3-5 diverse samples per template
2. **Sample Diversity**: Include variations within the same template type
3. **Preprocessing**: Clean documents but preserve structure
4. **Confidence Thresholds**: Adjust based on your accuracy requirements
5. **Model Selection**: Balance speed vs. accuracy based on your needs

## 🧪 Testing

```bash
# Run tests
pytest tests/

# With coverage
pytest tests/ --cov=src --cov-report=html
```

## 📦 Project Structure

```
Prompt Database/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── prompt_database.py     # Core database class
│   ├── api.py                 # FastAPI REST API
│   └── utils.py               # Utility functions
├── examples/
│   └── basic_usage.py         # Usage examples
├── data/
│   ├── chroma_db/             # Vector database storage
│   └── prompts.db             # SQLite database
├── templates/                  # Template JSON files
├── tests/                      # Unit tests
├── cli.py                      # Command line interface
├── config.yaml                 # Configuration file
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional embedding models
- Performance optimizations
- More example templates
- Enhanced analytics
- UI/Dashboard

## 📄 License

MIT License

## 🙏 Acknowledgments

- **ChromaDB**: Vector database for embeddings
- **Sentence-Transformers**: High-quality embeddings
- **FastAPI**: Modern API framework

## 📞 Support

For questions or issues:
1. Check the examples in `examples/`
2. Review API docs at `/docs`
3. Check configuration in `config.yaml`

---

**Built for production document extraction with LLMs** 🚀


