# Module 4: Banking RAG Knowledge Retrieval Service

from functools import lru_cache

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.data_loader import (
    load_faiss_index,
    load_knowledge_chunks,
    load_rag_configuration
)


@lru_cache(maxsize=1)
def get_embedding_model():
    """Load the configured sentence embedding model."""
    config = load_rag_configuration()
    model_name = config["embedding_model"]
    return SentenceTransformer(model_name)


@lru_cache(maxsize=1)
def get_rag_assets():
    """Load the saved FAISS index, knowledge chunks and configuration."""
    index = load_faiss_index()
    chunks = load_knowledge_chunks()
    config = load_rag_configuration()

    if index.ntotal != len(chunks):
        raise ValueError(
            "FAISS index and knowledge chunk counts do not match."
        )

    return index, chunks, config


def normalize_category(category):
    """Normalize category names for consistent filtering."""
    if not category:
        return None

    value = str(category).strip().lower()
    value = value.replace("_", " ").replace("-", " ")
    value = " ".join(value.split())

    aliases = {
        "fraud": "fraud",
        "fraud unauthorized": "fraud",
        "fraud/unauthorized": "fraud",
        "fraud handling": "fraud",
        "unauthorized": "fraud",
        "account access": "account access",
        "account": "account access",
        "access": "account access",
        "kyc": "kyc",
        "loan": "loan",
        "loan processing": "loan",
        "merchant dispute": "merchant dispute",
        "merchant": "merchant dispute",
        "refund dispute": "merchant dispute",
        "refund": "merchant dispute",
        "dispute": "merchant dispute"
    }

    return aliases.get(value, value)


def category_matches(metadata_category, requested_category):
    """Check whether a knowledge chunk belongs to the requested category."""
    if not requested_category:
        return True

    actual = normalize_category(metadata_category)
    requested = normalize_category(requested_category)

    return actual == requested


def retrieve_policy_context(
    query,
    category=None,
    top_k=4,
    candidate_k=30,
    include_qa=False,
    min_similarity=None,
    preferred_sections=None,
    allowed_sections=None
):
    """
    Retrieve relevant policy or explicitly enabled Q&A chunks.

    preferred_sections:
        Prioritizes matching sections without excluding other results.

    allowed_sections:
        Restricts results to explicitly approved section titles.
        When supplied, chunks without a matching section title are excluded.

    Default behavior remains unchanged when both are None.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please provide a valid retrieval query.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if candidate_k < 1:
        raise ValueError("candidate_k must be at least 1.")

    if min_similarity is not None:
        if not isinstance(min_similarity, (int, float)):
            raise ValueError("min_similarity must be numeric or None.")

        if not 0 <= min_similarity <= 1:
            raise ValueError("min_similarity must be between 0 and 1.")

    for parameter_name, sections in [
        ("preferred_sections", preferred_sections),
        ("allowed_sections", allowed_sections)
    ]:
        if sections is not None:
            if not isinstance(sections, (list, tuple)):
                raise ValueError(
                    f"{parameter_name} must be a list or tuple."
                )

            if not all(
                isinstance(section, str) and section.strip()
                for section in sections
            ):
                raise ValueError(
                    f"Every entry in {parameter_name} "
                    "must be a non-empty string."
                )

    index, chunks, config = get_rag_assets()
    embedding_model = get_embedding_model()

    query_embedding = embedding_model.encode(
        [query],
        convert_to_numpy=True
    ).astype("float32")

    faiss.normalize_L2(query_embedding)

    search_count = min(
        len(chunks),
        max(candidate_k, top_k)
    )

    similarities, indices = index.search(
        query_embedding,
        search_count
    )

    results = []

    preferred_normalized = [
        section.strip().casefold()
        for section in (preferred_sections or [])
    ]

    allowed_normalized = [
        section.strip().casefold()
        for section in (allowed_sections or [])
    ]

    for similarity, chunk_index in zip(
        similarities[0],
        indices[0]
    ):
        if chunk_index < 0:
            continue

        chunk = chunks[int(chunk_index)]
        metadata = chunk.get("metadata", {})

        source_type = str(
            metadata.get("source_type", "")
        ).strip().lower()

        if source_type != "policy" and not (
            include_qa and source_type == "qa"
        ):
            continue

        metadata_category = metadata.get("category")

        if not category_matches(metadata_category, category):
            continue

        similarity = float(similarity)

        if (
            min_similarity is not None
            and similarity < min_similarity
        ):
            continue

        section_title = metadata.get("section_title")
        section_normalized = str(
            section_title or ""
        ).strip().casefold()

        # Restrict results when an allowed-section list is supplied.
        if allowed_normalized:
            allowed_match = any(
                section_normalized == allowed
                or section_normalized.startswith(allowed)
                for allowed in allowed_normalized
            )

            if not allowed_match:
                continue

        section_match = any(
            section_normalized == preferred
            or section_normalized.startswith(preferred)
            for preferred in preferred_normalized
        )

        results.append({
            "content": chunk.get("content", ""),
            "source_file": metadata.get("source_file"),
            "section_title": section_title,
            "category": metadata_category,
            "chunk_id": metadata.get("chunk_id"),
            "similarity": round(similarity, 4),
            "source_type": source_type,
            "preferred_section_match": section_match
        })

    if preferred_normalized:
        results.sort(
            key=lambda item: (
                not item["preferred_section_match"],
                -item["similarity"]
            )
        )
    else:
        results.sort(
            key=lambda item: -item["similarity"]
        )

    results = results[:top_k]

    return {
        "query": query,
        "requested_category": category,
        "results": results,
        "result_count": len(results),
        "top_k": top_k,
        "candidate_k": search_count,
        "include_qa": include_qa,
        "min_similarity": min_similarity,
        "preferred_sections": preferred_sections,
        "allowed_sections": allowed_sections,
        "category_filter_applied": category is not None,
        "embedding_model": config["embedding_model"]
    }

def get_knowledge_base_summary():
    """Return basic information about the saved knowledge base."""
    index, chunks, config = get_rag_assets()

    policy_count = sum(
        1 for chunk in chunks
        if chunk.get("metadata", {}).get("source_type") == "policy"
    )

    qa_count = sum(
        1 for chunk in chunks
        if chunk.get("metadata", {}).get("source_type") == "qa"
    )

    categories = sorted({
        str(chunk.get("metadata", {}).get("category"))
        for chunk in chunks
        if chunk.get("metadata", {}).get("category") is not None
    })

    return {
        "embedding_model": config["embedding_model"],
        "embedding_dimension": config["embedding_dimension"],
        "index_type": config.get("index_type", "FAISS"),
        "index_vectors": index.ntotal,
        "total_chunks": len(chunks),
        "policy_chunks": policy_count,
        "qa_chunks": qa_count,
        "categories": categories
    }



def retrieve_with_automatic_routing(
    query,
    category=None,
    top_k=4,
    candidate_k=30,
    include_qa=False,
    min_similarity=0.30,
    fallback_threshold=0.25
):
    """
    Retrieve banking knowledge using automatic policy-section routing.

    Primary retrieval uses the configured similarity threshold.
    Missing recommended sections are retried individually using
    the fallback threshold.

    Unrouted queries retain unrestricted retrieval behavior.
    The existing retrieve_policy_context() function is unchanged.
    """

    from src.section_router import recommend_policy_sections

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please provide a valid query.")

    if not isinstance(fallback_threshold, (int, float)):
        raise TypeError("fallback_threshold must be numeric.")

    if not 0 <= fallback_threshold <= 1:
        raise ValueError(
            "fallback_threshold must be between 0 and 1."
        )

    if (
        min_similarity is not None
        and fallback_threshold > min_similarity
    ):
        raise ValueError(
            "fallback_threshold cannot exceed min_similarity."
        )

    # Step 1: Recommend policy sections.
    recommended_sections = recommend_policy_sections(
        query=query,
        category=category
    )

    # Step 2: Perform primary retrieval.
    primary_result = retrieve_policy_context(
        query=query,
        category=category,
        top_k=top_k,
        candidate_k=candidate_k,
        include_qa=include_qa,
        min_similarity=min_similarity,
        allowed_sections=recommended_sections
    )

    primary_results = primary_result["results"]

    retrieved_sections = {
        item["section_title"]
        for item in primary_results
    }

    missing_sections = (
        [
            section
            for section in recommended_sections
            if section not in retrieved_sections
        ]
        if recommended_sections is not None
        else []
    )

    # Step 3: Retry only missing recommended sections.
    fallback_results = []

    for section in missing_sections:

        fallback_result = retrieve_policy_context(
            query=query,
            category=category,
            top_k=1,
            candidate_k=candidate_k,
            include_qa=include_qa,
            min_similarity=fallback_threshold,
            allowed_sections=[section]
        )

        fallback_results.extend(
            fallback_result["results"]
        )

    # Step 4: Merge results without duplicate sections.
    final_results = list(primary_results)

    existing_sections = {
        item["section_title"]
        for item in final_results
    }

    added_fallback_sections = []

    for item in fallback_results:

        section = item["section_title"]

        if section not in existing_sections:
            final_results.append(item)
            existing_sections.add(section)
            added_fallback_sections.append(section)

    # Step 5: Update result metadata.
    primary_result["results"] = final_results
    primary_result["result_count"] = len(final_results)

    primary_result["automatic_routing_applied"] = (
        recommended_sections is not None
    )

    primary_result["routing_mode"] = (
        "section_restricted"
        if recommended_sections is not None
        else "unrestricted"
    )

    primary_result["recommended_sections"] = (
        recommended_sections
    )

    primary_result["primary_threshold"] = min_similarity
    primary_result["fallback_threshold"] = fallback_threshold

    primary_result["fallback_used"] = (
        len(added_fallback_sections) > 0
    )

    primary_result["fallback_sections"] = (
        added_fallback_sections
    )

    primary_result["missing_sections_after_fallback"] = [
        section
        for section in (recommended_sections or [])
        if section not in existing_sections
    ]

    return primary_result

