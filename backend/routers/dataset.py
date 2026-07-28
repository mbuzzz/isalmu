import os
import json
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/dataset", tags=["dataset"])

_base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.getenv("DATA_DIR",
    os.path.join(_base, 'data') if os.path.isdir(os.path.join(_base, 'data'))
    else '/app/data'
)
DATASET_DIR = os.path.join(DATA_DIR, 'dataset')
HADITS_DIR = os.path.join(DATA_DIR, 'hadits json')

@router.get("/list")
async def list_datasets():
    collections = []

    # List dataset JSON files
    if os.path.isdir(DATASET_DIR):
        index_path = os.path.join(DATASET_DIR, '_index.json')
        if os.path.exists(index_path):
            with open(index_path, 'r', encoding='utf-8') as f:
                collections = json.load(f)

    # List hadits collections
    hadits_list_path = os.path.join(HADITS_DIR, 'list.json')
    hadits_collections = []
    if os.path.exists(hadits_list_path):
        with open(hadits_list_path, 'r', encoding='utf-8') as f:
            hadits_collections = json.load(f)

    return {
        "documents": collections,
        "hadith": hadits_collections
    }

@router.get("/document/{name}")
async def get_document(name: str, section: Optional[int] = Query(None)):
    json_path = os.path.join(DATASET_DIR, f"{name}.json")
    if not os.path.exists(json_path):
        raise HTTPException(status_code=404, detail=f"Document '{name}' not found")
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if section is not None:
        if section < 0 or section >= len(data["sections"]):
            raise HTTPException(status_code=404, detail=f"Section {section} not found")
        return {"section": data["sections"][section]}
    
    return data

@router.get("/hadith/{collection}")
async def get_hadith_collection(collection: str, limit: int = Query(50, ge=1, le=1000), offset: int = Query(0, ge=0)):
    json_path = os.path.join(HADITS_DIR, f"{collection}.json")
    if not os.path.exists(json_path):
        raise HTTPException(status_code=404, detail=f"Hadith collection '{collection}' not found. Available: abu-dawud, ahmad, bukhari, darimi, ibnu-majah, malik, muslim, nasai, tirmidzi")
    
    with open(json_path, 'r', encoding='utf-8') as f:
        all_hadith = json.load(f)
    
    total = len(all_hadith)
    end = min(offset + limit, total)
    items = all_hadith[offset:end]
    
    return {
        "collection": collection,
        "total": total,
        "limit": limit,
        "offset": offset,
        "returned": len(items),
        "items": items
    }

@router.get("/search")
async def search_dataset(q: str = Query(..., min_length=2)):
    results = []
    
    if os.path.isdir(DATASET_DIR):
        for fname in os.listdir(DATASET_DIR):
            if fname.endswith('.json') and fname != '_index.json':
                json_path = os.path.join(DATASET_DIR, fname)
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                name = data.get("name", "")
                matches = []
                for idx, section in enumerate(data.get("sections", [])):
                    if q.lower() in section.get("content", "").lower():
                        content_preview = section["content"][:200] + "..." if len(section["content"]) > 200 else section["content"]
                        matches.append({
                            "section_index": idx,
                            "title": section["title"],
                            "preview": content_preview
                        })
                
                if matches:
                    results.append({
                        "document": name,
                        "filename": data.get("filename", ""),
                        "matches": matches[:10]
                    })
    
    return {"query": q, "total_results": len(results), "results": results}
