"""
Configuration management for the Prompt Database system
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration handler for the system"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        self._override_with_env()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        config_file = Path(self.config_path)
        
        if not config_file.exists():
            # Return default configuration
            return self._default_config()
        
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    
    def _default_config(self) -> Dict[str, Any]:
        """Default configuration if file doesn't exist"""
        return {
            'database': {
                'vector_db_path': './data/chroma_db',
                'sql_db_path': './data/prompts.db',
                'collection_name': 'document_templates'
            },
            'embedding': {
                'model_name': 'all-MiniLM-L6-v2',
                'provider': 'sentence-transformers'
            },
            'matching': {
                'top_k': 3,
                'min_confidence': 0.70,
                'confidence_thresholds': {
                    'high': 0.85,
                    'medium': 0.70,
                    'low': 0.60,
                    'very_low': 0.50
                }
            },
            'api': {
                'host': '0.0.0.0',
                'port': 8000,
                'title': 'Prompt Database API',
                'version': '1.0.0'
            }
        }
    
    def _override_with_env(self):
        """Override configuration with environment variables"""
        if os.getenv('VECTOR_DB_PATH'):
            self.config['database']['vector_db_path'] = os.getenv('VECTOR_DB_PATH')
        
        if os.getenv('SQL_DB_PATH'):
            self.config['database']['sql_db_path'] = os.getenv('SQL_DB_PATH')
        
        if os.getenv('EMBEDDING_MODEL'):
            self.config['embedding']['model_name'] = os.getenv('EMBEDDING_MODEL')
        
        if os.getenv('OPENAI_API_KEY'):
            self.config['openai_api_key'] = os.getenv('OPENAI_API_KEY')
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    @property
    def vector_db_path(self) -> str:
        return self.config['database']['vector_db_path']
    
    @property
    def sql_db_path(self) -> str:
        return self.config['database']['sql_db_path']
    
    @property
    def collection_name(self) -> str:
        return self.config['database']['collection_name']
    
    @property
    def embedding_model(self) -> str:
        return self.config['embedding']['model_name']
    
    @property
    def min_confidence(self) -> float:
        return self.config['matching']['min_confidence']
    
    @property
    def top_k(self) -> int:
        return self.config['matching']['top_k']


# Global config instance
config = Config()


