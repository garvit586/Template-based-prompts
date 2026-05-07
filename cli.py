"""
Command Line Interface for the Prompt Database

Usage:
  python cli.py list                    # List all templates
  python cli.py add <template_file>     # Add template from JSON file
  python cli.py identify <doc_file>     # Identify template for a document
  python cli.py extract <doc_file>      # Full extraction pipeline
  python cli.py stats <template_id>     # Show template statistics
  python cli.py delete <template_id>    # Delete a template
  python cli.py api                     # Start REST API server
"""

import argparse
import json
import sys
from pathlib import Path
from loguru import logger

from src.prompt_database import PromptDatabase
from src.api import start_api


def cmd_list(db: PromptDatabase, args):
    """List all templates"""
    templates = db.list_templates()
    
    if not templates:
        logger.info("No templates found in database")
        return
    
    logger.info(f"Found {len(templates)} templates:\n")
    
    for template in templates:
        print(f"  📄 {template['template_id']}")
        print(f"     Name: {template['template_name']}")
        print(f"     Type: {template['document_type']}")
        print(f"     Samples: {template['num_samples']}")
        print(f"     Created: {template['created_at']}")
        print()


def cmd_add(db: PromptDatabase, args):
    """Add template from JSON file"""
    template_file = Path(args.file)
    
    if not template_file.exists():
        logger.error(f"File not found: {template_file}")
        return
    
    with open(template_file, 'r', encoding='utf-8') as f:
        template_data = json.load(f)
    
    required_fields = ['template_id', 'template_name', 'document_type', 
                      'sample_documents', 'prompt_text', 'extraction_schema']
    
    for field in required_fields:
        if field not in template_data:
            logger.error(f"Missing required field: {field}")
            return
    
    success = db.add_template(**template_data)
    
    if success:
        logger.success(f"✓ Template added successfully: {template_data['template_id']}")
    else:
        logger.error("Failed to add template")


def cmd_identify(db: PromptDatabase, args):
    """Identify template for a document"""
    doc_file = Path(args.file)
    
    if not doc_file.exists():
        logger.error(f"File not found: {doc_file}")
        return
    
    with open(doc_file, 'r', encoding='utf-8') as f:
        document_text = f.read()
    
    template_id, confidence, candidates = db.identify_template(
        document_text,
        document_type=args.document_type
    )
    
    if not template_id:
        logger.error("No matching template found")
        return
    
    print(f"\n✓ Template Identified: {template_id}")
    print(f"  Confidence: {confidence:.2%}")
    print(f"  Template Name: {candidates[0]['template_name']}")
    print(f"  Document Type: {candidates[0]['document_type']}")
    
    if len(candidates) > 1:
        print(f"\n  Other Candidates:")
        for candidate in candidates[1:]:
            print(f"    - {candidate['template_id']}: {candidate['confidence']:.2%}")


def cmd_extract(db: PromptDatabase, args):
    """Full extraction pipeline"""
    doc_file = Path(args.file)
    
    if not doc_file.exists():
        logger.error(f"File not found: {doc_file}")
        return
    
    with open(doc_file, 'r', encoding='utf-8') as f:
        document_text = f.read()
    
    result = db.extract_from_document(
        document_text,
        document_type=args.document_type
    )
    
    if 'error' in result:
        logger.error(f"Error: {result['error']}")
        return
    
    print(f"\n✓ Extraction Ready")
    print(f"  Template: {result['template_id']}")
    print(f"  Confidence: {result['confidence']:.2%}")
    print(f"  Version: {result['version']}")
    print(f"  Processing Time: {result['processing_time_ms']:.2f}ms")
    
    print(f"\n📋 Prompt:")
    print(f"  {result['prompt'][:200]}...")
    
    print(f"\n📊 Extraction Schema:")
    print(f"  {json.dumps(result['extraction_schema'], indent=2)}")
    
    if args.output:
        output_file = Path(args.output)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        logger.success(f"✓ Results saved to: {output_file}")


def cmd_stats(db: PromptDatabase, args):
    """Show template statistics"""
    stats = db.get_template_stats(args.template_id)
    
    if 'error' in stats:
        logger.error(stats['error'])
        return
    
    print(f"\n📊 Statistics for {stats['template_id']}")
    print(f"  Name: {stats['template_name']}")
    print(f"  Type: {stats['document_type']}")
    print(f"  Samples: {stats['num_samples']}")
    print(f"  Created: {stats['created_at']}")
    
    print(f"\n  Usage Statistics:")
    usage = stats['usage_stats']
    print(f"    Total Uses: {usage['total_uses']}")
    print(f"    Avg Confidence: {usage['avg_confidence']:.2%}")
    print(f"    Min Confidence: {usage['min_confidence']:.2%}")
    print(f"    Max Confidence: {usage['max_confidence']:.2%}")
    print(f"    Avg Processing Time: {usage['avg_processing_time_ms']:.2f}ms")


def cmd_delete(db: PromptDatabase, args):
    """Delete a template"""
    if not args.yes:
        response = input(f"Are you sure you want to delete '{args.template_id}'? (yes/no): ")
        if response.lower() != 'yes':
            logger.info("Cancelled")
            return
    
    success = db.delete_template(args.template_id)
    
    if success:
        logger.success(f"✓ Template '{args.template_id}' deleted")
    else:
        logger.error("Failed to delete template")


def cmd_api(db: PromptDatabase, args):
    """Start API server"""
    logger.info("Starting API server...")
    start_api(host=args.host, port=args.port)


def main():
    parser = argparse.ArgumentParser(
        description="Prompt Database CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # List command
    subparsers.add_parser('list', help='List all templates')
    
    # Add command
    parser_add = subparsers.add_parser('add', help='Add template from JSON file')
    parser_add.add_argument('file', help='Path to template JSON file')
    
    # Identify command
    parser_identify = subparsers.add_parser('identify', help='Identify template for document')
    parser_identify.add_argument('file', help='Path to document file')
    parser_identify.add_argument('--document-type', '-t', help='Document type filter')
    
    # Extract command
    parser_extract = subparsers.add_parser('extract', help='Full extraction pipeline')
    parser_extract.add_argument('file', help='Path to document file')
    parser_extract.add_argument('--document-type', '-t', help='Document type filter')
    parser_extract.add_argument('--output', '-o', help='Output file for results')
    
    # Stats command
    parser_stats = subparsers.add_parser('stats', help='Show template statistics')
    parser_stats.add_argument('template_id', help='Template ID')
    
    # Delete command
    parser_delete = subparsers.add_parser('delete', help='Delete a template')
    parser_delete.add_argument('template_id', help='Template ID')
    parser_delete.add_argument('--yes', '-y', action='store_true', help='Skip confirmation')
    
    # API command
    parser_api = subparsers.add_parser('api', help='Start API server')
    parser_api.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser_api.add_argument('--port', type=int, default=8000, help='Port to bind to')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize database (except for API command which handles it separately)
    if args.command == 'api':
        cmd_api(None, args)
        return
    
    db = PromptDatabase()
    
    # Execute command
    commands = {
        'list': cmd_list,
        'add': cmd_add,
        'identify': cmd_identify,
        'extract': cmd_extract,
        'stats': cmd_stats,
        'delete': cmd_delete
    }
    
    if args.command in commands:
        commands[args.command](db, args)
    else:
        logger.error(f"Unknown command: {args.command}")
    
    db.close()


if __name__ == "__main__":
    main()


