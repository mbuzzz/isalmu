from typing import List, Dict, Any

class ContextBuilder:
    def __init__(self, max_tokens: int = 3500):
        self.max_tokens = max_tokens
    
    def build_context(self, chunks: List[Dict], max_context_tokens: int = None) -> str:
        """
        Build context string from retrieved chunks to feed into LLM prompt.
        """
        if max_context_tokens is None:
            max_context_tokens = self.max_tokens
        
        context_parts = []
        token_count = 0
        
        header = "[KONTEKS DARI DATABASE]\n\n"
        context_parts.append(header)
        token_count += len(header.split())  # rough word-based estimation
        
        for i, chunk in enumerate(chunks, 1):
            metadata = chunk.get("metadata", {})
            
            jilid_str = f"Jilid: {metadata.get('jilid')}" if metadata.get('jilid') else ""
            page_str = f"Hal.: {metadata.get('page')}" if metadata.get('page') else ""
            section_str = f"Topik: {metadata.get('section')}" if metadata.get('section') else ""
            
            meta_details = ", ".join(filter(None, [jilid_str, page_str, section_str]))
            meta_line = f" ({meta_details})" if meta_details else ""
            
            chunk_text = f"""[Dokumen {i}]
Sumber: {metadata.get('source_name', 'Unknown')}{meta_line}
Konten: {chunk.get('text', '')}

---
"""
            chunk_tokens = len(chunk_text.split())
            
            if token_count + chunk_tokens <= max_context_tokens:
                context_parts.append(chunk_text)
                token_count += chunk_tokens
            else:
                break
        
        footer = "\n[END KONTEKS]"
        context_parts.append(footer)
        
        return "".join(context_parts)
    
    def get_citations_from_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """Extract citations list from chunks to return in API response."""
        citations = []
        
        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            
            citation = {
                "source_type": metadata.get("source_type"),
                "source_name": metadata.get("source_name"),
                "jilid": metadata.get("jilid"),
                "page": metadata.get("page"),
                "section": metadata.get("section"),
                "url": metadata.get("doc_url"),
                "snippet": chunk.get("text", "")[:150] + "..." if len(chunk.get("text", "")) > 150 else chunk.get("text", "")
            }
            
            # Prevent exact duplicate citations
            if citation not in citations:
                citations.append(citation)
        
        return citations
