import sqlite3
import logging
from datetime import datetime
from typing import List, Optional, Tuple
from contextlib import contextmanager

from ..core.models import FeedbackRecord
from ..core.config import config

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Comprehensive database management for the feedback classification system.
    
    This class handles all database operations including initialization, CRUD operations,
    and specialized queries for the feedback classification and priority system.
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the database manager.
        
        Args:
            db_path: Optional path to the database file. If None, uses config default.
        """
        self.db_path = db_path or config.database_path
        self._initialize_database()
    
    def _initialize_database(self) -> None:
        """
        Initialize the database with the required schema.
        
        Creates the feedback table with all necessary columns and indexes
        for optimal performance.
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS feedback (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_feedback TEXT NOT NULL,
                        category TEXT NOT NULL CHECK (category IN ('Positive', 'Negative', 'Critical', 'General')),
                        timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        priority TEXT NOT NULL DEFAULT 'Normal' CHECK (priority IN ('Normal', 'Top Priority')),
                        confidence_score REAL,
                        resolved BOOLEAN DEFAULT FALSE,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_feedback_category 
                    ON feedback(category)
                """)
                
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_feedback_priority 
                    ON feedback(priority)
                """)
                
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_feedback_timestamp 
                    ON feedback(timestamp)
                """)
                
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS update_feedback_timestamp 
                    AFTER UPDATE ON feedback
                    BEGIN
                        UPDATE feedback SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
                    END
                """)
                
                # Add resolved column if it doesn't exist (for existing databases)
                try:
                    cursor.execute("ALTER TABLE feedback ADD COLUMN resolved BOOLEAN DEFAULT FALSE")
                    conn.commit()
                except sqlite3.OperationalError:
                    # Column already exists
                    pass
                
                conn.commit()
                logger.info(f"Database initialized successfully at {self.db_path}")
                
        except sqlite3.Error as e:
            logger.error(f"Database initialization failed: {e}")
            raise
    
    @contextmanager
    def _get_connection(self):
        """
        Context manager for database connections with automatic cleanup.
        
        Ensures proper connection handling and automatic rollback on errors.
        """
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            yield conn
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Database operation failed: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def insert_feedback(self, feedback_record: FeedbackRecord) -> int:
        """
        Insert a new feedback record into the database.
        
        Args:
            feedback_record: The feedback record to insert
            
        Returns:
            The ID of the newly inserted record
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO feedback (user_feedback, category, timestamp, priority, confidence_score)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    feedback_record.user_feedback,
                    feedback_record.category,
                    feedback_record.timestamp,
                    feedback_record.priority,
                    feedback_record.confidence_score
                ))
                
                record_id = cursor.lastrowid
                conn.commit()
                
                logger.info(f"Feedback record inserted successfully with ID: {record_id}")
                return record_id
                
        except sqlite3.Error as e:
            logger.error(f"Failed to insert feedback record: {e}")
            raise
    
    def get_negative_critical_count(self) -> int:
        """
        Get the count of negative and critical feedback entries.
        
        Returns:
            The total count of negative and critical feedback entries
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT COUNT(*) FROM feedback 
                    WHERE category IN ('Negative', 'Critical')
                """)
                
                count = cursor.fetchone()[0]
                logger.debug(f"Negative/Critical feedback count: {count}")
                return count
                
        except sqlite3.Error as e:
            logger.error(f"Failed to get negative/critical count: {e}")
            raise
    
    def update_priority(self, feedback_id: int, new_priority: str) -> bool:
        """
        Update the priority of a specific feedback record.
        
        Args:
            feedback_id: The ID of the feedback record to update
            new_priority: The new priority level
            
        Returns:
            True if the update was successful, False otherwise
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    UPDATE feedback 
                    SET priority = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (new_priority, feedback_id))
                
                success = cursor.rowcount > 0
                conn.commit()
                
                if success:
                    logger.info(f"Priority updated for feedback ID {feedback_id} to {new_priority}")
                else:
                    logger.warning(f"No feedback record found with ID {feedback_id}")
                    
                return success
                
        except sqlite3.Error as e:
            logger.error(f"Failed to update priority for feedback ID {feedback_id}: {e}")
            raise
    
    def mark_feedback_resolved(self, feedback_id: int) -> bool:
        """
        Mark a feedback record as resolved.
        
        Args:
            feedback_id: The ID of the feedback record to mark as resolved
            
        Returns:
            True if the update was successful, False otherwise
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    UPDATE feedback 
                    SET resolved = TRUE, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (feedback_id,))
                
                success = cursor.rowcount > 0
                conn.commit()
                
                if success:
                    logger.info(f"Feedback ID {feedback_id} marked as resolved")
                else:
                    logger.warning(f"No feedback record found with ID {feedback_id}")
                    
                return success
                
        except sqlite3.Error as e:
            logger.error(f"Failed to mark feedback ID {feedback_id} as resolved: {e}")
            raise
    
    def reopen_feedback(self, feedback_id: int) -> bool:
        """
        Reopen a resolved feedback record and restore it to top priority.
        
        Args:
            feedback_id: The ID of the feedback record to reopen
            
        Returns:
            True if the update was successful, False otherwise
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # First get the feedback to check its category
                cursor.execute("""
                    SELECT category FROM feedback WHERE id = ?
                """, (feedback_id,))
                
                result = cursor.fetchone()
                if not result:
                    logger.warning(f"No feedback record found with ID {feedback_id}")
                    return False
                
                category = result[0]
                
                # Determine priority based on category
                priority = 'Top Priority' if category in ['Critical', 'Negative'] else 'Normal'
                
                cursor.execute("""
                    UPDATE feedback 
                    SET resolved = FALSE, priority = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (priority, feedback_id))
                
                success = cursor.rowcount > 0
                conn.commit()
                
                if success:
                    logger.info(f"Feedback ID {feedback_id} reopened with priority {priority}")
                else:
                    logger.warning(f"Failed to reopen feedback ID {feedback_id}")
                    
                return success
                
        except sqlite3.Error as e:
            logger.error(f"Failed to reopen feedback ID {feedback_id}: {e}")
            raise
    
    def get_feedback_details(self, feedback_id: int) -> Optional[dict]:
        """
        Get detailed information about a specific feedback record.
        
        Args:
            feedback_id: The ID of the feedback record to retrieve
            
        Returns:
            Dictionary with detailed feedback information or None if not found
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT id, user_feedback, category, timestamp, priority, confidence_score, 
                           resolved, created_at, updated_at
                    FROM feedback 
                    WHERE id = ?
                """, (feedback_id,))
                
                row = cursor.fetchone()
                if not row:
                    return None
                
                details = {
                    'id': row['id'],
                    'user_feedback': row['user_feedback'],
                    'category': row['category'],
                    'timestamp': row['timestamp'],
                    'priority': row['priority'],
                    'confidence_score': row['confidence_score'],
                    'resolved': bool(row['resolved']),
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at'],
                    'word_count': len(row['user_feedback'].split()),
                    'character_count': len(row['user_feedback']),
                    'days_since_submission': (datetime.now() - datetime.fromisoformat(row['timestamp'])).days if isinstance(row['timestamp'], str) else (datetime.now() - row['timestamp']).days
                }
                
                return details
                
        except sqlite3.Error as e:
            logger.error(f"Failed to get feedback details for ID {feedback_id}: {e}")
            raise
    
    def get_all_feedback(self, limit: Optional[int] = None, offset: int = 0) -> List[FeedbackRecord]:
        """
        Retrieve all feedback records with optional pagination.
        
        Args:
            limit: Maximum number of records to return
            offset: Number of records to skip
            
        Returns:
            List of feedback records
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                query = """
                    SELECT id, user_feedback, category, timestamp, priority, confidence_score
                    FROM feedback 
                    ORDER BY timestamp DESC
                """
                
                if limit:
                    query += f" LIMIT {limit} OFFSET {offset}"
                
                cursor.execute(query)
                rows = cursor.fetchall()
                
                feedback_records = []
                for row in rows:
                    record = FeedbackRecord(
                        id=row['id'],
                        user_feedback=row['user_feedback'],
                        category=row['category'],
                        timestamp=datetime.fromisoformat(row['timestamp']) if isinstance(row['timestamp'], str) else row['timestamp'],
                        priority=row['priority'],
                        confidence_score=row['confidence_score']
                    )
                    feedback_records.append(record)
                
                logger.debug(f"Retrieved {len(feedback_records)} feedback records")
                return feedback_records
                
        except sqlite3.Error as e:
            logger.error(f"Failed to retrieve feedback records: {e}")
            raise
    
    def get_top_priority_feedback(self) -> List[FeedbackRecord]:
        """
        Retrieve all unresolved feedback records marked as top priority.
        
        Returns:
            List of unresolved top priority feedback records
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT id, user_feedback, category, timestamp, priority, confidence_score
                    FROM feedback 
                    WHERE priority = 'Top Priority' AND (resolved IS NULL OR resolved = FALSE)
                    ORDER BY timestamp DESC
                """)
                
                rows = cursor.fetchall()
                
                feedback_records = []
                for row in rows:
                    record = FeedbackRecord(
                        id=row['id'],
                        user_feedback=row['user_feedback'],
                        category=row['category'],
                        timestamp=datetime.fromisoformat(row['timestamp']) if isinstance(row['timestamp'], str) else row['timestamp'],
                        priority=row['priority'],
                        confidence_score=row['confidence_score']
                    )
                    feedback_records.append(record)
                
                logger.debug(f"Retrieved {len(feedback_records)} unresolved top priority feedback records")
                return feedback_records
                
        except sqlite3.Error as e:
            logger.error(f"Failed to retrieve top priority feedback: {e}")
            raise
    
    def get_feedback_statistics(self) -> dict:
        """
        Get comprehensive statistics about feedback data.
        
        Returns:
            Dictionary containing various statistics about the feedback
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                stats = {}
                
                cursor.execute("SELECT COUNT(*) FROM feedback")
                stats['total_feedback'] = cursor.fetchone()[0]
                
                cursor.execute("""
                    SELECT category, COUNT(*) as count 
                    FROM feedback 
                    GROUP BY category
                """)
                category_counts = dict(cursor.fetchall())
                stats['category_distribution'] = category_counts
                
                cursor.execute("""
                    SELECT priority, COUNT(*) as count 
                    FROM feedback 
                    GROUP BY priority
                """)
                priority_counts = dict(cursor.fetchall())
                stats['priority_distribution'] = priority_counts
                
                cursor.execute("""
                    SELECT 
                        CASE WHEN resolved = 1 THEN 'Resolved' ELSE 'Unresolved' END as status,
                        COUNT(*) as count 
                    FROM feedback 
                    GROUP BY resolved
                """)
                resolution_counts = dict(cursor.fetchall())
                stats['resolution_status'] = resolution_counts
                
                cursor.execute("""
                    SELECT AVG(confidence_score) 
                    FROM feedback 
                    WHERE confidence_score IS NOT NULL
                """)
                avg_confidence = cursor.fetchone()[0]
                stats['average_confidence'] = round(avg_confidence, 3) if avg_confidence else 0
                
                cursor.execute("""
                    SELECT COUNT(*) FROM feedback 
                    WHERE DATE(timestamp) = DATE('now')
                """)
                stats['today_feedback'] = cursor.fetchone()[0]
                
                cursor.execute("""
                    SELECT COUNT(*) FROM feedback 
                    WHERE priority = 'Top Priority' AND (resolved IS NULL OR resolved = FALSE)
                """)
                stats['unresolved_priority_issues'] = cursor.fetchone()[0]
                
                logger.debug("Feedback statistics generated successfully")
                return stats
                
        except sqlite3.Error as e:
            logger.error(f"Failed to generate feedback statistics: {e}")
            raise
    
    def get_resolved_issues(self) -> List[FeedbackRecord]:
        """
        Retrieve all resolved feedback records.
        
        Returns:
            List of resolved feedback records
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT id, user_feedback, category, timestamp, priority, confidence_score
                    FROM feedback 
                    WHERE resolved = TRUE
                    ORDER BY updated_at DESC
                """)
                
                rows = cursor.fetchall()
                
                feedback_records = []
                for row in rows:
                    record = FeedbackRecord(
                        id=row['id'],
                        user_feedback=row['user_feedback'],
                        category=row['category'],
                        timestamp=datetime.fromisoformat(row['timestamp']) if isinstance(row['timestamp'], str) else row['timestamp'],
                        priority=row['priority'],
                        confidence_score=row['confidence_score'],
                        resolved=True
                    )
                    feedback_records.append(record)
                
                logger.debug(f"Retrieved {len(feedback_records)} resolved feedback records")
                return feedback_records
                
        except sqlite3.Error as e:
            logger.error(f"Failed to retrieve resolved feedback: {e}")
            raise
    
    def export_to_csv_data(self) -> List[dict]:
        """
        Export all feedback data for CSV generation.
        
        Returns:
            List of dictionaries suitable for CSV export
        """
        try:
            feedback_records = self.get_all_feedback()
            csv_data = []
            
            for record in feedback_records:
                csv_data.append({
                    'ID': record.id,
                    'Feedback': record.user_feedback,
                    'Category': record.category,
                    'Priority': record.priority,
                    'Confidence Score': record.confidence_score,
                    'Timestamp': record.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            logger.info(f"Exported {len(csv_data)} records for CSV")
            return csv_data
            
        except Exception as e:
            logger.error(f"Failed to export CSV data: {e}")
            raise
