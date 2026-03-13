import logging
from datetime import datetime
from typing import Dict, Any

from langgraph.graph import StateGraph, END

from ..core.models import FeedbackState, FeedbackRecord, PriorityUpdateResult
from ..core.ai_classifier import AIClassificationService
from ..database.manager import DatabaseManager
from ..core.config import config

logger = logging.getLogger(__name__)


class FeedbackProcessingWorkflow:
    """
    Advanced LangGraph-based workflow for processing customer feedback.
    
    This class orchestrates the entire feedback processing pipeline using LangGraph,
    providing a robust, state-managed approach to feedback classification and priority assignment.
    """
    
    def __init__(self):
        """Initialize the feedback processing workflow."""
        self.ai_classifier = AIClassificationService()
        self.db_manager = DatabaseManager()
        self.graph = self._build_graph()
        logger.info("Feedback Processing Workflow initialized")
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow with all processing nodes.
        
        Returns:
            Configured StateGraph instance
        """
        try:
            workflow = StateGraph(FeedbackState)
            
            workflow.add_node("classify_feedback", self._classify_feedback_node)
            workflow.add_node("check_priority", self._check_priority_node)
            workflow.add_node("store_feedback", self._store_feedback_node)
            workflow.add_node("handle_error", self._handle_error_node)
            
            workflow.set_entry_point("classify_feedback")
            
            workflow.add_conditional_edges(
                "classify_feedback",
                self._should_continue_after_classification,
                {
                    "continue": "check_priority",
                    "error": "handle_error"
                }
            )
            
            workflow.add_conditional_edges(
                "check_priority",
                self._should_continue_after_priority_check,
                {
                    "continue": "store_feedback",
                    "error": "handle_error"
                }
            )
            
            workflow.add_edge("store_feedback", END)
            workflow.add_edge("handle_error", END)
            
            logger.info("LangGraph workflow built successfully")
            return workflow.compile()
            
        except Exception as e:
            logger.error(f"Failed to build workflow graph: {e}")
            raise
    
    def _classify_feedback_node(self, state: FeedbackState) -> Dict[str, Any]:
        """
        Node for classifying feedback using AI.
        
        Args:
            state: Current feedback state
            
        Returns:
            Updated state with classification results
        """
        try:
            logger.info("Starting feedback classification")
            
            if not state.get("input"):
                raise ValueError("No input feedback provided")
            
            classification_result = self.ai_classifier.classify_feedback(state["input"])
            
            updated_state = {
                **state,
                "category": classification_result.category,
                "confidence_score": classification_result.confidence_score,
                "processing_timestamp": datetime.now().isoformat(),
                "error_message": None
            }
            
            logger.info(
                f"Feedback classified as {classification_result.category} "
                f"with confidence {classification_result.confidence_score:.3f}"
            )
            
            return updated_state
            
        except Exception as e:
            error_msg = f"Classification failed: {str(e)}"
            logger.error(error_msg)
            
            return {
                **state,
                "category": "General",
                "confidence_score": 0.0,
                "error_message": error_msg,
                "processing_timestamp": datetime.now().isoformat()
            }
    
    def _check_priority_node(self, state: FeedbackState) -> Dict[str, Any]:
        """
        Node for checking and updating priority based on feedback history.
        
        Args:
            state: Current feedback state
            
        Returns:
            Updated state with priority information
        """
        try:
            logger.info("Checking priority status")
            
            category = state.get("category")
            if not category:
                raise ValueError("No category available for priority check")
            
            priority_result = self._evaluate_priority(category)
            
            updated_state = {
                **state,
                "priority": priority_result.new_priority,
                "error_message": None
            }
            
            logger.info(
                f"Priority determined as {priority_result.new_priority}. "
                f"Reason: {priority_result.reason}"
            )
            
            return updated_state
            
        except Exception as e:
            error_msg = f"Priority check failed: {str(e)}"
            logger.error(error_msg)
            
            return {
                **state,
                "priority": "Normal",
                "error_message": error_msg
            }
    
    def _store_feedback_node(self, state: FeedbackState) -> Dict[str, Any]:
        """
        Node for storing feedback in the database.
        
        Args:
            state: Current feedback state
            
        Returns:
            Updated state with storage results
        """
        try:
            logger.info("Storing feedback in database")
            
            feedback_record = FeedbackRecord(
                user_feedback=state["input"],
                category=state["category"],
                priority=state["priority"],
                confidence_score=state["confidence_score"],
                timestamp=datetime.now()
            )
            
            feedback_id = self.db_manager.insert_feedback(feedback_record)
            
            updated_state = {
                **state,
                "feedback_id": feedback_id,
                "error_message": None
            }
            
            logger.info(f"Feedback stored successfully with ID: {feedback_id}")
            return updated_state
            
        except Exception as e:
            error_msg = f"Failed to store feedback: {str(e)}"
            logger.error(error_msg)
            
            return {
                **state,
                "error_message": error_msg
            }
    
    def _handle_error_node(self, state: FeedbackState) -> Dict[str, Any]:
        """
        Node for handling errors in the workflow.
        
        Args:
            state: Current feedback state
            
        Returns:
            State with error handling completed
        """
        error_message = state.get("error_message", "Unknown error occurred")
        logger.error(f"Workflow error handled: {error_message}")
        
        return {
            **state,
            "category": state.get("category", "General"),
            "priority": state.get("priority", "Normal"),
            "confidence_score": state.get("confidence_score", 0.0)
        }
    
    def _should_continue_after_classification(self, state: FeedbackState) -> str:
        """
        Conditional edge function to determine next step after classification.
        
        Args:
            state: Current feedback state
            
        Returns:
            Next step identifier
        """
        if state.get("error_message") or not state.get("category"):
            return "error"
        return "continue"
    
    def _should_continue_after_priority_check(self, state: FeedbackState) -> str:
        """
        Conditional edge function to determine next step after priority check.
        
        Args:
            state: Current feedback state
            
        Returns:
            Next step identifier
        """
        if state.get("error_message") or not state.get("priority"):
            return "error"
        return "continue"
    
    def _evaluate_priority(self, category: str) -> PriorityUpdateResult:
        """
        Evaluate priority based on feedback category and history.
        
        Args:
            category: The feedback category
            
        Returns:
            PriorityUpdateResult with priority evaluation
        """
        try:
            # Critical feedback gets immediate Top Priority regardless of count
            if category == "Critical":
                negative_critical_count = self.db_manager.get_negative_critical_count()
                return PriorityUpdateResult(
                    new_priority="Top Priority",
                    negative_critical_count=negative_critical_count,
                    priority_changed=True,
                    reason="Critical feedback automatically receives Top Priority status"
                )
            
            # Negative feedback gets Top Priority if threshold is exceeded
            elif category == "Negative":
                negative_critical_count = self.db_manager.get_negative_critical_count()
                
                if negative_critical_count >= config.priority_threshold:
                    return PriorityUpdateResult(
                        new_priority="Top Priority",
                        negative_critical_count=negative_critical_count,
                        priority_changed=True,
                        reason=f"Negative feedback count ({negative_critical_count}) "
                               f"exceeds threshold ({config.priority_threshold})"
                    )
                else:
                    return PriorityUpdateResult(
                        new_priority="Normal",
                        negative_critical_count=negative_critical_count,
                        priority_changed=False,
                        reason=f"Negative feedback count ({negative_critical_count}) "
                               f"below threshold ({config.priority_threshold})"
                    )
            
            # Positive and General feedback remain Normal priority
            else:
                return PriorityUpdateResult(
                    new_priority="Normal",
                    negative_critical_count=0,
                    priority_changed=False,
                    reason=f"Category '{category}' does not trigger priority elevation"
                )
                
        except Exception as e:
            logger.error(f"Priority evaluation failed: {e}")
            return PriorityUpdateResult(
                new_priority="Normal",
                negative_critical_count=0,
                priority_changed=False,
                reason=f"Priority evaluation failed: {str(e)}"
            )
    
    def process_feedback(self, feedback_text: str) -> Dict[str, Any]:
        """
        Process a single feedback entry through the complete workflow.
        
        Args:
            feedback_text: The customer feedback to process
            
        Returns:
            Final state after processing
        """
        try:
            logger.info(f"Processing feedback: {feedback_text[:100]}...")
            
            initial_state: FeedbackState = {
                "input": feedback_text,
                "category": None,
                "priority": None,
                "confidence_score": None,
                "processing_timestamp": None,
                "feedback_id": None,
                "error_message": None
            }
            
            final_state = self.graph.invoke(initial_state)
            
            logger.info("Feedback processing completed successfully")
            return final_state
            
        except Exception as e:
            logger.error(f"Feedback processing failed: {e}")
            return {
                "input": feedback_text,
                "category": "General",
                "priority": "Normal",
                "confidence_score": 0.0,
                "processing_timestamp": datetime.now().isoformat(),
                "feedback_id": None,
                "error_message": str(e)
            }
    
    def get_workflow_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the workflow processing.
        
        Returns:
            Dictionary with workflow statistics
        """
        try:
            db_stats = self.db_manager.get_feedback_statistics()
            
            workflow_stats = {
                "database_statistics": db_stats,
                "workflow_configuration": {
                    "priority_threshold": config.priority_threshold,
                    "ai_model": config.model_name,
                    "classification_temperature": config.classification_temperature
                },
                "workflow_status": "Active"
            }
            
            return workflow_stats
            
        except Exception as e:
            logger.error(f"Failed to get workflow statistics: {e}")
            return {
                "error": str(e),
                "workflow_status": "Error"
            }
