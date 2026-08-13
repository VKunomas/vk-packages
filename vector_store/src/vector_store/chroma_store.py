"""ChromaDB-backed local vector store. Persist path and embedder are injected."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Sequence

import chromadb
from chromadb.api.types import Documents, EmbeddingFunction

from .base import (
    BaseVectorStore,
    MetadataDict,
    SearchHit,
    normalize_metadata,
    resolve_chunk_ids,
)

logger = logging.getLogger(__name__)

_COLLECTION_NAME = "documents"


class ChromaStore(BaseVectorStore):
    def __init__(
        self,
        persist_path: Path,
        embedding_function: EmbeddingFunction[Documents],
    ) -> None:
        persist_path.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(persist_path))
        self._collection = self._client.get_or_create_collection(
            name=_COLLECTION_NAME,
            embedding_function=embedding_function,
        )
        logger.info(
            "ChromaStore ready: path=%s collection=%s",
            persist_path,
            _COLLECTION_NAME,
        )

    def add_chunks(
        self,
        chunks: list[str],
        *,
        ids: list[str] | None = None,
        metadatas: list[MetadataDict] | None = None,
    ) -> None:
        if not chunks:
            return
        if metadatas is not None and len(metadatas) != len(chunks):
            raise ValueError(
                f"metadatas length ({len(metadatas)}) must match chunks "
                f"length ({len(chunks)})"
            )
        resolved_ids = resolve_chunk_ids(chunks, ids)
        # WHY: upsert keeps re-ingest idempotent for the same stable ids.
        if metadatas is None:
            self._collection.upsert(ids=resolved_ids, documents=chunks)
        else:
            self._collection.upsert(
                ids=resolved_ids,
                documents=chunks,
                metadatas=metadatas,
            )
        logger.info("Upserted %s chunks into Chroma", len(chunks))

    def search(
        self,
        query: str,
        *,
        n_results: int,
        source_ids: Sequence[str] | None = None,
    ) -> list[SearchHit]:
        if n_results < 1:
            raise ValueError(f"n_results must be >= 1, got {n_results}")
        if not query.strip():
            return []
        if source_ids is not None and len(source_ids) == 0:
            return []

        query_kwargs: dict[str, Any] = {
            "query_texts": [query],
            "n_results": n_results,
            "include": ["documents", "metadatas", "distances"],
        }
        if source_ids is not None:
            query_kwargs["where"] = {"source_id": {"$in": list(source_ids)}}

        raw: dict[str, Any] = self._collection.query(**query_kwargs)
        ids_row = (raw.get("ids") or [[]])[0]
        docs_row = (raw.get("documents") or [[]])[0]
        metas_row = (raw.get("metadatas") or [[]])[0]
        dists_row = (raw.get("distances") or [[]])[0]

        hits: list[SearchHit] = []
        for index, doc_id in enumerate(ids_row):
            text = docs_row[index] if index < len(docs_row) else ""
            if text is None:
                text = ""
            meta_raw = metas_row[index] if index < len(metas_row) else None
            distance_raw = dists_row[index] if index < len(dists_row) else None
            distance: float | None
            if distance_raw is None:
                distance = None
            else:
                distance = float(distance_raw)
            hits.append(
                SearchHit(
                    id=str(doc_id),
                    text=str(text),
                    distance=distance,
                    metadata=normalize_metadata(meta_raw),
                )
            )
        logger.info("Search returned %s hits for n_results=%s", len(hits), n_results)
        return hits

    def delete_by_source_id(self, source_id: str) -> None:
        if not source_id.strip():
            raise ValueError("source_id must not be empty")
        self._collection.delete(where={"source_id": source_id})
        logger.info("Deleted Chroma chunks for source_id=%s", source_id)
