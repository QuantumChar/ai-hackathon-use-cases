"""Document models for Inter-Agency Knowledge Hub."""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from .enums import Agency, DocumentClassification


class DocumentCitation(BaseModel):
    """Citation metadata for a training example, not proof of compliance."""

    document_id: str = Field(..., description="Unique document identifier")
    title: str = Field(..., description="Document title")
    agency: Agency = Field(..., description="Source agency")
    publication_date: Optional[datetime] = Field(default=None, description="Original publication date, if known")
    version: Optional[str] = Field(default=None, description="Document version, if known")
    direct_url: str = Field(..., description="Direct link to original document")
    citation_format: str = Field(
        default="",
        description="Formatted citation string",
    )

    def model_post_init(self, __context) -> None:
        """Generate citation format after initialization."""
        if not self.citation_format:
            published = (
                f"Published {self.publication_date.strftime('%B %d, %Y')}."
                if self.publication_date else "Publication date not provided."
            )
            source = self.direct_url or "Source URL not provided"
            version = f"Version {self.version}." if self.version else "Version not provided."
            self.citation_format = (
                f"{self.agency.full_name}. \"{self.title}.\" "
                f"{version} "
                f"{published} "
                f"Retrieved from {source}"
            )


class IndexedDocument(BaseModel):
    """Document indexed in Azure AI Search with permission metadata."""

    id: UUID = Field(default_factory=uuid4, description="Unique document ID")
    title: str = Field(..., description="Document title")
    content: str = Field(..., description="Full document content")
    summary: str = Field(default="", description="Document summary")
    agency: Agency = Field(..., description="Source agency")
    classification: DocumentClassification = Field(
        default=DocumentClassification.PUBLIC,
        description="Document classification level",
    )
    allowed_groups: list[str] = Field(
        default_factory=list,
        description="Entra ID groups allowed to access this document",
    )
    keywords: list[str] = Field(
        default_factory=list,
        description="Document keywords for search",
    )
    publication_date: Optional[datetime] = Field(
        default=None,
        description="Document publication date, if known",
    )
    last_updated: datetime = Field(
        default_factory=datetime.now,
        description="Last update timestamp",
    )
    version: Optional[str] = Field(default=None, description="Document version, if known")
    document_type: str = Field(default="policy", description="Type of document")
    source_url: str = Field(default="", description="Original document URL")
    embedding_vector: Optional[list[float]] = Field(
        default=None,
        description="Document embedding for semantic search",
    )

    @property
    def citation(self) -> DocumentCitation:
        """Generate citation for this document."""
        return DocumentCitation(
            document_id=str(self.id),
            title=self.title,
            agency=self.agency,
            publication_date=self.publication_date,
            version=self.version,
            direct_url=self.source_url,
        )

    def to_search_document(self) -> dict:
        """Convert to Azure AI Search document format."""
        return {
            "id": str(self.id),
            "title": self.title,
            "content": self.content,
            "summary": self.summary,
            "agency": self.agency.value,
            "classification": self.classification.value,
            "allowed_groups": self.allowed_groups,
            "keywords": self.keywords,
            "publication_date": self.publication_date.isoformat() if self.publication_date else None,
            "last_updated": self.last_updated.isoformat(),
            "version": self.version,
            "document_type": self.document_type,
            "source_url": self.source_url,
        }
