import logging
import csv
import io
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path

from ..database.manager import DatabaseManager
from ..core.models import FeedbackRecord

logger = logging.getLogger(__name__)


class ReportGenerator:
    """
    Advanced reporting and analytics utilities for the feedback system.
    
    Provides comprehensive reporting capabilities including CSV exports,
    statistical analysis, and trend reporting.
    """
    
    def __init__(self):
        """Initialize the report generator."""
        self.db_manager = DatabaseManager()
    
    def generate_csv_report(self) -> str:
        """
        Generate a comprehensive CSV report of all feedback data.
        
        Returns:
            CSV content as a string
        """
        try:
            logger.info("Generating CSV report")
            
            csv_data = self.db_manager.export_to_csv_data()
            
            if not csv_data:
                logger.warning("No data available for CSV export")
                return self._generate_empty_csv()
            
            output = io.StringIO()
            fieldnames = ['ID', 'Feedback', 'Category', 'Priority', 'Confidence Score', 'Timestamp']
            
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_data)
            
            csv_content = output.getvalue()
            output.close()
            
            logger.info(f"CSV report generated with {len(csv_data)} records")
            return csv_content
            
        except Exception as e:
            logger.error(f"Failed to generate CSV report: {e}")
            return self._generate_error_csv(str(e))
    
    def generate_summary_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive summary report with analytics.
        
        Returns:
            Dictionary containing detailed analytics and insights
        """
        try:
            logger.info("Generating summary report")
            
            stats = self.db_manager.get_feedback_statistics()
            top_priority_feedback = self.db_manager.get_top_priority_feedback()
            
            report = {
                "report_metadata": {
                    "generated_at": datetime.now().isoformat(),
                    "report_type": "comprehensive_summary",
                    "data_period": "all_time"
                },
                "overview_statistics": stats,
                "top_priority_analysis": {
                    "total_top_priority": len(top_priority_feedback),
                    "top_priority_details": [
                        {
                            "id": record.id,
                            "feedback": record.user_feedback[:100] + "..." if len(record.user_feedback) > 100 else record.user_feedback,
                            "category": record.category,
                            "timestamp": record.timestamp.isoformat(),
                            "confidence": record.confidence_score
                        }
                        for record in top_priority_feedback[:10]
                    ]
                },
                "insights": self._generate_insights(stats, top_priority_feedback),
                "recommendations": self._generate_recommendations(stats, top_priority_feedback)
            }
            
            logger.info("Summary report generated successfully")
            return report
            
        except Exception as e:
            logger.error(f"Failed to generate summary report: {e}")
            return {
                "error": str(e),
                "report_metadata": {
                    "generated_at": datetime.now().isoformat(),
                    "status": "error"
                }
            }
    
    def generate_time_series_data(self, days: int = 30) -> List[Dict[str, Any]]:
        """
        Generate time series data for trend analysis.
        
        Args:
            days: Number of days to include in the analysis
            
        Returns:
            List of daily feedback statistics
        """
        try:
            logger.info(f"Generating time series data for {days} days")
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            all_feedback = self.db_manager.get_all_feedback()
            
            daily_stats = {}
            for record in all_feedback:
                record_date = record.timestamp.date()
                if start_date.date() <= record_date <= end_date.date():
                    date_str = record_date.isoformat()
                    
                    if date_str not in daily_stats:
                        daily_stats[date_str] = {
                            "date": date_str,
                            "total": 0,
                            "positive": 0,
                            "negative": 0,
                            "critical": 0,
                            "general": 0,
                            "top_priority": 0
                        }
                    
                    daily_stats[date_str]["total"] += 1
                    daily_stats[date_str][record.category.lower()] += 1
                    
                    if record.priority == "Top Priority":
                        daily_stats[date_str]["top_priority"] += 1
            
            time_series = sorted(daily_stats.values(), key=lambda x: x["date"])
            
            logger.info(f"Time series data generated for {len(time_series)} days")
            return time_series
            
        except Exception as e:
            logger.error(f"Failed to generate time series data: {e}")
            return []
    
    def _generate_insights(self, stats: Dict[str, Any], top_priority_feedback: List[FeedbackRecord]) -> List[str]:
        """
        Generate actionable insights from the feedback data.
        
        Args:
            stats: Statistical data
            top_priority_feedback: List of top priority feedback
            
        Returns:
            List of insight strings
        """
        insights = []
        
        try:
            total_feedback = stats.get('total_feedback', 0)
            category_dist = stats.get('category_distribution', {})
            
            if total_feedback > 0:
                negative_percentage = ((category_dist.get('Negative', 0) + category_dist.get('Critical', 0)) / total_feedback) * 100
                positive_percentage = (category_dist.get('Positive', 0) / total_feedback) * 100
                
                if negative_percentage > 40:
                    insights.append(f"High negative sentiment detected: {negative_percentage:.1f}% of feedback is negative or critical")
                
                if positive_percentage > 60:
                    insights.append(f"Strong positive sentiment: {positive_percentage:.1f}% of feedback is positive")
                
                if len(top_priority_feedback) > 0:
                    insights.append(f"Immediate attention required: {len(top_priority_feedback)} top priority issues identified")
                
                avg_confidence = stats.get('average_confidence', 0)
                if avg_confidence < 0.7:
                    insights.append(f"Classification confidence is moderate ({avg_confidence:.2f}). Consider reviewing ambiguous feedback manually")
                
                today_feedback = stats.get('today_feedback', 0)
                if today_feedback > 10:
                    insights.append(f"High feedback volume today: {today_feedback} submissions received")
            
            if not insights:
                insights.append("No significant patterns detected in current feedback data")
                
        except Exception as e:
            logger.error(f"Failed to generate insights: {e}")
            insights.append("Unable to generate insights due to data processing error")
        
        return insights
    
    def _generate_recommendations(self, stats: Dict[str, Any], top_priority_feedback: List[FeedbackRecord]) -> List[str]:
        """
        Generate actionable recommendations based on feedback analysis.
        
        Args:
            stats: Statistical data
            top_priority_feedback: List of top priority feedback
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        try:
            total_feedback = stats.get('total_feedback', 0)
            category_dist = stats.get('category_distribution', {})
            
            if total_feedback == 0:
                recommendations.append("Start collecting customer feedback to gain insights into customer satisfaction")
                return recommendations
            
            critical_count = category_dist.get('Critical', 0)
            negative_count = category_dist.get('Negative', 0)
            
            if critical_count > 0:
                recommendations.append(f"Immediate action required: Address {critical_count} critical feedback items to prevent customer churn")
            
            if negative_count > 5:
                recommendations.append(f"Process improvement needed: Investigate root causes of {negative_count} negative feedback entries")
            
            if len(top_priority_feedback) > 0:
                recommendations.append("Priority escalation: Contact customers with top priority issues within 24 hours")
            
            positive_count = category_dist.get('Positive', 0)
            if positive_count > 0:
                recommendations.append(f"Leverage success: Analyze {positive_count} positive feedback entries to identify best practices")
            
            if total_feedback < 10:
                recommendations.append("Increase feedback collection: Implement additional touchpoints to gather more customer insights")
            
        except Exception as e:
            logger.error(f"Failed to generate recommendations: {e}")
            recommendations.append("Unable to generate recommendations due to data processing error")
        
        return recommendations
    
    def _generate_empty_csv(self) -> str:
        """Generate an empty CSV with headers."""
        output = io.StringIO()
        fieldnames = ['ID', 'Feedback', 'Category', 'Priority', 'Confidence Score', 'Timestamp']
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        csv_content = output.getvalue()
        output.close()
        return csv_content
    
    def _generate_error_csv(self, error_message: str) -> str:
        """Generate an error CSV."""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['Error', 'Message'])
        writer.writerow(['CSV Generation Failed', error_message])
        csv_content = output.getvalue()
        output.close()
        return csv_content


class DataValidator:
    """
    Data validation utilities for the feedback system.
    
    Ensures data integrity and provides validation for user inputs
    throughout the application.
    """
    
    @staticmethod
    def validate_feedback_text(text: str) -> tuple[bool, str]:
        """
        Validate feedback text input.
        
        Args:
            text: The feedback text to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not text:
            return False, "Feedback text cannot be empty"
        
        if not text.strip():
            return False, "Feedback text cannot be only whitespace"
        
        if len(text.strip()) < 3:
            return False, "Feedback text must be at least 3 characters long"
        
        if len(text) > 5000:
            return False, "Feedback text cannot exceed 5000 characters"
        
        return True, ""
    
    @staticmethod
    def sanitize_feedback_text(text: str) -> str:
        """
        Sanitize feedback text for safe storage and processing.
        
        Args:
            text: The feedback text to sanitize
            
        Returns:
            Sanitized text
        """
        if not text:
            return ""
        
        sanitized = text.strip()
        
        sanitized = ' '.join(sanitized.split())
        
        return sanitized
    
    @staticmethod
    def validate_category(category: str) -> bool:
        """
        Validate feedback category.
        
        Args:
            category: The category to validate
            
        Returns:
            True if valid, False otherwise
        """
        valid_categories = ["Positive", "Negative", "Critical", "General"]
        return category in valid_categories
    
    @staticmethod
    def validate_priority(priority: str) -> bool:
        """
        Validate feedback priority.
        
        Args:
            priority: The priority to validate
            
        Returns:
            True if valid, False otherwise
        """
        valid_priorities = ["Normal", "Top Priority"]
        return priority in valid_priorities
