"""
Foundry IQ Knowledge Base client for Constituent Services Agent.

Provides RAG-based document retrieval using Azure AI Foundry IQ.
Includes mock implementation for offline development.
"""

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from uuid import uuid4

logger = logging.getLogger(__name__)


@dataclass
class RetrievalResult:
    """Result from knowledge base retrieval."""

    source_id: str
    title: str
    agency: str
    content: str
    url: str
    relevance_score: float
    quote: str


@dataclass
class AgentResponse:
    """Response from the knowledge base agent."""

    answer: str
    citations: list[RetrievalResult]
    confidence: float
    model_version: str
    token_count_input: int
    token_count_output: int


class BaseFoundryIQKnowledgeBase(ABC):
    """Abstract base class for Foundry IQ knowledge base."""

    @abstractmethod
    async def query(
        self,
        question: str,
        conversation_history: Optional[list[dict]] = None,
        max_citations: int = 5,
    ) -> AgentResponse:
        """
        Query the knowledge base with a question.

        Args:
            question: User's question
            conversation_history: Previous messages for context
            max_citations: Maximum citations to return

        Returns:
            AgentResponse with answer, citations, and metadata
        """
        pass


class MockFoundryIQKnowledgeBase(BaseFoundryIQKnowledgeBase):
    """
    Mock implementation for offline development.

    Returns pre-defined responses for common queries.
    """

    # Mock knowledge base with sample responses
    MOCK_RESPONSES = {
        "snap": {
            "answer": (
                "Washington calls its SNAP food assistance program Basic Food. "
                "See the Washington Department of Social and Health Services "
                "for current application options and requirements. This training "
                "example cannot determine your eligibility."
            ),
            "citations": [
                {
                    "title": "Basic Food Benefits",
                    "agency": "Washington Department of Social and Health Services",
                    "url": "https://www.dshs.wa.gov/family-food-and-housing-services/food-assistance/basic-food-benefits",
                    "quote": "",
                    "relevance": 0.95,
                },
            ],
            "confidence": 0.92,
        },
        "driver_license": {
            "answer": (
                "For Washington driver's license renewal, start with the "
                "Washington State Department of Licensing's official guidance. "
                "Check the current requirements and available renewal options "
                "there; this training example cannot determine your eligibility."
            ),
            "citations": [
                {
                    "title": "Renew driver license",
                    "agency": "Washington Department of Licensing",
                    "url": "https://dol.wa.gov/driver-licenses-and-permits/renew-or-replace-driver-license/renew-driver-license",
                    "quote": "",
                    "relevance": 0.94,
                },
            ],
            "confidence": 0.90,
        },
        "unemployment": {
            "answer": (
                "For Washington unemployment benefits, consult the Employment "
                "Security Department's application guidance. This training "
                "example cannot check a claim or determine eligibility."
            ),
            "citations": [
                {
                    "title": "Applying for unemployment benefits",
                    "agency": "Washington Employment Security Department",
                    "url": "https://esd.wa.gov/get-financial-help/unemployment-benefits/applying-unemployment-benefits",
                    "quote": "",
                    "relevance": 0.93,
                },
            ],
            "confidence": 0.88,
        },
        "medicaid": {
            "answer": (
                "Washington Apple Health is Medicaid coverage. Consult the "
                "Washington Health Care Authority for current application and "
                "renewal options. This training example cannot determine eligibility."
            ),
            "citations": [
                {
                    "title": "Apply for or renew coverage",
                    "agency": "Washington Health Care Authority",
                    "url": "https://www.hca.wa.gov/free-or-low-cost-health-care/apply-or-renew-coverage",
                    "quote": "",
                    "relevance": 0.91,
                },
            ],
            "confidence": 0.75,  # Lower confidence triggers eligibility disclaimer
        },
    }

    DEFAULT_RESPONSE = {
        "answer": (
            "I don't have specific information about that topic in my knowledge base. "
            "For the most accurate and up-to-date information, I recommend:\n\n"
            "1. Visiting WA.gov for general state services\n"
            "2. Contacting the relevant Washington agency directly\n\n"
            "Check that agency's official website for contact information."
        ),
        "citations": [],
        "confidence": 0.3,  # Low confidence triggers escalation offer
    }

    async def query(
        self,
        question: str,
        conversation_history: Optional[list[dict]] = None,
        max_citations: int = 5,
    ) -> AgentResponse:
        """
        Query mock knowledge base.

        Matches question keywords to pre-defined responses.
        """
        question_lower = question.lower()

        # Find matching response
        response_data = None
        if "driver" in question_lower and "license" in question_lower:
            response_data = self.MOCK_RESPONSES["driver_license"]
        elif "basic food" in question_lower:
            response_data = self.MOCK_RESPONSES["snap"]
        elif "apple health" in question_lower:
            response_data = self.MOCK_RESPONSES["medicaid"]
        for keyword, data in self.MOCK_RESPONSES.items():
            if response_data is not None:
                break
            if keyword in question_lower:
                response_data = data
                break

        if not response_data:
            response_data = self.DEFAULT_RESPONSE

        # Build citations
        citations = []
        for i, cite_data in enumerate(response_data.get("citations", [])[:max_citations]):
            citations.append(
                RetrievalResult(
                    source_id=str(uuid4()),
                    title=cite_data["title"],
                    agency=cite_data["agency"],
                    content="",  # Not needed for mock
                    url=cite_data["url"],
                    relevance_score=cite_data["relevance"],
                    quote=cite_data["quote"],
                )
            )

        return AgentResponse(
            answer=response_data["answer"],
            citations=citations,
            confidence=response_data["confidence"],
            model_version="mock-gpt-4",
            token_count_input=len(question.split()),
            token_count_output=len(response_data["answer"].split()),
        )


class FoundryIQKnowledgeBase(BaseFoundryIQKnowledgeBase):
    """
    Real implementation using Azure AI Projects SDK.

    Uses Foundry IQ for agentic RAG with citation tracking.
    """

    def __init__(self, connection_string: Optional[str] = None):
        """
        Initialize Foundry IQ client.

        Args:
            connection_string: Azure AI Project connection string
        """
        self.connection_string = connection_string
        self._client = None
        self._initialized = False

    async def _initialize(self):
        """Lazy initialization of Azure AI client."""
        if self._initialized:
            return

        try:
            from azure.ai.projects import AIProjectClient
            from azure.identity import DefaultAzureCredential

            self._client = AIProjectClient.from_connection_string(
                conn_str=self.connection_string,
                credential=DefaultAzureCredential(),
            )
            self._initialized = True
            logger.info("Foundry IQ client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Foundry IQ client: {e}")
            raise

    async def query(
        self,
        question: str,
        conversation_history: Optional[list[dict]] = None,
        max_citations: int = 5,
    ) -> AgentResponse:
        """
        Query Foundry IQ knowledge base.

        Uses Azure AI Foundry IQ for RAG-based retrieval and response generation.
        """
        await self._initialize()

        # Build messages with conversation history
        messages = []
        if conversation_history:
            for msg in conversation_history[-10:]:  # Last 10 messages for context
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", ""),
                })
        messages.append({"role": "user", "content": question})

        try:
            # Note: This is a simplified implementation
            # Real implementation would use Foundry IQ specific APIs
            response = await self._client.inference.chat.complete(
                model="gpt-4",
                messages=messages,
            )

            # Parse response and extract citations
            # In real implementation, Foundry IQ provides structured citations
            answer = response.choices[0].message.content
            citations = []  # Would be populated from Foundry IQ response

            return AgentResponse(
                answer=answer,
                citations=citations,
                confidence=0.8,  # Would be computed from model response
                model_version=response.model,
                token_count_input=response.usage.prompt_tokens,
                token_count_output=response.usage.completion_tokens,
            )

        except Exception as e:
            logger.error(f"Foundry IQ query failed: {e}")
            raise
