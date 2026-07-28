import re
from typing import Dict, Any, List

class QueryProcessor:
    @staticmethod
    def normalize_query(query: str) -> str:
        """Normalize query for consistent embedding"""
        query = query.lower()
        query = " ".join(query.split())
        return query
    
    @staticmethod
    def detect_intent(query: str) -> str:
        """Detect intent from query using simple regex rules"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["boleh", "haram", "halal", "perlu", "syarat", "hukum", "wajib", "sunnah"]):
            return "LEGAL_RULE"
        elif any(word in query_lower for word in ["etika", "akhlak", "moral", "bijak", "sopan", "adab"]):
            return "ETHICS"
        elif any(word in query_lower for word in ["makna", "asbab", "ayat", "hadis", "tafsir", "surah"]):
            return "TEXTUAL_ANALYSIS"
        elif any(word in query_lower for word in ["beda", "perbedaan", "perbandingan", "vs", "banding"]):
            return "COMPARISON"
        elif any(word in query_lower for word in ["gimana", "bagaimana", "apa", "dijelaskan", "sejarah", "cerita"]):
            return "EXPLANATION"
        else:
            return "GENERAL"
    
    @staticmethod
    def get_category_filter(persona: str) -> Dict[str, Any]:
        """Mapping persona to ChromaDB boolean metadata filter tags."""
        persona_to_flag = {
            "Casual Chat": "category_casual",
            "Life & Rules": "category_rules",
            "Mindset & Ethics": "category_ethics",
            "Deep Insight": "category_insight",
            "Critical Thinking": "category_critical"
        }
        
        flag = persona_to_flag.get(persona)
        if flag:
            return {flag: True}
        return {}
