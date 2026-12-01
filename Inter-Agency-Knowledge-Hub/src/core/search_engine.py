"""Search engine for Inter-Agency Knowledge Hub."""

import logging
import re
import time
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional
from uuid import uuid4

from ..config import get_settings
from ..models.enums import Agency, DocumentClassification
from ..models.search import SearchQuery, SearchResult, SearchResponse
from ..models.user import UserPermissions
from .citation_builder import CitationBuilder

logger = logging.getLogger("knowledge_hub")


class BaseSearchEngine(ABC):
    """Base class for search engine implementations."""

    def __init__(self):
        """Initialize search engine."""
        self.citation_builder = CitationBuilder()

    @abstractmethod
    async def search(
        self,
        query: SearchQuery,
        security_filter: str = "",
    ) -> SearchResponse:
        """Execute a search query."""
        pass

    @abstractmethod
    async def get_document(self, document_id: str) -> Optional[dict]:
        """Get a document by ID."""
        pass

    @abstractmethod
    async def index_document(self, document: dict, agency: Agency) -> bool:
        """Index a document."""
        pass


class SearchEngine(BaseSearchEngine):
    """Azure AI Search implementation."""

    def __init__(self):
        """Initialize Azure AI Search client."""
        super().__init__()
        settings = get_settings()
        self.endpoint = settings.azure_search_endpoint
        self.api_key = settings.azure_search_api_key
        self.index_prefix = settings.azure_search_index_prefix

        # In production, initialize Azure Search client
        # self.client = SearchClient(endpoint, index_name, credential)
        logger.info(f"Search engine initialized with endpoint: {self.endpoint}")

    def _get_index_name(self, agency: Agency) -> str:
        """Get index name for an agency."""
        return f"{self.index_prefix}-{agency.value}"

    async def search(
        self,
        query: SearchQuery,
        security_filter: str = "",
    ) -> SearchResponse:
        """Execute search across agency indexes."""
        start_time = time.time()

        # In production, use Azure AI Search client
        # results = await self.client.search(query.query, filter=security_filter, ...)

        # For now, return empty response (mock service should be used)
        processing_time = int((time.time() - start_time) * 1000)

        return SearchResponse(
            query_id=uuid4(),
            query=query.query,
            results=[],
            total_results=0,
            page=query.page,
            page_size=query.page_size,
            total_pages=0,
            agencies_searched=query.agencies or list(Agency),
            processing_time_ms=processing_time,
        )

    async def get_document(self, document_id: str) -> Optional[dict]:
        """Get a document by ID from any agency index."""
        # In production, search across all indexes for the document
        return None

    async def index_document(self, document: dict, agency: Agency) -> bool:
        """Index a document in the agency's index."""
        # In production, use Azure AI Search client to index
        return False


class MockSearchEngine(BaseSearchEngine):
    """Mock search engine for offline development."""

    # Fictional documents are clearly labeled and have no invented URLs.
    MOCK_DOCUMENTS = [
        {
            "id": "dol-001",
            "title": "Fictional DOL Remote Work Policy",
            "content": "Training example only. Consult your agency for its actual remote work policy.",
            "summary": "Fictional licensing agency remote work example.",
            "agency": "dol",
            "classification": "internal",
            "allowed_groups": ["DOL_Staff", "DOL_Manager", "AllAgencies_Admin"],
            "keywords": ["remote work", "telework", "work from home", "flexible work"],
            "publication_date": "2024-01-15T00:00:00",
            "version": "2.0",
            "document_type": "policy",
            "source_url": "",
        },
        {
            "id": "esd-001",
            "title": "Fictional ESD Remote Work Guidelines",
            "content": "Training example only. Consult your agency for its actual remote work policy.",
            "summary": "Fictional employment agency remote work example.",
            "agency": "esd",
            "classification": "public",
            "allowed_groups": [],
            "keywords": ["remote work", "telework", "state employees", "guidelines"],
            "publication_date": "2024-02-01T00:00:00",
            "version": "1.0",
            "document_type": "guideline",
            "source_url": "",
        },
        {
            "id": "doh-001",
            "title": "Fictional Remote Work Safety Example",
            "content": "Training example only, not a Washington health or safety standard.",
            "summary": "Fictional remote work safety example.",
            "agency": "doh",
            "classification": "public",
            "allowed_groups": [],
            "keywords": ["health", "safety", "ergonomics", "remote work"],
            "publication_date": "2024-01-20T00:00:00",
            "version": "1.0",
            "document_type": "guideline",
            "source_url": "",
        },
        {
            "id": "dshs-001",
            "title": "Basic Food Benefits",
            "content": "Consult DSHS for current Basic Food program and application information.",
            "summary": "Official Washington Basic Food information.",
            "agency": "dshs",
            "classification": "public",
            "allowed_groups": [],
            "keywords": ["public assistance", "basic food", "SNAP", "benefits"],
            "publication_date": None,
            "version": None,
            "document_type": "policy",
            "source_url": "https://www.dshs.wa.gov/family-food-and-housing-services/food-assistance/basic-food-benefits",
        },
        {
            "id": "des-001",
            "title": "Fictional Procurement Procedures",
            "content": "Training example only. Consult DES and your agency for actual procurement guidance.",
            "summary": "Fictional procurement example.",
            "agency": "des",
            "classification": "internal",
            "allowed_groups": ["DES_Staff", "AllAgencies_Admin"],
            "keywords": ["procurement", "bidding", "contracts", "purchasing"],
            "publication_date": "2024-02-15T00:00:00",
            "version": "4.0",
            "document_type": "procedure",
            "source_url": "",
        },
        {
            "id": "dol-002",
            "title": "Fictional Confidential Licensing Example",
            "content": "Fictional document used to demonstrate simulated permission filtering.",
            "summary": "Fictional confidential licensing example.",
            "agency": "dol",
            "classification": "confidential",
            "allowed_groups": ["DOL_Admin"],
            "keywords": ["license renewal", "security", "fraud detection", "procedures"],
            "publication_date": "2024-01-10T00:00:00",
            "version": "5.0",
            "document_type": "procedure",
            "source_url": "",
        },
        {
            "id": "esd-002",
            "title": "Fictional Unemployment Claims Example",
            "content": "Fictional document used to demonstrate simulated permission filtering.",
            "summary": "Fictional unemployment claims example.",
            "agency": "esd",
            "classification": "restricted",
            "allowed_groups": ["ESD_Manager", "ESD_Admin"],
            "keywords": ["unemployment", "claims", "benefits", "appeals"],
            "publication_date": "2024-02-20T00:00:00",
            "version": "2.0",
            "document_type": "guideline",
            "source_url": "",
        },
        {
            "id": "doh-002",
            "title": "Fictional Healthcare Facility Example",
            "content": "Fictional document used to demonstrate simulated permission filtering.",
            "summary": "Fictional healthcare facility example.",
            "agency": "doh",
            "classification": "internal",
            "allowed_groups": ["DOH_Staff", "DOH_Manager"],
            "keywords": ["inspection", "healthcare", "facilities", "standards"],
            "publication_date": "2024-03-15T00:00:00",
            "version": "1.5",
            "document_type": "standard",
            "source_url": "",
        },
        {
            "id": "dol-003",
            "title": "Renew driver license",
            "content": "Consult the Washington Department of Licensing for current renewal information.",
            "summary": "Official Washington driver license renewal guidance.",
            "agency": "dol",
            "classification": "public",
            "allowed_groups": [],
            "keywords": ["driver", "license", "renewal"],
            "publication_date": None,
            "version": None,
            "document_type": "webpage",
            "source_url": "https://dol.wa.gov/driver-licenses-and-permits/renew-or-replace-driver-license/renew-driver-license",
        },
    ]

    def __init__(self):
        """Initialize mock search engine."""
        super().__init__()
        self._documents = {doc["id"]: doc for doc in self.MOCK_DOCUMENTS}
        logger.info("Mock search engine initialized with sample documents")

    async def search(
        self,
        query: SearchQuery,
        security_filter: str = "",
    ) -> SearchResponse:
        """Execute mock search."""
        start_time = time.time()

        # Filter documents by agencies if specified
        agencies = query.agencies or list(Agency)
        agency_values = [a.value for a in agencies]

        # Simple text search
        search_terms = query.query.lower().split()
        results = []

        for doc in self.MOCK_DOCUMENTS:
            # Filter by agency
            if doc["agency"] not in agency_values:
                continue

            # Calculate relevance score based on term matches
            score = self._calculate_relevance(doc, search_terms)
            if score > 0:
                results.append((doc, score))

        # Sort by relevance
        results.sort(key=lambda x: x[1], reverse=True)

        # Apply pagination
        total_results = len(results)
        start_idx = (query.page - 1) * query.page_size
        end_idx = start_idx + query.page_size
        page_results = results[start_idx:end_idx]

        # Convert to SearchResult objects
        search_results = []
        for doc, score in page_results:
            citation = self.citation_builder.build_citation_from_search_hit(doc)
            snippet = self._generate_snippet(doc["content"], search_terms)

            search_results.append(
                SearchResult(
                    document_id=doc["id"],
                    title=doc["title"],
                    agency=Agency(doc["agency"]),
                    relevance_score=min(score / 10, 1.0),  # Normalize score
                    snippet=snippet if query.include_snippets else "",
                    publication_date=(
                        datetime.fromisoformat(doc["publication_date"])
                        if doc["publication_date"] else None
                    ),
                    document_type=doc["document_type"],
                    citation=citation,
                )
            )

        processing_time = int((time.time() - start_time) * 1000)
        total_pages = (total_results + query.page_size - 1) // query.page_size

        # Generate suggestions if no results
        suggestions = []
        if not search_results:
            suggestions = self._generate_suggestions(query.query)

        return SearchResponse(
            query_id=uuid4(),
            query=query.query,
            results=search_results,
            total_results=total_results,
            page=query.page,
            page_size=query.page_size,
            total_pages=total_pages,
            agencies_searched=agencies,
            processing_time_ms=processing_time,
            suggestions=suggestions,
        )

    def _calculate_relevance(self, doc: dict, search_terms: list[str]) -> float:
        """Calculate relevance score for a document."""
        score = 0.0
        searchable_text = (
            f"{doc['title']} {doc['content']} {doc['summary']} "
            f"{' '.join(doc['keywords'])}"
        ).lower()

        for term in search_terms:
            # Title match (highest weight)
            if term in doc["title"].lower():
                score += 5.0
            # Keyword match
            if any(term in kw.lower() for kw in doc["keywords"]):
                score += 3.0
            # Content match
            if term in doc["content"].lower():
                score += 1.0
            # Summary match
            if term in doc["summary"].lower():
                score += 2.0

        return score

    def _generate_snippet(self, content: str, search_terms: list[str]) -> str:
        """Generate a highlighted snippet from content."""
        # Find the first occurrence of any search term
        content_lower = content.lower()
        best_pos = len(content)

        for term in search_terms:
            pos = content_lower.find(term)
            if pos != -1 and pos < best_pos:
                best_pos = pos

        # Extract snippet around the match
        start = max(0, best_pos - 50)
        end = min(len(content), best_pos + 150)
        snippet = content[start:end]

        # Add ellipsis if truncated
        if start > 0:
            snippet = "..." + snippet
        if end < len(content):
            snippet = snippet + "..."

        # Highlight search terms
        for term in search_terms:
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            snippet = pattern.sub(f"**{term}**", snippet)

        return snippet

    def _generate_suggestions(self, query: str) -> list[str]:
        """Generate search suggestions for empty results."""
        suggestions = []

        # Check for common misspellings or alternatives
        query_lower = query.lower()

        if "remote" in query_lower:
            suggestions.append("Try 'telework' or 'work from home'")
        if "license" in query_lower:
            suggestions.append("Try 'driver license' or 'permit'")
        if "benefit" in query_lower:
            suggestions.append("Try 'public assistance' or 'eligibility'")

        if not suggestions:
            suggestions = [
                "Try using different keywords",
                "Broaden your search to more agencies",
                "Check spelling of search terms",
            ]

        return suggestions[:3]

    async def get_document(self, document_id: str) -> Optional[dict]:
        """Get a document by ID."""
        return self._documents.get(document_id)

    async def index_document(self, document: dict, agency: Agency) -> bool:
        """Index a new document."""
        doc_id = document.get("id", str(uuid4()))
        document["id"] = doc_id
        document["agency"] = agency.value
        self._documents[doc_id] = document
        logger.info(f"Indexed document {doc_id} for agency {agency.value}")
        return True


def get_search_engine() -> BaseSearchEngine:
    """Get the appropriate search engine based on settings."""
    settings = get_settings()
    if settings.use_mock_services:
        return MockSearchEngine()
    return SearchEngine()
