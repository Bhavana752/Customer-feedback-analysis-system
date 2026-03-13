import os
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv


class Config:
    """
    Centralized configuration management for the feedback classification system.
    
    This class handles all configuration settings, environment variables,
    and provides a single source of truth for application settings.
    """
    
    def __init__(self):
        """Initialize configuration by loading environment variables."""
        load_dotenv()
        self._validate_required_config()
    
    @property
    def google_api_key(self) -> str:
        """Google Gemini API key for AI classification."""
        return os.getenv("GOOGLE_API_KEY", "")
    
    @property
    def langsmith_api_key(self) -> Optional[str]:
        """LangSmith API key for tracing and monitoring."""
        return os.getenv("LANGSMITH_API_KEY")
    
    @property
    def langsmith_project(self) -> Optional[str]:
        """LangSmith project name for organizing traces."""
        return os.getenv("LANGSMITH_PROJECT")
    
    @property
    def langsmith_endpoint(self) -> str:
        """LangSmith endpoint URL."""
        return os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
    
    @property
    def langsmith_tracing_enabled(self) -> bool:
        """Whether LangSmith tracing is enabled."""
        return os.getenv("LANGSMITH_TRACING", "false").lower() == "true"
    
    @property
    def database_path(self) -> str:
        """Path to the SQLite database file."""
        base_path = Path(__file__).parent.parent.parent / "data"
        base_path.mkdir(exist_ok=True)
        return str(base_path / "feedback.db")
    
    @property
    def model_name(self) -> str:
        """Google Gemini model name for classification."""
        return "gemini-2.5-flash"
    
    @property
    def classification_temperature(self) -> float:
        """Temperature setting for AI model to control randomness."""
        return 0.1
    
    @property
    def max_tokens(self) -> int:
        """Maximum tokens for AI model responses."""
        return 1000
    
    @property
    def priority_threshold(self) -> int:
        """Threshold for negative/critical feedback count to trigger top priority."""
        return 3
    
    @property
    def streamlit_config(self) -> dict:
        """Configuration settings for Streamlit UI."""
        return {
            "page_title": "Customer Feedback Classification System",
            "page_icon": "📊",
            "layout": "wide",
            "initial_sidebar_state": "expanded"
        }
    
    def _validate_required_config(self) -> None:
        """Validate that all required configuration values are present."""
        required_vars = ["GOOGLE_API_KEY"]
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        
        if missing_vars:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_vars)}. "
                f"Please ensure these are set in your .env file."
            )
    
    def get_classification_prompt_template(self) -> str:
        """Get the prompt template for AI classification."""
        return """
        You are an expert customer feedback classifier. Analyze the following customer feedback and classify it into one of these categories:
        
        1. **Critical**: Feedback expressing extreme dissatisfaction, anger, or indicating serious issues that could damage the business reputation. Examples include words like "angry", "worst", "terrible", "pathetic", "hate", "awful", "disgusting", "never again", "cancel", "refund immediately".
        
        2. **Negative**: Feedback expressing dissatisfaction or problems but not extremely severe. Examples include words like "delay", "slow", "bad", "not satisfied", "disappointed", "poor", "issues", "problems", "unhappy".
        
        3. **Positive**: Feedback expressing satisfaction, happiness, or praise. Examples include words like "good", "excellent", "satisfied", "great", "amazing", "love", "perfect", "wonderful", "fantastic", "recommend".
        
        4. **General**: Feedback that is neutral, informational, or doesn't clearly fit into the above categories. This includes questions, suggestions, or neutral observations.
        
        Customer Feedback: "{feedback}"
        
        Please respond with:
        1. Category: [One of: Critical, Negative, Positive, General]
        2. Confidence: [A number between 0.0 and 1.0]
        3. Reasoning: [Brief explanation of your classification decision]
        
        Format your response as:
        Category: [category]
        Confidence: [confidence_score]
        Reasoning: [reasoning]
        """


config = Config()
