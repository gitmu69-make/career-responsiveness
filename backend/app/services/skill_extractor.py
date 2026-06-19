"""
Skill extraction service using NLP and semantic similarity
"""

import logging
from typing import List, Optional
import json
from uuid import UUID
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

try:
    from sentence_transformers import SentenceTransformer, util
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False
    logger.warning("sentence-transformers not installed. Install with: pip install sentence-transformers")


class SkillExtractor:
    """
    Extract skills from job descriptions using semantic similarity
    Falls back to keyword matching if transformers not available
    """
    
    def __init__(self):
        """Initialize the skill extractor"""
        self.model = None
        self.skill_cache = {}
        self.threshold = 0.65  # Semantic similarity threshold
        
        if HAS_TRANSFORMERS:
            try:
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("Loaded sentence-transformers model")
            except Exception as e:
                logger.warning(f"Failed to load transformers model: {e}")
                HAS_TRANSFORMERS = False
    
    def extract_skills_from_text(
        self,
        text: str,
        db: Session,
        max_skills: int = 20
    ) -> List[dict]:
        """
        Extract skills from text using semantic matching
        
        Args:
            text: Text to extract skills from (job description, resume, etc.)
            db: Database session for skill lookup
            max_skills: Maximum number of skills to return
        
        Returns:
            List of extracted skills with similarity scores
        """
        
        if not text:
            return []
        
        from app.models import Skill
        
        # Get all active skills
        if not self.skill_cache:
            self._cache_skills(db)
        
        # Clean and prepare text
        text = text.lower().strip()
        
        # If transformers available, use semantic matching
        if HAS_TRANSFORMERS and self.model:
            return self._extract_semantic(text, max_skills)
        
        # Fallback to keyword matching
        return self._extract_keywords(text, db, max_skills)
    
    def _extract_semantic(
        self,
        text: str,
        max_skills: int
    ) -> List[dict]:
        """Extract skills using semantic similarity"""
        
        try:
            # Embed the text
            text_embedding = self.model.encode(text, convert_to_tensor=True)
            
            extracted = []
            
            # Compare with cached skills
            for skill_id, skill_data in self.skill_cache.items():
                skill_name = skill_data['name']
                skill_embedding = self.model.encode(skill_name, convert_to_tensor=True)
                
                # Calculate similarity
                similarity = util.pytorch_cos_sim(text_embedding, skill_embedding).item()
                
                if similarity > self.threshold:
                    extracted.append({
                        'id': skill_id,
                        'name': skill_name,
                        'category': skill_data['category'],
                        'similarity': round(similarity, 3),
                        'demand': skill_data.get('demand_percentage'),
                        'salary': skill_data.get('avg_salary_ghs')
                    })
            
            # Sort by similarity and return top N
            extracted.sort(key=lambda x: x['similarity'], reverse=True)
            return extracted[:max_skills]
            
        except Exception as e:
            logger.error(f"Error in semantic extraction: {e}")
            return []
    
    def _extract_keywords(
        self,
        text: str,
        db: Session,
        max_skills: int
    ) -> List[dict]:
        """Fallback keyword-based skill extraction"""
        
        from app.models import Skill
        
        extracted = []
        text_lower = text.lower()
        
        # Get all active skills
        skills = db.query(Skill).filter(Skill.is_active == True).all()
        
        for skill in skills:
            skill_name_lower = skill.name.lower()
            
            # Check for exact match or substring
            if skill_name_lower in text_lower:
                extracted.append({
                    'id': str(skill.id),
                    'name': skill.name,
                    'category': skill.category,
                    'similarity': 1.0,
                    'demand': skill.demand_percentage,
                    'salary': float(skill.avg_salary_ghs) if skill.avg_salary_ghs else None
                })
            
            # Check for common variations
            elif self._check_skill_variations(skill_name_lower, text_lower):
                extracted.append({
                    'id': str(skill.id),
                    'name': skill.name,
                    'category': skill.category,
                    'similarity': 0.85,
                    'demand': skill.demand_percentage,
                    'salary': float(skill.avg_salary_ghs) if skill.avg_salary_ghs else None
                })
        
        # Sort by similarity
        extracted.sort(key=lambda x: x['similarity'], reverse=True)
        return extracted[:max_skills]
    
    def _cache_skills(self, db: Session):
        """Cache all skills for fast lookup"""
        
        from app.models import Skill
        
        skills = db.query(Skill).filter(Skill.is_active == True).all()
        
        for skill in skills:
            self.skill_cache[str(skill.id)] = {
                'name': skill.name,
                'category': skill.category,
                'demand_percentage': skill.demand_percentage,
                'avg_salary_ghs': float(skill.avg_salary_ghs) if skill.avg_salary_ghs else None
            }
        
        logger.info(f"Cached {len(self.skill_cache)} skills")
    
    def _check_skill_variations(self, skill_name: str, text: str) -> bool:
        """Check for common skill name variations"""
        
        # Common variations dictionary
        variations = {
            'react': ['react.js', 'reactjs', 'react js'],
            'python': ['py', 'python3', 'py3'],
            'node': ['nodejs', 'node.js', 'node js'],
            'sql': ['mysql', 'postgresql', 'postgres'],
            'javascript': ['js', 'javascript', 'ecmascript'],
            'typescript': ['ts', 'typescript'],
            'aws': ['amazon', 'amazon web services'],
            'gcp': ['google cloud', 'google cloud platform'],
            'azure': ['microsoft azure'],
            'docker': ['containerization'],
            'kubernetes': ['k8s', 'k8'],
        }
        
        if skill_name in variations:
            for var in variations[skill_name]:
                if var in text:
                    return True
        
        return False
    
    def standardize_skill_name(
        self,
        skill_name: str,
        db: Session
    ) -> Optional[UUID]:
        """
        Standardize skill name variations to canonical name
        
        Example: 'reactjs' -> 'React'
        """
        
        from app.models import Skill
        
        skill_name_lower = skill_name.lower().strip()
        
        # Try exact match first
        skill = db.query(Skill).filter(
            Skill.name.ilike(skill_name_lower)
        ).first()
        
        if skill:
            return skill.id
        
        # Try variations
        for canonical, variations in {
            'React': ['react.js', 'reactjs', 'react js'],
            'Python': ['py', 'python3', 'py3'],
            'Node.js': ['nodejs', 'node.js', 'node js'],
            'SQL': ['mysql', 'postgresql', 'postgres', 'sql'],
            'JavaScript': ['js', 'javascript', 'ecmascript', 'es6'],
            'TypeScript': ['ts', 'typescript', 'ts'],
            'AWS': ['amazon', 'amazon web services', 'aws'],
            'Docker': ['containerization', 'docker'],
            'Kubernetes': ['k8s', 'k8', 'kubernetes'],
        }.items():
            if skill_name_lower in [v.lower() for v in variations]:
                skill = db.query(Skill).filter(
                    Skill.name.ilike(canonical)
                ).first()
                if skill:
                    return skill.id
        
        # Try semantic matching if available
        if HAS_TRANSFORMERS and self.model:
            try:
                skill_embedding = self.model.encode(skill_name_lower, convert_to_tensor=True)
                
                skills = db.query(Skill).filter(Skill.is_active == True).all()
                best_match = None
                best_similarity = 0
                
                for skill in skills:
                    db_embedding = self.model.encode(skill.name.lower(), convert_to_tensor=True)
                    similarity = util.pytorch_cos_sim(skill_embedding, db_embedding).item()
                    
                    if similarity > best_similarity and similarity > 0.8:
                        best_similarity = similarity
                        best_match = skill
                
                return best_match.id if best_match else None
                
            except Exception as e:
                logger.error(f"Error in semantic skill matching: {e}")
        
        return None
    
    def get_similar_skills(
        self,
        skill_name: str,
        db: Session,
        limit: int = 5
    ) -> List[dict]:
        """Get skills similar to a given skill name"""
        
        from app.models import Skill
        
        skill_name_lower = skill_name.lower()
        similar = []
        
        if HAS_TRANSFORMERS and self.model:
            try:
                query_embedding = self.model.encode(skill_name_lower, convert_to_tensor=True)
                
                skills = db.query(Skill).filter(Skill.is_active == True).all()
                
                for skill in skills:
                    skill_embedding = self.model.encode(skill.name.lower(), convert_to_tensor=True)
                    similarity = util.pytorch_cos_sim(query_embedding, skill_embedding).item()
                    
                    if similarity > 0.5:  # Lower threshold for "similar"
                        similar.append({
                            'name': skill.name,
                            'id': str(skill.id),
                            'similarity': round(similarity, 3)
                        })
                
                similar.sort(key=lambda x: x['similarity'], reverse=True)
                return similar[:limit]
                
            except Exception as e:
                logger.error(f"Error finding similar skills: {e}")
        
        return []
    
    def clear_cache(self):
        """Clear skill cache"""
        self.skill_cache = {}
        logger.info("Skill cache cleared")
