"""
Core Prompt Database System
Combines Vector DB for template matching with SQL for prompt storage
"""

import chromadb
from chromadb.utils import embedding_functions
import sqlite3
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
import json
from datetime import datetime
from loguru import logger

from .config import config


class PromptDatabase:
    """
    Hybrid prompt database system:
    - Vector DB (ChromaDB) for embedding-based template matching
    - SQL DB (SQLite) for structured prompt storage and versioning
    """
    
    def __init__(self, 
                 vector_db_path: Optional[str] = None,
                 sql_db_path: Optional[str] = None,
                 embedding_model: Optional[str] = None):
        """
        Initialize the Prompt Database
        
        Args:
            vector_db_path: Path to ChromaDB storage (default from config)
            sql_db_path: Path to SQLite database (default from config)
            embedding_model: Sentence transformer model name (default from config)
        """
        self.vector_db_path = vector_db_path or config.vector_db_path
        self.sql_db_path = sql_db_path or config.sql_db_path
        self.embedding_model = embedding_model or config.embedding_model
        
        # Create data directories if they don't exist
        Path(self.vector_db_path).parent.mkdir(parents=True, exist_ok=True)
        Path(self.sql_db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize Vector Database
        logger.info(f"Initializing ChromaDB at {self.vector_db_path}")
        self.chroma_client = chromadb.PersistentClient(path=self.vector_db_path)
        
        # Setup embedding function
        logger.info(f"Loading embedding model: {self.embedding_model}")
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=self.embedding_model
        )
        
        # Create/Get collection for templates
        self.template_collection = self.chroma_client.get_or_create_collection(
            name=config.collection_name,
            embedding_function=self.embedding_function,
            metadata={"description": "Document template embeddings for matching"}
        )
        
        # Initialize SQL Database
        logger.info(f"Initializing SQLite database at {self.sql_db_path}")
        self.sql_conn = sqlite3.connect(self.sql_db_path, check_same_thread=False)
        self.sql_conn.row_factory = sqlite3.Row  # Enable column access by name
        self._setup_sql_schema()
        
        logger.success("Prompt Database initialized successfully")
    
    def _setup_sql_schema(self):
        """Create SQL tables for prompt storage"""
        cursor = self.sql_conn.cursor()
        
        # Templates metadata table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS templates (
                template_id TEXT PRIMARY KEY,
                template_name TEXT NOT NULL,
                document_type TEXT NOT NULL,
                description TEXT,
                num_samples INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Prompts table with versioning
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompts (
                prompt_id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id TEXT NOT NULL,
                version TEXT NOT NULL,
                system_message TEXT,
                prompt_text TEXT NOT NULL,
                extraction_schema TEXT,
                is_active BOOLEAN DEFAULT TRUE,
                performance_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (template_id) REFERENCES templates(template_id),
                UNIQUE(template_id, version)
            )
        """)
        
        # Performance tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS extraction_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id TEXT,
                confidence_score REAL,
                extraction_success BOOLEAN,
                processing_time_ms REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (template_id) REFERENCES templates(template_id)
            )
        """)
        
        # Template samples tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS template_samples (
                sample_id TEXT PRIMARY KEY,
                template_id TEXT NOT NULL,
                sample_index INTEGER,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (template_id) REFERENCES templates(template_id)
            )
        """)
        
        self.sql_conn.commit()
        logger.info("SQL schema initialized")
    
    def add_template(self, 
                     template_id: str,
                     template_name: str,
                     document_type: str,
                     sample_documents: List[str],
                     prompt_text: str,
                     extraction_schema: Dict[str, Any],
                     system_message: Optional[str] = None,
                     version: str = "1.0",
                     description: Optional[str] = None) -> bool:
        """
        Add a new template with its samples and prompt
        
        Args:
            template_id: Unique identifier (e.g., "comm_inv_type_a")
            template_name: Human-readable name
            document_type: Category (Commercial Invoice, BL, Packing List, etc.)
            sample_documents: List of sample document texts for embedding
            prompt_text: The extraction prompt for this template
            extraction_schema: Expected fields as dict
            system_message: Optional system message for LLM
            version: Prompt version (default "1.0")
            description: Template description
        
        Returns:
            bool: True if successful
        """
        try:
            cursor = self.sql_conn.cursor()
            
            # Step 1: Store template metadata in SQL
            logger.info(f"Adding template '{template_id}'")
            cursor.execute("""
                INSERT OR REPLACE INTO templates 
                (template_id, template_name, document_type, description, num_samples, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (template_id, template_name, document_type, description, 
                  len(sample_documents), datetime.now()))
            
            # Step 2: Store prompt in SQL
            cursor.execute("""
                INSERT OR REPLACE INTO prompts 
                (template_id, version, system_message, prompt_text, extraction_schema, is_active)
                VALUES (?, ?, ?, ?, ?, TRUE)
            """, (template_id, version, system_message, prompt_text, 
                  json.dumps(extraction_schema)))
            
            # Step 3: Store sample document embeddings in Vector DB
            ids = [f"{template_id}_sample_{i}" for i in range(len(sample_documents))]
            metadatas = [{
                "template_id": template_id,
                "template_name": template_name,
                "document_type": document_type,
                "sample_index": i
            } for i in range(len(sample_documents))]
            
            self.template_collection.add(
                documents=sample_documents,
                metadatas=metadatas,
                ids=ids
            )
            
            # Step 4: Track samples
            for sample_id in ids:
                cursor.execute("""
                    INSERT OR REPLACE INTO template_samples (sample_id, template_id, sample_index)
                    VALUES (?, ?, ?)
                """, (sample_id, template_id, sample_id.split('_')[-1]))
            
            self.sql_conn.commit()
            
            logger.success(f"✓ Template '{template_id}' added successfully")
            logger.info(f"  - {len(sample_documents)} samples embedded in vector DB")
            logger.info(f"  - Prompt version {version} stored in SQL DB")
            
            return True
            
        except Exception as e:
            logger.error(f"Error adding template '{template_id}': {str(e)}")
            self.sql_conn.rollback()
            return False
    
    def identify_template(self, 
                         document_text: str, 
                         document_type: Optional[str] = None,
                         top_k: Optional[int] = None,
                         min_confidence: Optional[float] = None) -> Tuple[str, float, List[Dict]]:
        """
        Find matching template for a document using embedding similarity
        
        Args:
            document_text: The document content to match
            document_type: Optional filter by document type
            top_k: Number of candidates to return (default from config)
            min_confidence: Minimum confidence threshold (default from config)
        
        Returns:
            Tuple of:
            - template_id: Best matching template
            - confidence: Similarity score (0-1)
            - candidates: List of top candidates with scores
        """
        top_k = top_k or config.top_k
        min_confidence = min_confidence or config.min_confidence
        
        # Build query parameters
        query_params = {
            "query_texts": [document_text],
            "n_results": top_k
        }
        
        # Add document type filter if provided
        if document_type:
            query_params["where"] = {"document_type": document_type}
        
        # Query vector database
        results = self.template_collection.query(**query_params)
        
        if not results['ids'][0]:
            logger.warning("No templates found in database")
            return None, 0.0, []
        
        # Process results
        candidates = []
        for i in range(len(results['ids'][0])):
            template_id = results['metadatas'][0][i]['template_id']
            distance = results['distances'][0][i]
            
            # Convert distance to similarity score
            # ChromaDB uses squared L2 distance by default
            # Convert to similarity: closer to 0 = more similar
            similarity = 1 / (1 + distance)
            
            candidates.append({
                'template_id': template_id,
                'confidence': similarity,
                'template_name': results['metadatas'][0][i]['template_name'],
                'document_type': results['metadatas'][0][i]['document_type'],
                'distance': distance
            })
        
        # Get best match
        best_match = candidates[0]
        
        # Log confidence level
        if best_match['confidence'] >= config.get('matching.confidence_thresholds.high', 0.85):
            logger.info(f"✓ High confidence match: {best_match['template_id']} ({best_match['confidence']:.2%})")
        elif best_match['confidence'] >= min_confidence:
            logger.info(f"⚠ Medium confidence match: {best_match['template_id']} ({best_match['confidence']:.2%})")
        else:
            logger.warning(f"⚠ Low confidence ({best_match['confidence']:.2%}), may need manual review")
        
        return best_match['template_id'], best_match['confidence'], candidates
    
    def get_prompt(self, template_id: str, version: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve prompt for a template
        
        Args:
            template_id: Template identifier
            version: Specific version (optional, gets active version by default)
        
        Returns:
            Dict with prompt details
        """
        cursor = self.sql_conn.cursor()
        
        if version:
            query = """
                SELECT prompt_text, system_message, extraction_schema, version, created_at
                FROM prompts
                WHERE template_id = ? AND version = ?
            """
            cursor.execute(query, (template_id, version))
        else:
            query = """
                SELECT prompt_text, system_message, extraction_schema, version, created_at
                FROM prompts
                WHERE template_id = ? AND is_active = TRUE
                ORDER BY created_at DESC
                LIMIT 1
            """
            cursor.execute(query, (template_id,))
        
        result = cursor.fetchone()
        
        if not result:
            logger.error(f"No prompt found for template_id: {template_id}")
            raise ValueError(f"No prompt found for template_id: {template_id}")
        
        return {
            'prompt_text': result['prompt_text'],
            'system_message': result['system_message'],
            'extraction_schema': json.loads(result['extraction_schema']) if result['extraction_schema'] else {},
            'version': result['version'],
            'created_at': result['created_at']
        }
    
    def extract_from_document(self, 
                             document_text: str,
                             document_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Complete pipeline: Identify template -> Get prompt -> Return extraction data
        
        Args:
            document_text: The document content to extract from
            document_type: Optional document type filter
        
        Returns:
            Dict with template info and prompt ready for LLM
        """
        start_time = datetime.now()
        
        # Step 1: Identify template
        template_id, confidence, candidates = self.identify_template(
            document_text, 
            document_type=document_type
        )
        
        if not template_id:
            logger.error("Could not identify template")
            return {
                'error': 'No matching template found',
                'candidates': candidates
            }
        
        logger.info(f"\n📋 Template Identified: {template_id} (confidence: {confidence:.2%})")
        if len(candidates) > 1:
            alt_templates = [f"{c['template_id']} ({c['confidence']:.2%})" 
                           for c in candidates[1:]]
            logger.info(f"   Alternatives: {', '.join(alt_templates)}")
        
        # Step 2: Get prompt
        try:
            prompt_data = self.get_prompt(template_id)
        except ValueError as e:
            logger.error(str(e))
            return {
                'error': str(e),
                'template_id': template_id,
                'confidence': confidence,
                'candidates': candidates
            }
        
        # Step 3: Log for analytics
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        self._log_extraction(template_id, confidence, processing_time_ms=processing_time)
        
        return {
            'template_id': template_id,
            'confidence': confidence,
            'candidates': candidates,
            'prompt': prompt_data['prompt_text'],
            'system_message': prompt_data['system_message'],
            'extraction_schema': prompt_data['extraction_schema'],
            'version': prompt_data['version'],
            'processing_time_ms': processing_time
        }
    
    def _log_extraction(self, 
                       template_id: str, 
                       confidence: float,
                       extraction_success: Optional[bool] = None,
                       processing_time_ms: Optional[float] = None):
        """Log extraction attempt for analytics"""
        cursor = self.sql_conn.cursor()
        cursor.execute("""
            INSERT INTO extraction_logs 
            (template_id, confidence_score, extraction_success, processing_time_ms)
            VALUES (?, ?, ?, ?)
        """, (template_id, confidence, extraction_success, processing_time_ms))
        self.sql_conn.commit()
    
    def get_template_stats(self, template_id: str) -> Dict[str, Any]:
        """Get usage statistics for a template"""
        cursor = self.sql_conn.cursor()
        
        # Get extraction statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total_uses,
                AVG(confidence_score) as avg_confidence,
                MIN(confidence_score) as min_confidence,
                MAX(confidence_score) as max_confidence,
                AVG(processing_time_ms) as avg_processing_time
            FROM extraction_logs
            WHERE template_id = ?
        """, (template_id,))
        
        stats = cursor.fetchone()
        
        # Get template info
        cursor.execute("""
            SELECT template_name, document_type, num_samples, created_at
            FROM templates
            WHERE template_id = ?
        """, (template_id,))
        
        template_info = cursor.fetchone()
        
        if not template_info:
            return {'error': f'Template {template_id} not found'}
        
        return {
            'template_id': template_id,
            'template_name': template_info['template_name'],
            'document_type': template_info['document_type'],
            'num_samples': template_info['num_samples'],
            'created_at': template_info['created_at'],
            'usage_stats': {
                'total_uses': stats['total_uses'] or 0,
                'avg_confidence': round(stats['avg_confidence'], 4) if stats['avg_confidence'] else 0,
                'min_confidence': round(stats['min_confidence'], 4) if stats['min_confidence'] else 0,
                'max_confidence': round(stats['max_confidence'], 4) if stats['max_confidence'] else 0,
                'avg_processing_time_ms': round(stats['avg_processing_time'], 2) if stats['avg_processing_time'] else 0
            }
        }
    
    def list_templates(self) -> List[Dict[str, Any]]:
        """List all templates in the database"""
        cursor = self.sql_conn.cursor()
        cursor.execute("""
            SELECT template_id, template_name, document_type, num_samples, created_at
            FROM templates
            ORDER BY document_type, template_name
        """)
        
        templates = []
        for row in cursor.fetchall():
            templates.append({
                'template_id': row['template_id'],
                'template_name': row['template_name'],
                'document_type': row['document_type'],
                'num_samples': row['num_samples'],
                'created_at': row['created_at']
            })
        
        return templates
    
    def delete_template(self, template_id: str) -> bool:
        """Delete a template and all its data"""
        try:
            cursor = self.sql_conn.cursor()
            
            # Get sample IDs to delete from vector DB
            cursor.execute("""
                SELECT sample_id FROM template_samples WHERE template_id = ?
            """, (template_id,))
            sample_ids = [row['sample_id'] for row in cursor.fetchall()]
            
            # Delete from vector DB
            if sample_ids:
                self.template_collection.delete(ids=sample_ids)
            
            # Delete from SQL
            cursor.execute("DELETE FROM template_samples WHERE template_id = ?", (template_id,))
            cursor.execute("DELETE FROM extraction_logs WHERE template_id = ?", (template_id,))
            cursor.execute("DELETE FROM prompts WHERE template_id = ?", (template_id,))
            cursor.execute("DELETE FROM templates WHERE template_id = ?", (template_id,))
            
            self.sql_conn.commit()
            logger.success(f"Template '{template_id}' deleted successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting template '{template_id}': {str(e)}")
            self.sql_conn.rollback()
            return False
    
    def close(self):
        """Close database connections"""
        self.sql_conn.close()
        logger.info("Database connections closed")


