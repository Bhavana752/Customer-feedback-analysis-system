#!/usr/bin/env python3
"""
Command Line Interface for the Customer Feedback Classification System.

This CLI provides a comprehensive interface for managing and interacting with
the feedback classification system from the command line.
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
import logging

sys.path.append(str(Path(__file__).parent.parent))

from src.core.workflow import FeedbackProcessingWorkflow
from src.utils.helpers import ReportGenerator, DataValidator
from src.database.manager import DatabaseManager

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class FeedbackCLI:
    """
    Command Line Interface for the Customer Feedback Classification System.
    
    Provides comprehensive command-line access to all system functionality
    including feedback processing, reporting, and system management.
    """
    
    def __init__(self):
        """Initialize the CLI application."""
        try:
            self.workflow = FeedbackProcessingWorkflow()
            self.report_generator = ReportGenerator()
            self.db_manager = DatabaseManager()
            logger.info("CLI initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize CLI: {e}")
            sys.exit(1)
    
    def process_feedback(self, feedback_text: str, verbose: bool = False) -> None:
        """
        Process a single feedback entry.
        
        Args:
            feedback_text: The feedback text to process
            verbose: Whether to show detailed output
        """
        try:
            is_valid, error_message = DataValidator.validate_feedback_text(feedback_text)
            
            if not is_valid:
                print(f"❌ Validation Error: {error_message}")
                return
            
            sanitized_feedback = DataValidator.sanitize_feedback_text(feedback_text)
            
            print("🤖 Processing feedback with AI...")
            result = self.workflow.process_feedback(sanitized_feedback)
            
            if result.get("error_message"):
                print(f"❌ Processing Error: {result['error_message']}")
                return
            
            category = result.get("category", "Unknown")
            priority = result.get("priority", "Unknown")
            confidence = result.get("confidence_score", 0)
            feedback_id = result.get("feedback_id", "Unknown")
            
            print("\n" + "="*50)
            print("✅ FEEDBACK PROCESSED SUCCESSFULLY")
            print("="*50)
            print(f"📝 Feedback ID: {feedback_id}")
            print(f"🏷️  Category: {category}")
            print(f"🔥 Priority: {priority}")
            print(f"🎯 Confidence: {confidence:.1%}")
            print("="*50)
            
            if priority == "Top Priority":
                print("⚠️  HIGH PRIORITY: This feedback requires immediate attention!")
            
            if verbose:
                print("\n📊 Detailed Results:")
                print(json.dumps(result, indent=2, default=str))
                
        except Exception as e:
            logger.error(f"Failed to process feedback: {e}")
            print(f"❌ Error: {str(e)}")
    
    def show_statistics(self) -> None:
        """Display comprehensive system statistics."""
        try:
            print("\n" + "="*60)
            print("📊 FEEDBACK CLASSIFICATION SYSTEM STATISTICS")
            print("="*60)
            
            stats = self.workflow.get_workflow_statistics()
            db_stats = stats.get("database_statistics", {})
            
            total_feedback = db_stats.get("total_feedback", 0)
            today_feedback = db_stats.get("today_feedback", 0)
            avg_confidence = db_stats.get("average_confidence", 0)
            
            print(f"📈 Total Feedback Entries: {total_feedback}")
            print(f"📅 Today's Submissions: {today_feedback}")
            print(f"🎯 Average Confidence: {avg_confidence:.1%}")
            
            category_dist = db_stats.get("category_distribution", {})
            if category_dist:
                print("\n🏷️  Category Distribution:")
                for category, count in category_dist.items():
                    percentage = (count / total_feedback * 100) if total_feedback > 0 else 0
                    print(f"   {category}: {count} ({percentage:.1f}%)")
            
            priority_dist = db_stats.get("priority_distribution", {})
            if priority_dist:
                print("\n🔥 Priority Distribution:")
                for priority, count in priority_dist.items():
                    percentage = (count / total_feedback * 100) if total_feedback > 0 else 0
                    emoji = "🚨" if priority == "Top Priority" else "📋"
                    print(f"   {emoji} {priority}: {count} ({percentage:.1f}%)")
            
            top_priority_count = priority_dist.get("Top Priority", 0)
            if top_priority_count > 0:
                print(f"\n⚠️  WARNING: {top_priority_count} issues require immediate attention!")
            else:
                print("\n✅ No critical issues detected")
            
            print("="*60)
            
        except Exception as e:
            logger.error(f"Failed to show statistics: {e}")
            print(f"❌ Error: {str(e)}")
    
    def show_top_priority(self) -> None:
        """Display all top priority feedback items."""
        try:
            print("\n" + "="*60)
            print("🚨 TOP PRIORITY FEEDBACK ISSUES")
            print("="*60)
            
            top_priority_feedback = self.db_manager.get_top_priority_feedback()
            
            if not top_priority_feedback:
                print("🎉 No top priority issues found!")
                print("✅ All feedback is being handled normally.")
                return
            
            print(f"⚠️  Found {len(top_priority_feedback)} issues requiring immediate attention:\n")
            
            for i, feedback in enumerate(top_priority_feedback, 1):
                print(f"Issue #{i} (ID: {feedback.id})")
                print("-" * 40)
                print(f"Category: {feedback.category}")
                print(f"Priority: {feedback.priority}")
                print(f"Confidence: {feedback.confidence_score:.1%}")
                print(f"Submitted: {feedback.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"Feedback: {feedback.user_feedback}")
                print("-" * 40)
                print()
            
            print("💡 Recommended Actions:")
            print("1. Contact customers within 24 hours")
            print("2. Escalate to management team")
            print("3. Document resolution steps")
            print("4. Follow up to ensure satisfaction")
            
        except Exception as e:
            logger.error(f"Failed to show top priority feedback: {e}")
            print(f"❌ Error: {str(e)}")
    
    def export_csv(self, filename: str = None) -> None:
        """
        Export feedback data to CSV format.
        
        Args:
            filename: Optional filename for the CSV export
        """
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"feedback_export_{timestamp}.csv"
            
            print(f"📊 Generating CSV export: {filename}")
            
            csv_content = self.report_generator.generate_csv_report()
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(csv_content)
            
            print(f"✅ CSV export completed: {filename}")
            
            stats = self.db_manager.get_feedback_statistics()
            total_records = stats.get("total_feedback", 0)
            print(f"📄 Exported {total_records} feedback records")
            
        except Exception as e:
            logger.error(f"Failed to export CSV: {e}")
            print(f"❌ Export failed: {str(e)}")
    
    def generate_report(self, output_file: str = None) -> None:
        """
        Generate a comprehensive summary report.
        
        Args:
            output_file: Optional output file for the report
        """
        try:
            if not output_file:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_file = f"summary_report_{timestamp}.json"
            
            print(f"📋 Generating comprehensive report: {output_file}")
            
            report = self.report_generator.generate_summary_report()
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, default=str)
            
            print(f"✅ Report generated: {output_file}")
            
            insights = report.get("insights", [])
            recommendations = report.get("recommendations", [])
            
            if insights:
                print("\n💡 Key Insights:")
                for insight in insights[:3]:
                    print(f"   • {insight}")
            
            if recommendations:
                print("\n🎯 Top Recommendations:")
                for recommendation in recommendations[:3]:
                    print(f"   • {recommendation}")
                    
        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
            print(f"❌ Report generation failed: {str(e)}")
    
    def interactive_mode(self) -> None:
        """Run the CLI in interactive mode."""
        print("\n" + "="*60)
        print("🎯 INTERACTIVE FEEDBACK CLASSIFICATION SYSTEM")
        print("="*60)
        print("Enter customer feedback for real-time classification.")
        print("Type 'quit', 'exit', or press Ctrl+C to stop.\n")
        
        try:
            while True:
                try:
                    feedback = input("💬 Enter feedback: ").strip()
                    
                    if feedback.lower() in ['quit', 'exit', 'q']:
                        print("👋 Goodbye!")
                        break
                    
                    if not feedback:
                        print("⚠️  Please enter some feedback text.")
                        continue
                    
                    self.process_feedback(feedback, verbose=False)
                    print()
                    
                except KeyboardInterrupt:
                    print("\n👋 Goodbye!")
                    break
                except Exception as e:
                    print(f"❌ Error: {str(e)}")
                    
        except Exception as e:
            logger.error(f"Interactive mode error: {e}")
            print(f"❌ Interactive mode failed: {str(e)}")


def main():
    """Main function for the CLI application."""
    parser = argparse.ArgumentParser(
        description="Customer Feedback Classification and Priority System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    %(prog)s process "The service was terrible and slow"
    %(prog)s stats
    %(prog)s priority
    %(prog)s export feedback_data.csv
    %(prog)s report summary.json
    %(prog)s interactive
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    process_parser = subparsers.add_parser('process', help='Process a feedback entry')
    process_parser.add_argument('feedback', help='Feedback text to process')
    process_parser.add_argument('-v', '--verbose', action='store_true', help='Show detailed output')
    
    subparsers.add_parser('stats', help='Show system statistics')
    subparsers.add_parser('priority', help='Show top priority feedback')
    subparsers.add_parser('interactive', help='Run in interactive mode')
    
    export_parser = subparsers.add_parser('export', help='Export data to CSV')
    export_parser.add_argument('filename', nargs='?', help='Output CSV filename')
    
    report_parser = subparsers.add_parser('report', help='Generate summary report')
    report_parser.add_argument('filename', nargs='?', help='Output report filename')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        cli = FeedbackCLI()
        
        if args.command == 'process':
            cli.process_feedback(args.feedback, args.verbose)
        elif args.command == 'stats':
            cli.show_statistics()
        elif args.command == 'priority':
            cli.show_top_priority()
        elif args.command == 'export':
            cli.export_csv(args.filename)
        elif args.command == 'report':
            cli.generate_report(args.filename)
        elif args.command == 'interactive':
            cli.interactive_mode()
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\n👋 Operation cancelled")
    except Exception as e:
        logger.error(f"CLI error: {e}")
        print(f"❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
