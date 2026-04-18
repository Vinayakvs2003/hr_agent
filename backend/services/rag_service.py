import chromadb
from chromadb.config import Settings as ChromaSettings
from config import settings


class RAGService:
    """Mock RAG service — no embeddings, stores/retrieves plain text."""

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.jd_collection = self.client.get_or_create_collection("job_descriptions")
        self.candidate_collection = self.client.get_or_create_collection("candidates")

    async def upsert_jd(self, role_id: str, jd_text: str):
        self.jd_collection.upsert(
            ids=[role_id],
            documents=[jd_text],
            metadatas=[{"role_id": role_id}],
        )

    async def upsert_candidate(self, candidate_id: str, resume_text: str, metadata: dict):
        self.candidate_collection.upsert(
            ids=[candidate_id],
            documents=[resume_text],
            metadatas=[{**metadata, "candidate_id": candidate_id}],
        )

    async def query_jd(self, role_id: str) -> str:
        result = self.jd_collection.get(ids=[role_id])
        if result["documents"]:
            return result["documents"][0]
        return ""

    async def search_candidates(self, query: str, n_results: int = 5) -> list[dict]:
        try:
            results = self.candidate_collection.get(limit=n_results)
            return [
                {"id": mid, "text": doc, "metadata": meta}
                for mid, doc, meta in zip(
                    results["ids"],
                    results["documents"],
                    results["metadatas"],
                )
            ]
        except Exception:
            return []


rag_service = RAGService()
