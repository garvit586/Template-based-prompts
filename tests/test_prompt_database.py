"""
Unit tests for PromptDatabase class
"""

import pytest
import tempfile
import shutil
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.prompt_database import PromptDatabase


@pytest.fixture
def temp_db():
    """Create a temporary database for testing"""
    temp_dir = tempfile.mkdtemp()
    
    db = PromptDatabase(
        vector_db_path=str(Path(temp_dir) / "chroma_test"),
        sql_db_path=str(Path(temp_dir) / "prompts_test.db")
    )
    
    yield db
    
    # Cleanup
    db.close()
    shutil.rmtree(temp_dir)


def test_add_template(temp_db):
    """Test adding a template"""
    success = temp_db.add_template(
        template_id="test_001",
        template_name="Test Template",
        document_type="Test Document",
        sample_documents=["Sample 1", "Sample 2"],
        prompt_text="Test prompt",
        extraction_schema={"field1": "string"}
    )
    
    assert success is True


def test_list_templates(temp_db):
    """Test listing templates"""
    # Add a template
    temp_db.add_template(
        template_id="test_001",
        template_name="Test Template",
        document_type="Test Document",
        sample_documents=["Sample 1"],
        prompt_text="Test prompt",
        extraction_schema={"field1": "string"}
    )
    
    templates = temp_db.list_templates()
    assert len(templates) == 1
    assert templates[0]['template_id'] == "test_001"


def test_get_prompt(temp_db):
    """Test retrieving a prompt"""
    # Add a template
    temp_db.add_template(
        template_id="test_001",
        template_name="Test Template",
        document_type="Test Document",
        sample_documents=["Sample 1"],
        prompt_text="Test prompt",
        extraction_schema={"field1": "string"}
    )
    
    prompt = temp_db.get_prompt("test_001")
    assert prompt['prompt_text'] == "Test prompt"
    assert prompt['extraction_schema'] == {"field1": "string"}


def test_identify_template(temp_db):
    """Test template identification"""
    # Add templates
    temp_db.add_template(
        template_id="test_001",
        template_name="Invoice Template",
        document_type="Invoice",
        sample_documents=[
            "INVOICE\nInvoice No: INV-001\nDate: 2024-01-01\nTotal: $100"
        ],
        prompt_text="Extract invoice data",
        extraction_schema={"invoice_number": "string"}
    )
    
    # Test identification
    new_doc = "INVOICE\nInvoice No: INV-999\nDate: 2024-11-29\nTotal: $500"
    template_id, confidence, candidates = temp_db.identify_template(new_doc)
    
    assert template_id == "test_001"
    assert confidence > 0.5  # Should have reasonable confidence
    assert len(candidates) >= 1


def test_extract_from_document(temp_db):
    """Test full extraction pipeline"""
    # Add template
    temp_db.add_template(
        template_id="test_001",
        template_name="Invoice Template",
        document_type="Invoice",
        sample_documents=[
            "INVOICE\nInvoice No: INV-001\nDate: 2024-01-01\nTotal: $100"
        ],
        prompt_text="Extract invoice data",
        extraction_schema={"invoice_number": "string"}
    )
    
    # Test extraction
    new_doc = "INVOICE\nInvoice No: INV-999\nDate: 2024-11-29\nTotal: $500"
    result = temp_db.extract_from_document(new_doc)
    
    assert 'template_id' in result
    assert 'confidence' in result
    assert 'prompt' in result
    assert result['template_id'] == "test_001"


def test_template_stats(temp_db):
    """Test template statistics"""
    # Add template
    temp_db.add_template(
        template_id="test_001",
        template_name="Test Template",
        document_type="Test",
        sample_documents=["Sample 1"],
        prompt_text="Test prompt",
        extraction_schema={"field1": "string"}
    )
    
    # Generate some usage
    temp_db.extract_from_document("Sample document")
    
    # Get stats
    stats = temp_db.get_template_stats("test_001")
    
    assert 'template_id' in stats
    assert 'usage_stats' in stats
    assert stats['usage_stats']['total_uses'] >= 1


def test_delete_template(temp_db):
    """Test template deletion"""
    # Add template
    temp_db.add_template(
        template_id="test_001",
        template_name="Test Template",
        document_type="Test",
        sample_documents=["Sample 1"],
        prompt_text="Test prompt",
        extraction_schema={"field1": "string"}
    )
    
    # Delete it
    success = temp_db.delete_template("test_001")
    assert success is True
    
    # Verify it's gone
    templates = temp_db.list_templates()
    assert len(templates) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


