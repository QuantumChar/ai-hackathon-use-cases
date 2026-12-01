from typing import Annotated

from semantic_kernel.functions import kernel_function


class SchedulingPlugin:
    """Illustrative scheduling plugin; it does not connect to an agency."""

    def __init__(self):
        self.mock_appointments = [
            {"id": "training-1", "service": "Building Permit Application"},
            {"id": "training-2", "service": "Business License Renewal"},
        ]

    @kernel_function(
        description="Show fictional appointment examples, not live availability",
        name="check_availability",
    )
    def check_availability(
        self,
        service: Annotated[str, "Service to look up in the fictional training examples"],
    ) -> str:
        matches = [
            item for item in self.mock_appointments
            if service.lower() in item["service"].lower()
        ]
        notice = (
            "Training simulation only: no real appointment system is connected. "
            "Check the relevant agency's official website for actual availability."
        )
        if not matches:
            return f"{notice} No fictional example matches '{service}'."
        examples = ", ".join(item["service"] for item in matches)
        return f"{notice} Fictional examples: {examples}."

    @kernel_function(
        description="Explain that scheduling information is simulated",
        name="scheduling_info",
    )
    def scheduling_info(
        self,
        query: Annotated[str, "Question about scheduling or appointments"],
    ) -> str:
        return (
            "Training simulation only: this prototype cannot schedule appointments "
            "or verify hours, requirements, or availability. Consult the relevant "
            "agency's official website."
        )

    @kernel_function(
        description="List fictional scheduling examples",
        name="list_schedulable_services",
    )
    def list_schedulable_services(self) -> str:
        services = ", ".join(item["service"] for item in self.mock_appointments)
        return f"Fictional training examples only, not bookable services: {services}."
