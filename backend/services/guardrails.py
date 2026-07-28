import re
from typing import List, Dict, Tuple, Any

class PreGenerationGuards:
    def validate_retrieval_quality(self, chunks: List[Dict], threshold: float = 0.5) -> Tuple[bool, str]:
        """
        Validate if the retrieval results are relevant and sufficient.
        """
        if not chunks:
            return True, "no_data"
        
        # Calculate average similarity score
        avg_similarity = sum(c["similarity_score"] for c in chunks) / len(chunks)
        
        # If the average relevance is too low, treat as no reliable data
        if avg_similarity < threshold:
            return True, "no_data"
        
        # If chunks exist but are few
        if len(chunks) < 3:
            return True, "limited_data"
            
        return True, ""

class PostGenerationGuards:
    def validate_citations(self, output: str, chunks: List[Dict]) -> Dict[str, Any]:
        """
        Validate that the citations referenced in the LLM output exist in the retrieved chunks.
        """
        # Search for common citation formats e.g. "HPT", "KHGT", "Jilid", etc.
        citation_patterns = [
            r"(HPT.*?Jilid.*?[\d]+)",
            r"(KHGT.*?\d{4})",
            r"(\[Dokumen\s+\d+\])"
        ]
        
        found_citations = []
        for pattern in citation_patterns:
            found_citations.extend(re.findall(pattern, output, re.IGNORECASE))
            
        # Get source names and types from chunks
        chunk_sources = []
        for c in chunks:
            meta = c.get("metadata", {})
            source_name = meta.get("source_name", "")
            source_type = meta.get("source_type", "")
            if source_name:
                chunk_sources.append(source_name.lower())
            if source_type:
                chunk_sources.append(source_type.lower())

        # Check if citations in output are not present in any chunk sources
        unvalidated = []
        for citation in found_citations:
            cit_lower = citation.lower()
            # If the output citation doesn't contain any word from our sources
            matched = False
            for src in chunk_sources:
                if src in cit_lower or any(word in cit_lower for word in src.split()):
                    matched = True
                    break
            if not matched:
                unvalidated.append(citation)
                
        return {
            "is_valid": len(unvalidated) == 0,
            "unvalidated_citations": unvalidated,
            "warning": "Beberapa sitasi tidak dapat divalidasi terhadap dokumen rujukan." if unvalidated else ""
        }

    def factual_consistency_check(self, output: str, context: str) -> bool:
        """
        Check if the vocabulary overlap between context and output is high enough
        to prevent off-topic hallucinations.
        """
        # Normalize and split into words
        output_words = set(re.findall(r'\w+', output.lower()))
        context_words = set(re.findall(r'\w+', context.lower()))
        
        if not output_words:
            return True
            
        # Ignore common Indonesian stop words
        stopwords = {
            "dan", "yang", "di", "ke", "dari", "ini", "itu", "adalah", "dengan", "untuk",
            "pada", "sebagai", "bahwa", "atau", "hanya", "oleh", "juga", "hukum", "saham"
        }
        filtered_output = output_words - stopwords
        filtered_context = context_words - stopwords
        
        if not filtered_output:
            return True
            
        overlap = len(filtered_output & filtered_context) / len(filtered_output)
        # Threshold: at least 25% of the output keywords must overlap with context
        return overlap > 0.25

    def tone_compliance_check(self, output: str, persona: str) -> Tuple[bool, str]:
        """
        Check that the response does not contain overly judgmental or offensive terms,
        especially for gentle personas (Casual Chat / Mindset & Ethics).
        """
        judgmental_words = [
            "sesat", "bodoh", "goblok", "tolol", "neraka", "kafir", "laknat"
        ]
        
        output_lower = output.lower()
        if persona in ["Casual Chat", "Mindset & Ethics"]:
            found_words = [word for word in judgmental_words if word in output_lower]
            if found_words:
                return False, f"Output mengandung bahasa bernada menghakimi atau keras: {', '.join(found_words)}."
                
        return True, ""

def apply_post_generation_guards(
    output: str,
    chunks: List[Dict],
    context: str,
    persona: str
) -> Tuple[str, List[str]]:
    """
    Apply all post-generation checks and modify response or return warnings.
    """
    guards = PostGenerationGuards()
    warnings = []
    
    # 1. Citation validation
    citation_res = guards.validate_citations(output, chunks)
    if not citation_res["is_valid"]:
        warnings.append(citation_res["warning"])
        
    # 2. Factual consistency check
    is_consistent = guards.factual_consistency_check(output, context)
    if not is_consistent:
        warnings.append("Perhatian: Jawaban terdeteksi memiliki korelasi kata yang rendah dengan sumber rujukan.")
        
    # 3. Tone compliance check
    tone_ok, tone_warning = guards.tone_compliance_check(output, persona)
    if not tone_ok:
        warnings.append(tone_warning)
        # Optional: Sanitize output or replace offending words
        
    return output, warnings
