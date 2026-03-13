import logging
import re
from typing import Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

from ..core.models import ClassificationResult
from ..core.config import config

logger = logging.getLogger(__name__)


class AIClassificationService:
    """
    Advanced AI-powered feedback classification service using Google Gemini.
    
    This service leverages Google's Gemini AI model to provide intelligent,
    context-aware classification of customer feedback with confidence scoring.
    """
    
    def __init__(self):
        """Initialize the AI classification service with Google Gemini."""
        try:
            self.llm = ChatGoogleGenerativeAI(
                model=config.model_name,
                google_api_key=config.google_api_key,
                temperature=config.classification_temperature,
                max_tokens=config.max_tokens,
                convert_system_message_to_human=True
            )
            logger.info("AI Classification Service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AI Classification Service: {e}")
            raise
    
    def classify_feedback(self, feedback_text: str) -> ClassificationResult:
        """
        Classify customer feedback using AI with advanced prompt engineering.
        
        Args:
            feedback_text: The customer feedback text to classify
            
        Returns:
            ClassificationResult containing category, confidence, and reasoning
        """
        if not feedback_text or not feedback_text.strip():
            logger.warning("Empty feedback text provided")
            return ClassificationResult(
                category="General",
                confidence_score=1.0,
                reasoning="Empty or whitespace-only feedback classified as General"
            )
        
        try:
            prompt = config.get_classification_prompt_template().format(feedback=feedback_text.strip())
            
            logger.debug(f"Classifying feedback: {feedback_text[:100]}...")
            
            response = self.llm.invoke([HumanMessage(content=prompt)])
            response_text = response.content
            
            classification_result = self._parse_ai_response(response_text, feedback_text)
            
            logger.info(
                f"Feedback classified as {classification_result.category} "
                f"with confidence {classification_result.confidence_score:.3f}"
            )
            
            return classification_result
            
        except Exception as e:
            logger.error(f"AI classification failed for feedback: {e}")
            return self._fallback_classification(feedback_text)
    
    def _parse_ai_response(self, response_text: str, original_feedback: str) -> ClassificationResult:
        """
        Parse the AI response to extract classification information.
        
        Args:
            response_text: The raw response from the AI model
            original_feedback: The original feedback text for fallback classification
            
        Returns:
            ClassificationResult with parsed information
        """
        try:
            category_match = re.search(r'Category:\s*(\w+)', response_text, re.IGNORECASE)
            confidence_match = re.search(r'Confidence:\s*([\d.]+)', response_text, re.IGNORECASE)
            reasoning_match = re.search(r'Reasoning:\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE | re.DOTALL)
            
            category = None
            if category_match:
                category_raw = category_match.group(1).strip().title()
                if category_raw in ["Positive", "Negative", "Critical", "General"]:
                    category = category_raw
            
            confidence_score = 0.8
            if confidence_match:
                try:
                    confidence_score = float(confidence_match.group(1))
                    confidence_score = max(0.0, min(1.0, confidence_score))
                except (ValueError, IndexError):
                    confidence_score = 0.8
            
            reasoning = "AI-based classification"
            if reasoning_match:
                reasoning = reasoning_match.group(1).strip()
            
            if not category:
                logger.warning("Could not parse category from AI response, using fallback")
                return self._fallback_classification(original_feedback)
            
            return ClassificationResult(
                category=category,
                confidence_score=confidence_score,
                reasoning=reasoning
            )
            
        except Exception as e:
            logger.error(f"Failed to parse AI response: {e}")
            return self._fallback_classification(original_feedback)
    
    def _fallback_classification(self, feedback_text: str) -> ClassificationResult:
        """
        Provide fallback classification when AI classification fails.
        
        Uses a rule-based approach as a backup to ensure system reliability.
        
        Args:
            feedback_text: The feedback text to classify
            
        Returns:
            ClassificationResult with fallback classification
        """
        feedback_lower = feedback_text.lower()
        
        critical_keywords = [
            "angry", "worst", "terrible", "pathetic", "hate", "awful", 
            "disgusting", "never again", "cancel", "refund immediately",
            "horrible", "outrageous", "unacceptable", "furious", "livid"
        ]
        
        negative_keywords = [
            "delay", "slow", "bad", "not satisfied", "disappointed", 
            "poor", "issues", "problems", "unhappy", "unsatisfied",
            "frustrated", "annoyed", "inconvenient", "difficult"
        ]
        
        positive_keywords = [
            "good", "excellent", "satisfied", "great", "amazing", 
            "love", "perfect", "wonderful", "fantastic", "recommend",
            "outstanding", "brilliant", "superb", "delighted", "impressed"
        ]
        
        critical_score = sum(1 for keyword in critical_keywords if keyword in feedback_lower)
        negative_score = sum(1 for keyword in negative_keywords if keyword in feedback_lower)
        positive_score = sum(1 for keyword in positive_keywords if keyword in feedback_lower)
        
        if critical_score > 0:
            confidence = min(0.9, 0.5 + (critical_score * 0.1))
            return ClassificationResult(
                category="Critical",
                confidence_score=confidence,
                reasoning=f"Fallback classification: Found {critical_score} critical keywords"
            )
        elif negative_score > positive_score and negative_score > 0:
            confidence = min(0.8, 0.4 + (negative_score * 0.1))
            return ClassificationResult(
                category="Negative",
                confidence_score=confidence,
                reasoning=f"Fallback classification: Found {negative_score} negative keywords"
            )
        elif positive_score > 0:
            confidence = min(0.8, 0.4 + (positive_score * 0.1))
            return ClassificationResult(
                category="Positive",
                confidence_score=confidence,
                reasoning=f"Fallback classification: Found {positive_score} positive keywords"
            )
        else:
            return ClassificationResult(
                category="General",
                confidence_score=0.6,
                reasoning="Fallback classification: No strong sentiment indicators found"
            )
    
    def batch_classify(self, feedback_list: list[str]) -> list[ClassificationResult]:
        """
        Classify multiple feedback entries efficiently.
        
        Args:
            feedback_list: List of feedback texts to classify
            
        Returns:
            List of ClassificationResult objects
        """
        results = []
        for feedback in feedback_list:
            try:
                result = self.classify_feedback(feedback)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to classify feedback in batch: {e}")
                results.append(self._fallback_classification(feedback))
        
        logger.info(f"Batch classification completed for {len(feedback_list)} items")
        return results
