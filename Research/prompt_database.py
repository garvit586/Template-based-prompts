"""
Template-Based Prompt Database System
A helper module for matching document templates and retrieving prompts
"""

import chromadb
from pymongo import MongoClient
from PIL import Image
import torch
from transformers import CLIPProcessor, CLIPModel
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
import json


class PromptDatabase:
    """
    Main class for managing template-based prompt database
    """
    
    def __init__(self, chroma_path: str = "./chroma_db", mongo_uri: str = "mongodb://localhost:27017/", model_dir: str = "./models/clip-vit-base-patch32"):
        """
        Initialize the Prompt Database
        
        Args:
            chroma_path: Path for ChromaDB storage
            mongo_uri: MongoDB connection URI
            model_dir: Path for storing CLIP model locally (default: ./models/clip-vit-base-patch32)
        """
        print("Initializing Prompt Database...")
        
        # Initialize CLIP model
        print("Loading CLIP model...")
        print(f"Model directory: {model_dir}")
        
        # Create model directory if it doesn't exist
        os.makedirs(model_dir, exist_ok=True)
        
        self.model = CLIPModel.from_pretrained(
            "openai/clip-vit-base-patch32",
            cache_dir=model_dir
        )
        self.processor = CLIPProcessor.from_pretrained(
            "openai/clip-vit-base-patch32",
            cache_dir=model_dir
        )
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = self.model.to(self.device)
        print(f"✓ Model loaded on {self.device}")
        print(f"✓ Model stored in: {model_dir}")
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=chroma_path)
        self.template_collection = self.chroma_client.get_or_create_collection(
            name="document_templates",
            metadata={"description": "Document template embeddings for prompt matching"}
        )
        print("✓ ChromaDB initialized")
        
        # Initialize MongoDB
        try:
            self.mongo_client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
            self.mongo_client.server_info()
            self.db = self.mongo_client['prompt_database']
            self.prompts_collection = self.db['template_prompts']
            print("✓ MongoDB connected")
        except Exception as e:
            print(f"⚠ MongoDB connection failed: {e}")
            print("Using in-memory dictionary as fallback")
            self.mongo_client = None
            self.prompts_collection = {}
        
        print("✅ Prompt Database ready!\n")
    
    def get_image_embedding(self, image_path_or_pil) -> np.ndarray:
        """
        Generate embedding for an image using CLIP model
        
        Args:
            image_path_or_pil: Path to image file or PIL Image object
        
        Returns:
            numpy array of image embedding
        """
        # Load image
        if isinstance(image_path_or_pil, str):
            image = Image.open(image_path_or_pil).convert('RGB')
        else:
            image = image_path_or_pil.convert('RGB')
        
        # Process image and get embedding
        inputs = self.processor(images=image, return_tensors="pt").to(self.device)
        
        with torch.no_grad():
            image_features = self.model.get_image_features(**inputs)
        
        # Normalize embedding
        embedding = image_features.cpu().numpy()[0]
        embedding = embedding / np.linalg.norm(embedding)
        
        return embedding
    
    def store_template(
        self,
        template_id: str,
        template_name: str,
        document_type: str,
        template_image_path: str,
        extraction_prompt: str,
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Store a document template with its corresponding extraction prompt
        
        Args:
            template_id: Unique identifier for the template
            template_name: Human-readable name
            document_type: Type of document
            template_image_path: Path to the template image
            extraction_prompt: The LLM prompt for extracting data
            metadata: Additional metadata (optional)
        
        Returns:
            bool: Success status
        """
        try:
            # Generate image embedding
            print(f"Generating embedding for {template_name}...")
            embedding = self.get_image_embedding(template_image_path)
            
            # Store embedding in ChromaDB
            self.template_collection.add(
                embeddings=[embedding.tolist()],
                ids=[template_id],
                metadatas=[{
                    "template_name": template_name,
                    "document_type": document_type,
                    "created_at": datetime.now().isoformat()
                }]
            )
            print(f"✓ Stored embedding in ChromaDB")
            
            # Store prompt in MongoDB
            prompt_document = {
                "template_id": template_id,
                "template_name": template_name,
                "document_type": document_type,
                "extraction_prompt": extraction_prompt,
                "metadata": metadata or {},
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            if isinstance(self.prompts_collection, dict):
                self.prompts_collection[template_id] = prompt_document
            else:
                self.prompts_collection.update_one(
                    {"template_id": template_id},
                    {"$set": prompt_document},
                    upsert=True
                )
            print(f"✓ Stored prompt in MongoDB")
            
            print(f"✅ Successfully stored template: {template_name}\n")
            return True
            
        except Exception as e:
            print(f"❌ Error storing template: {e}")
            return False
    
    def find_matching_template(
        self,
        query_image_path: str,
        top_k: int = 3,
        threshold: float = 0.7
    ) -> List[Dict]:
        """
        Find matching template(s) for a query document image
        
        Args:
            query_image_path: Path to the document image to match
            top_k: Number of top matches to return
            threshold: Similarity threshold (0-1)
        
        Returns:
            List of matching templates with similarity scores
        """
        try:
            # Generate embedding for query image
            query_embedding = self.get_image_embedding(query_image_path)
            
            # Search in ChromaDB
            results = self.template_collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k
            )
            
            matches = []
            
            if results['ids'][0]:
                for idx, template_id in enumerate(results['ids'][0]):
                    distance = results['distances'][0][idx]
                    similarity = 1 - (distance / 2)
                    
                    if similarity >= threshold:
                        metadata = results['metadatas'][0][idx]
                        matches.append({
                            'template_id': template_id,
                            'template_name': metadata['template_name'],
                            'document_type': metadata['document_type'],
                            'similarity_score': float(similarity)
                        })
            
            return matches
            
        except Exception as e:
            print(f"Error finding matching template: {e}")
            return []
    
    def get_prompt(self, template_id: str) -> Optional[Dict]:
        """
        Retrieve the extraction prompt for a given template ID
        
        Args:
            template_id: Template identifier
        
        Returns:
            Dictionary containing prompt and metadata
        """
        try:
            if isinstance(self.prompts_collection, dict):
                return self.prompts_collection.get(template_id, None)
            else:
                result = self.prompts_collection.find_one({"template_id": template_id})
                if result:
                    result['_id'] = str(result['_id'])
                return result
                
        except Exception as e:
            print(f"Error retrieving prompt: {e}")
            return None
    
    def extract_from_document(
        self,
        document_image_path: str,
        top_k: int = 1,
        similarity_threshold: float = 0.7
    ) -> Dict:
        """
        Complete pipeline: Match document to template and get extraction prompt
        
        Args:
            document_image_path: Path to document image
            top_k: Number of matches to consider
            similarity_threshold: Minimum similarity score
        
        Returns:
            Dictionary with matched template and prompt
        """
        # Find matching template
        matches = self.find_matching_template(document_image_path, top_k, similarity_threshold)
        
        if not matches:
            return {
                "status": "no_match",
                "message": "No template found with sufficient similarity"
            }
        
        # Use best match
        best_match = matches[0]
        
        # Get extraction prompt
        prompt_data = self.get_prompt(best_match['template_id'])
        
        if not prompt_data:
            return {
                "status": "error",
                "message": "Template matched but prompt not found"
            }
        
        return {
            "status": "success",
            "matched_template": best_match,
            "extraction_prompt": prompt_data['extraction_prompt'],
            "all_matches": matches,
            "metadata": prompt_data.get('metadata', {})
        }
    
    def list_templates(self) -> List[Dict]:
        """List all stored templates"""
        try:
            if isinstance(self.prompts_collection, dict):
                templates = list(self.prompts_collection.values())
            else:
                templates = list(self.prompts_collection.find({}))
                for t in templates:
                    t['_id'] = str(t['_id'])
            
            return templates
            
        except Exception as e:
            print(f"Error listing templates: {e}")
            return []
    
    def update_prompt(self, template_id: str, new_prompt: str) -> bool:
        """Update the extraction prompt for an existing template"""
        try:
            if isinstance(self.prompts_collection, dict):
                if template_id in self.prompts_collection:
                    self.prompts_collection[template_id]['extraction_prompt'] = new_prompt
                    self.prompts_collection[template_id]['updated_at'] = datetime.now()
                    return True
                return False
            else:
                result = self.prompts_collection.update_one(
                    {"template_id": template_id},
                    {"$set": {
                        "extraction_prompt": new_prompt,
                        "updated_at": datetime.now()
                    }}
                )
                return result.modified_count > 0
                
        except Exception as e:
            print(f"Error updating prompt: {e}")
            return False
    
    def delete_template(self, template_id: str) -> bool:
        """Delete a template from both ChromaDB and MongoDB"""
        try:
            # Delete from ChromaDB
            self.template_collection.delete(ids=[template_id])
            
            # Delete from MongoDB
            if isinstance(self.prompts_collection, dict):
                if template_id in self.prompts_collection:
                    del self.prompts_collection[template_id]
            else:
                self.prompts_collection.delete_one({"template_id": template_id})
            
            return True
            
        except Exception as e:
            print(f"Error deleting template: {e}")
            return False
    
    def export_templates(self, output_file: str = "templates_backup.json") -> bool:
        """Export all templates to JSON file"""
        try:
            templates = self.list_templates()
            
            for t in templates:
                t['created_at'] = str(t.get('created_at', ''))
                t['updated_at'] = str(t.get('updated_at', ''))
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(templates, f, indent=2, ensure_ascii=False)
            
            print(f"✓ Exported {len(templates)} templates to {output_file}")
            return True
            
        except Exception as e:
            print(f"Error exporting templates: {e}")
            return False


# Example usage
if __name__ == "__main__":
    # Initialize database
    db = PromptDatabase()
    
    # Store a template
    # db.store_template(
    #     template_id="invoice_a",
    #     template_name="Invoice Format A",
    #     document_type="commercial_invoice",
    #     template_image_path="sample_templates/invoice_a.jpg",
    #     extraction_prompt="Extract invoice data...",
    #     metadata={"version": "1.0"}
    # )
    
    # Process a document
    # result = db.extract_from_document("sample_documents/test.jpg")
    # print(result)
    
    print("PromptDatabase module loaded successfully!")


