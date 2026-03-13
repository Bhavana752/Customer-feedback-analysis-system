#!/usr/bin/env python3
"""
Main application entry point for the Customer Feedback Classification and Priority System.

This module provides the primary interface for running the feedback classification system
in various modes: Streamlit web application, CLI, or as a Python module.
"""

import sys
import os
import logging
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from src.core.config import config
from src.core.workflow import FeedbackProcessingWorkflow
from src.database.manager import DatabaseManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FeedbackClassificationSystem:
    """
    Main system orchestrator for the Customer Feedback Classification and Priority System.
    
    This class provides the high-level interface for initializing and running
    the complete feedback classification system.
    """
    
    def __init__(self):
        """Initialize the feedback classification system."""
        self.system_initialized = False
        self._initialize_system()
    
    def _initialize_system(self) -> None:
        """Initialize all system components."""
        try:
            logger.info("Initializing Customer Feedback Classification System...")
            
            logger.info("Validating configuration...")
            self._validate_configuration()
            
            logger.info("Initializing database...")
            self.db_manager = DatabaseManager()
            
            logger.info("Initializing workflow engine...")
            self.workflow = FeedbackProcessingWorkflow()
            
            self.system_initialized = True
            logger.info("✅ System initialization completed successfully")
            
        except Exception as e:
            logger.error(f"❌ System initialization failed: {e}")
            raise
    
    def _validate_configuration(self) -> None:
        """Validate system configuration and environment."""
        required_env_vars = ["GOOGLE_API_KEY"]
        missing_vars = []
        
        for var in required_env_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_vars)}. "
                f"Please check your .env file."
            )
        
        try:
            from src.core.ai_classifier import AIClassificationService
            classifier = AIClassificationService()
            logger.info("✅ AI service validation passed")
        except Exception as e:
            logger.error(f"❌ AI service validation failed: {e}")
            raise
    
    def run_streamlit_app(self) -> None:
        """Launch the Streamlit web application."""
        if not self.system_initialized:
            raise RuntimeError("System not properly initialized")
        
        try:
            logger.info("🚀 Launching Streamlit web application...")
            
            import streamlit.web.cli as stcli
            import sys
            
            streamlit_script = str(Path(__file__).parent / "src" / "ui" / "streamlit_app.py")
            
            sys.argv = [
                "streamlit",
                "run",
                streamlit_script,
                "--server.port=8501",
                "--server.address=localhost",
                "--server.headless=false"
            ]
            
            stcli.main()
            
        except Exception as e:
            logger.error(f"❌ Failed to launch Streamlit application: {e}")
            raise
    
    def run_cli(self, args: list = None) -> None:
        """Launch the command-line interface."""
        if not self.system_initialized:
            raise RuntimeError("System not properly initialized")
        
        try:
            logger.info("🚀 Launching CLI application...")
            
            from src.ui.cli import FeedbackCLI
            
            if args:
                sys.argv = ["cli"] + args
            
            cli = FeedbackCLI()
            
            if not args or len(args) == 0:
                cli.interactive_mode()
            else:
                from src.ui.cli import main as cli_main
                cli_main()
                
        except Exception as e:
            logger.error(f"❌ Failed to launch CLI application: {e}")
            raise
    
    def process_single_feedback(self, feedback_text: str) -> dict:
        """
        Process a single feedback entry programmatically.
        
        Args:
            feedback_text: The feedback text to process
            
        Returns:
            Dictionary containing processing results
        """
        if not self.system_initialized:
            raise RuntimeError("System not properly initialized")
        
        try:
            logger.info(f"Processing feedback: {feedback_text[:50]}...")
            result = self.workflow.process_feedback(feedback_text)
            logger.info("✅ Feedback processed successfully")
            return result
            
        except Exception as e:
            logger.error(f"❌ Failed to process feedback: {e}")
            raise
    
    def get_system_status(self) -> dict:
        """
        Get comprehensive system status information.
        
        Returns:
            Dictionary containing system status and statistics
        """
        if not self.system_initialized:
            return {"status": "not_initialized", "error": "System not properly initialized"}
        
        try:
            workflow_stats = self.workflow.get_workflow_statistics()
            
            status = {
                "system_status": "operational",
                "initialization_status": "completed",
                "components": {
                    "database": "connected",
                    "ai_service": "active",
                    "workflow_engine": "running"
                },
                "statistics": workflow_stats,
                "configuration": {
                    "model": config.model_name,
                    "priority_threshold": config.priority_threshold,
                    "database_path": config.database_path
                }
            }
            
            return status
            
        except Exception as e:
            logger.error(f"❌ Failed to get system status: {e}")
            return {
                "status": "error",
                "error": str(e)
            }


def main():
    """Main entry point for the application."""
    if len(sys.argv) < 2:
        print("""
🎯 Customer Feedback Classification and Priority System

Usage:
    python main.py streamlit    # Launch web application
    python main.py cli         # Launch command-line interface
    python main.py status      # Show system status
    
Examples:
    python main.py streamlit
    python main.py cli process "The service was excellent!"
    python main.py cli interactive
        """)
        return
    
    mode = sys.argv[1].lower()
    
    try:
        system = FeedbackClassificationSystem()
        
        if mode == "streamlit":
            system.run_streamlit_app()
        elif mode == "cli":
            cli_args = sys.argv[2:] if len(sys.argv) > 2 else []
            system.run_cli(cli_args)
        elif mode == "status":
            status = system.get_system_status()
            print("\n" + "="*50)
            print("🔍 SYSTEM STATUS")
            print("="*50)
            
            if status.get("system_status") == "operational":
                print("✅ System Status: Operational")
                
                stats = status.get("statistics", {}).get("database_statistics", {})
                print(f"📊 Total Feedback: {stats.get('total_feedback', 0)}")
                print(f"📅 Today's Feedback: {stats.get('today_feedback', 0)}")
                
                components = status.get("components", {})
                for component, status_val in components.items():
                    print(f"🔧 {component.title()}: {status_val}")
                    
            else:
                print(f"❌ System Status: {status.get('status', 'Unknown')}")
                if status.get('error'):
                    print(f"Error: {status['error']}")
                    
            print("="*50)
            
        else:
            print(f"❌ Unknown mode: {mode}")
            print("Available modes: streamlit, cli, status")
            
    except KeyboardInterrupt:
        print("\n👋 Operation cancelled")
    except Exception as e:
        logger.error(f"❌ Application error: {e}")
        print(f"❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
