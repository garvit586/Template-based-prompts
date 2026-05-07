# Prompt Database Notebook Guide

## 🚀 Quick Start

Open the notebook and follow these simple steps:

```bash
jupyter notebook prompt_database.ipynb
```

## 📋 What the Notebook Does

This interactive notebook lets you:

1. **✅ Create the database** - Automatic setup
2. **➕ Add templates** - For each document format you have
3. **🔍 Test matching** - See which template a new document matches
4. **📊 View statistics** - Monitor performance
5. **💡 Get prompts** - Ready to use with your LLM

## 🎯 How to Use

### Step 1: Run Setup Cells (1-3)
- Cell 1: Install dependencies
- Cell 2: Initialize database
- Cell 3: View existing templates

### Step 2: Add Your Templates (Cells 4-5)
- **Cell 4**: Example commercial invoice template (already filled)
- **Cell 5**: **Edit this to add YOUR template**

#### What You Need for Each Template:
1. **Template ID**: Unique identifier (e.g., `"comm_inv_001"`)
2. **Sample Documents**: 3-5 examples of the same template type
3. **Prompt**: What you want to extract
4. **Schema**: Structure of expected output

### Step 3: Test It (Cells 6-8)
- **Cell 6**: Test with example document
- **Cell 7**: View full prompt and schema
- **Cell 8**: **Test with YOUR actual document**

### Step 4: Monitor (Cell 9)
- View all templates and their statistics

## 💡 Example: Adding Your Template

```python
db.add_template(
    template_id="packing_list_001",
    template_name="Packing List - Standard",
    document_type="Packing List",
    
    # Paste 3-5 real examples
    sample_documents=[
        """PACKING LIST
        PL-001
        Date: 2024-01-01
        ...""",
        
        """PACKING LIST
        PL-002
        ...""",
    ],
    
    # What to extract
    prompt_text="""Extract:
    1. Packing list number
    2. Date
    3. Package details
    ...""",
    
    # Expected output
    extraction_schema={
        "packing_list_number": "string",
        "date": "string",
        "packages": [...]
    }
)
```

## 🎯 Typical Workflow

1. **Add template** for Commercial Invoice Type A
2. **Add template** for Commercial Invoice Type B  
3. **Add template** for Packing List
4. **Add template** for Bill of Lading
5. **Test** with a new document
6. **Get** the matched template's prompt
7. **Send** document + prompt to your LLM
8. **Extract** structured data!

## 📊 Understanding Results

When you test a document:

```python
✅ Template Identified: comm_inv_001
   Confidence: 92.45%
   ⭐ HIGH Confidence - Excellent match!
```

- **>85% confidence**: Great match, use it!
- **70-85%**: Good match, should work well
- **<70%**: Low confidence, may need review

## 🔧 Key Cells to Edit

### Cell 5: Add YOUR Template
```python
template_id="YOUR_TEMPLATE_ID"  # ← Change this
sample_documents=[...]  # ← Paste your samples here
prompt_text="""..."""  # ← Your extraction instructions
extraction_schema={...}  # ← Your output structure
```

### Cell 8: Test YOUR Document
```python
your_document = """PASTE YOUR DOCUMENT HERE"""
```

## 💾 Where Data is Stored

- **Vector Database**: `./data/chroma_db/` (for template matching)
- **SQL Database**: `./data/prompts.db` (for prompts & metadata)

Both are created automatically on first run.

## 🚀 Integration with LLM

After getting the result:

```python
# Get extraction details
result = db.extract_from_document(your_document)

# Use with your LLM
prompt = result['prompt']
system_message = result['system_message']
schema = result['extraction_schema']

# Send to OpenAI, Anthropic, etc.
```

## 📝 Common Questions

**Q: How many samples do I need?**
A: 3-5 samples per template for good matching.

**Q: Can I have multiple templates for the same document type?**
A: Yes! Different formats = different templates.

**Q: What if confidence is low?**
A: Add more diverse samples to that template.

**Q: Can I update a template?**
A: Yes, just run `add_template` with the same `template_id`.

**Q: How do I delete a template?**
A: Use `db.delete_template("template_id")`

## 🎉 You're Ready!

1. Open `prompt_database.ipynb`
2. Run cells 1-3 to setup
3. Edit cell 5 to add your templates
4. Edit cell 8 to test your documents
5. Start extracting data!

---

**Happy Extracting!** 🚀


