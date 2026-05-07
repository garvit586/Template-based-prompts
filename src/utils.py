"""
Utility functions for document processing and template management
"""

import re
from typing import Dict, List, Any
import json


def preprocess_document(document_text: str) -> str:
    """
    Clean and normalize document text for better matching
    
    Args:
        document_text: Raw document text
    
    Returns:
        Cleaned document text
    """
    # Remove excessive whitespace while preserving structure
    text = re.sub(r'\s+', ' ', document_text)
    
    # Remove special characters that don't contribute to meaning
    text = re.sub(r'[^\w\s\-:,.\n]', '', text)
    
    # Normalize line breaks
    text = re.sub(r'\n\s*\n', '\n', text)
    
    return text.strip()


def extract_document_header(document_text: str, num_lines: int = 10) -> str:
    """
    Extract the header section of a document
    Headers often contain key identifying information
    
    Args:
        document_text: Full document text
        num_lines: Number of lines to extract from the top
    
    Returns:
        Header text
    """
    lines = document_text.split('\n')
    header = '\n'.join(lines[:num_lines])
    return header


def extract_keywords(document_text: str, top_n: int = 20) -> List[str]:
    """
    Extract important keywords from document
    
    Args:
        document_text: Document text
        top_n: Number of top keywords to extract
    
    Returns:
        List of keywords
    """
    # Simple keyword extraction based on frequency
    # Remove common words
    common_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
        'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
        'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that'
    }
    
    # Extract words
    words = re.findall(r'\b[a-zA-Z]{3,}\b', document_text.lower())
    
    # Filter and count
    word_freq = {}
    for word in words:
        if word not in common_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return [word for word, freq in sorted_words[:top_n]]


def validate_extraction_schema(schema: Dict[str, Any]) -> bool:
    """
    Validate that an extraction schema is properly formatted
    
    Args:
        schema: Extraction schema dictionary
    
    Returns:
        True if valid, False otherwise
    """
    if not isinstance(schema, dict):
        return False
    
    if not schema:
        return False
    
    # Each field should have a type description
    for field, field_type in schema.items():
        if not isinstance(field, str) or not isinstance(field_type, str):
            return False
    
    return True


def format_prompt_with_schema(prompt_text: str, extraction_schema: Dict[str, Any]) -> str:
    """
    Format a prompt with the extraction schema
    
    Args:
        prompt_text: Base prompt text
        extraction_schema: Schema of fields to extract
    
    Returns:
        Formatted prompt with schema
    """
    schema_text = "\n\nExpected output schema:\n```json\n"
    schema_text += json.dumps(extraction_schema, indent=2)
    schema_text += "\n```"
    
    return prompt_text + schema_text


def calculate_confidence_level(confidence: float) -> str:
    """
    Convert numerical confidence to descriptive level
    
    Args:
        confidence: Confidence score (0-1)
    
    Returns:
        Confidence level string
    """
    if confidence >= 0.85:
        return "HIGH"
    elif confidence >= 0.70:
        return "MEDIUM"
    elif confidence >= 0.60:
        return "LOW"
    else:
        return "VERY_LOW"


def compare_templates(template1: Dict[str, Any], template2: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compare two template results to help with disambiguation
    
    Args:
        template1: First template match result
        template2: Second template match result
    
    Returns:
        Comparison results
    """
    confidence_diff = abs(template1['confidence'] - template2['confidence'])
    
    return {
        'template1_id': template1['template_id'],
        'template2_id': template2['template_id'],
        'confidence_difference': confidence_diff,
        'clear_winner': confidence_diff > 0.15,  # >15% difference
        'winner': template1['template_id'] if template1['confidence'] > template2['confidence'] else template2['template_id']
    }


def create_sample_document(document_type: str, **fields) -> str:
    """
    Create a sample document for testing
    
    Args:
        document_type: Type of document to create
        **fields: Fields to include in the document
    
    Returns:
        Sample document text
    """
    templates = {
        'commercial_invoice': """COMMERCIAL INVOICE
        
Invoice Number: {invoice_number}
Invoice Date: {date}

SHIPPER/EXPORTER:
{shipper_name}
{shipper_address}

CONSIGNEE/IMPORTER:
{consignee_name}
{consignee_address}

DESCRIPTION OF GOODS:
{items}

TOTAL AMOUNT: {total_amount} {currency}

Payment Terms: {payment_terms}
""",
        'packing_list': """PACKING LIST
        
Packing List No: {packing_list_number}
Date: {date}

SHIPPER:
{shipper_name}

CONSIGNEE:
{consignee_name}

DETAILS:
Total Packages: {total_packages}
Total Weight: {total_weight}
Total Volume: {total_volume}

{package_details}
""",
        'bill_of_lading': """BILL OF LADING
        
B/L Number: {bl_number}
Date: {date}

SHIPPER:
{shipper_name}

CONSIGNEE:
{consignee_name}

VESSEL: {vessel_name}
VOYAGE: {voyage_number}
PORT OF LOADING: {pol}
PORT OF DISCHARGE: {pod}

DESCRIPTION: {description}
CONTAINER NO: {container_number}
"""
    }
    
    template = templates.get(document_type, "Document Type: {document_type}\n{content}")
    
    try:
        return template.format(**fields)
    except KeyError as e:
        return f"Error: Missing required field {e}"


