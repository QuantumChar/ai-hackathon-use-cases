"""Unit tests for SearchEngine."""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock

from src.core.search_engine import MockSearchEngine
from src.core.citation_builder import CitationBuilder
from src.models.search import SearchQuery
from src.models.enums import Agency
from src.models.document import IndexedDocument
from src.models.user import UserPermissions
from src.services.search_service import SearchService


@pytest.fixture
def search_engine():
    """Create mock search engine."""
    return MockSearchEngine()


class TestMockSearchEngine:
    """Tests for MockSearchEngine."""

    @pytest.mark.asyncio
    async def test_search_returns_results(self, search_engine):
        """Test that search returns results."""
        query = SearchQuery(query="remote work")
        response = await search_engine.search(query)

        assert response is not None
        assert response.query == "remote work"
        assert response.total_results > 0
        assert len(response.results) > 0

    @pytest.mark.asyncio
    async def test_search_filters_by_agency(self, search_engine):
        """Test search filters by agency."""
        query = SearchQuery(query="remote work", agencies=[Agency.DOL])
        response = await search_engine.search(query)

        for result in response.results:
            assert result.agency == Agency.DOL

    @pytest.mark.asyncio
    async def test_search_pagination(self, search_engine):
        """Test search pagination."""
        query = SearchQuery(query="policy", page=1, page_size=2)
        response = await search_engine.search(query)

        assert response.page == 1
        assert response.page_size == 2
        assert len(response.results) <= 2

    @pytest.mark.asyncio
    async def test_search_includes_snippets(self, search_engine):
        """Test search includes snippets when requested."""
        query = SearchQuery(query="remote work", include_snippets=True)
        response = await search_engine.search(query)

        if response.results:
            assert response.results[0].snippet != ""

    @pytest.mark.asyncio
    async def test_search_no_results_returns_suggestions(self, search_engine):
        """Test empty results include suggestions."""
        query = SearchQuery(query="xyznonexistent123")
        response = await search_engine.search(query)

        assert response.total_results == 0
        assert len(response.suggestions) > 0

    @pytest.mark.asyncio
    async def test_search_results_have_citations(self, search_engine):
        """Test search results include citations."""
        query = SearchQuery(query="remote work")
        response = await search_engine.search(query)

        if response.results:
            result = response.results[0]
            assert result.citation is not None
            assert result.citation.title != ""
            assert result.citation.direct_url == ""
            assert "Source URL not provided" in result.citation.citation_format

    @pytest.mark.asyncio
    async def test_get_document_returns_document(self, search_engine):
        """Test getting a document by ID."""
        doc = await search_engine.get_document("dol-001")

        assert doc is not None
        assert doc["id"] == "dol-001"
        assert doc["agency"] == "dol"

    @pytest.mark.asyncio
    async def test_washington_public_source_has_no_invented_date(self, search_engine):
        response = await search_engine.search(SearchQuery(query="Basic Food"))

        result = next(r for r in response.results if r.agency == Agency.DSHS)
        assert result.citation.direct_url.startswith("https://www.dshs.wa.gov/")
        assert result.publication_date is None
        assert result.citation.version is None
        assert "Publication date not provided" in result.citation.citation_format
        assert "Version not provided" in result.citation.citation_format

    @pytest.mark.asyncio
    async def test_get_document_not_found(self, search_engine):
        """Test getting non-existent document."""
        doc = await search_engine.get_document("nonexistent")

        assert doc is None

    @pytest.mark.asyncio
    async def test_relevance_scoring(self, search_engine):
        """Test results are sorted by relevance."""
        query = SearchQuery(query="remote work policy")
        response = await search_engine.search(query)

        if len(response.results) > 1:
            scores = [r.relevance_score for r in response.results]
            assert scores == sorted(scores, reverse=True)


@pytest.mark.asyncio
async def test_staff_search_filters_fictional_classifications(search_engine):
    service = SearchService(search_engine=search_engine, audit_service=AsyncMock())
    staff = UserPermissions.from_groups("staff", "staff@example.org", ["DOL_Staff"])

    response = await service.search(SearchQuery(query="remote work"), staff)

    assert any(result.document_id == "dol-001" for result in response.results)
    assert all(result.agency == Agency.DOL for result in response.results)


@pytest.mark.asyncio
@pytest.mark.parametrize("document", [None, {"agency": "dol"}])
async def test_search_does_not_return_unverifiable_documents(search_engine, monkeypatch, document):
    monkeypatch.setattr(search_engine, "get_document", AsyncMock(return_value=document))
    service = SearchService(search_engine=search_engine, audit_service=AsyncMock())
    staff = UserPermissions.from_groups("staff", "staff@example.org", ["DOL_Staff"])

    response = await service.search(SearchQuery(query="remote work"), staff)

    assert response.results == []


def test_indexed_document_does_not_invent_citation_metadata():
    document = IndexedDocument(title="Training example", content="Example", agency=Agency.DOL)

    assert document.citation.publication_date is None
    assert document.citation.version is None
    assert document.citation.direct_url == ""
    assert document.to_search_document()["publication_date"] is None


@pytest.mark.parametrize("style", ["chicago", "apa", "mla", "plain"])
def test_citation_styles_identify_missing_source(style):
    document = IndexedDocument(title="Training example", content="Example", agency=Agency.DOL)

    formatted = CitationBuilder().format_citation(document.citation, style)

    assert "Source URL not provided" in formatted
    assert "1.0" not in formatted
