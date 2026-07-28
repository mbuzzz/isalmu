import os
import logging
from typing import List, Dict, Any, Tuple
from core.chromadb_config import chroma_config
from services.query_processor import QueryProcessor
from chromadb.utils import embedding_functions

logger = logging.getLogger(__name__)

class LocalEmbedder:
    def __init__(self):
        # Local offline embedding function. Cepat dan tidak butuh internet!
        self.ef = embedding_functions.DefaultEmbeddingFunction()

    def embed_text(self, text: str, is_document: bool = False) -> List[float]:
        # Return the first embedding from the result array
        return self.ef([text])[0]

class ChromaDBRetriever:
    def __init__(self):
        self.client = chroma_config.get_client()
        self.embedder = LocalEmbedder()

    async def retrieve(
        self,
        query: str,
        persona: str = "Life & Rules",
        collection_name: str = "tarjih_hpt_v1",
        top_k: int = 6,
        similarity_threshold: float = 0.25
    ) -> Tuple[List[Dict], float]:
        try:
            collection = self.client.get_collection(name=collection_name, embedding_function=self.embedder.ef)
        except Exception as e:
            logger.error(f"Collection {collection_name} not found: {e}")
            return [], 0.0

        query_filter = QueryProcessor.get_category_filter(persona)

        results = collection.query(
            query_texts=[query],
            n_results=top_k * 2,
            where=query_filter if query_filter else None,
            include=["metadatas", "documents", "distances"]
        )

        chunks = []
        similarities = []

        if results and results["documents"] and len(results["documents"]) > 0:
            docs = results["documents"][0]
            metadatas = results["metadatas"][0]
            distances = results["distances"][0]

            for i, (doc, meta, dist) in enumerate(zip(docs, metadatas, distances)):
                similarity = 1.0 - float(dist)
                chunks.append({
                    "rank": i + 1,
                    "similarity_score": round(similarity, 4),
                    "chunk_id": meta.get("id") if meta else f"chunk_{i}",
                    "text": doc,
                    "metadata": meta or {},
                    "source_type": meta.get("source_type") if meta else "HPT",
                    "jilid": meta.get("jilid") if meta else "",
                    "page": meta.get("page") if meta else "",
                    "section": meta.get("section") if meta else "",
                    "url": meta.get("doc_url") if meta else ""
                })
                similarities.append(similarity)

        # Fallback: if persona filter returned nothing, retry without filter
        if not chunks and query_filter:
            logger.info(f"No results with persona filter '{persona}', retrying without filter...")
            results = collection.query(
                query_texts=[query],
                n_results=top_k * 2,
                include=["metadatas", "documents", "distances"]
            )
            if results and results["documents"] and len(results["documents"]) > 0:
                docs = results["documents"][0]
                metadatas = results["metadatas"][0]
                distances = results["distances"][0]
                for i, (doc, meta, dist) in enumerate(zip(docs, metadatas, distances)):
                    similarity = 1.0 - float(dist)
                    chunks.append({
                        "rank": i + 1,
                        "similarity_score": round(similarity, 4),
                        "chunk_id": meta.get("id") if meta else f"chunk_{i}",
                        "text": doc,
                        "metadata": meta or {},
                        "source_type": meta.get("source_type") if meta else "HPT",
                        "jilid": meta.get("jilid") if meta else "",
                        "page": meta.get("page") if meta else "",
                        "section": meta.get("section") if meta else "",
                        "url": meta.get("doc_url") if meta else ""
                    })
                    similarities.append(similarity)

        avg_similarity = sum(similarities) / len(similarities) if similarities else 0.0
        return chunks, avg_similarity

    async def retrieve_debug(
        self,
        query: str,
        collection_name: str = "tarjih_hpt_v1",
        top_k: int = 10
    ) -> Dict[str, Any]:
        """Debug endpoint: retrieve raw documents with similarity scores."""
        try:
            collection = self.client.get_collection(name=collection_name, embedding_function=self.embedder.ef)
        except Exception as e:
            return {"status": "error", "message": f"Collection not found: {e}"}

        results = collection.query(
            query_texts=[query],
            n_results=top_k,
            include=["metadatas", "documents", "distances"]
        )

        debug_output = {
            "query": query,
            "collection": collection_name,
            "results_count": len(results["documents"][0]) if (results and results["documents"]) else 0,
            "chunks": []
        }

        if results and results["documents"] and len(results["documents"]) > 0:
            for i, (doc, meta, dist) in enumerate(
                zip(results["documents"][0], results["metadatas"][0], results["distances"][0])
            ):
                similarity = 1.0 - float(dist)
                debug_output["chunks"].append({
                    "rank": i + 1,
                    "similarity": round(similarity, 4),
                    "distance": round(float(dist), 4),
                    "metadata": meta or {},
                    "text_preview": doc[:100] + "..." if len(doc) > 100 else doc
                })

        return debug_output
