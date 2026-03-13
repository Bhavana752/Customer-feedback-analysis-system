from typing import TypedDict, Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field


class FeedbackState(TypedDict):
    """
    State class for managing feedback data throughout the LangGraph workflow.
    
    This class defines the structure of data that flows through the graph nodes,
    maintaining consistency and type safety across the entire feedback processing pipeline.
    """
    input: str
    category: Optional[Literal["Positive", "Negative", "Critical", "General"]]
    priority: Optional[Literal["Normal", "Top Priority"]]
    confidence_score: Optional[float]
    processing_timestamp: Optional[str]
    feedback_id: Optional[int]
    error_message: Optional[str]


class FeedbackRecord(BaseModel):
    """
    Pydantic model for feedback database records.
    
    Provides validation and serialization for feedback data stored in the database,
    ensuring data integrity and consistent formatting.
    """
    id: Optional[int] = Field(None, description="Unique identifier for the feedback record")
    user_feedback: str = Field(..., description="The actual feedback text from the user")
    category: str = Field(..., description="Classification category of the feedback")
    timestamp: datetime = Field(default_factory=datetime.now, description="When the feedback was submitted")
    priority: str = Field(default="Normal", description="Priority level of the feedback")
    confidence_score: Optional[float] = Field(None, description="AI classification confidence score")
    resolved: Optional[bool] = Field(default=False, description="Whether the feedback issue has been resolved")
    
    class Config:
        from_attributes = True


class ClassificationResult(BaseModel):
    """
    Model for AI classification results.
    
    Encapsulates the output from the AI classification service,
    including the predicted category and confidence metrics.
    """
    category: Literal["Positive", "Negative", "Critical", "General"]
    confidence_score: float = Field(ge=0.0, le=1.0, description="Confidence score between 0 and 1")
    reasoning: Optional[str] = Field(None, description="Explanation of the classification decision")


class PriorityUpdateResult(BaseModel):
    """
    Model for priority update operations.
    
    Tracks the results of priority evaluation and updates,
    providing transparency into the priority assignment logic.
    """
    new_priority: Literal["Normal", "Top Priority"]
    negative_critical_count: int
    priority_changed: bool
    reason: str
