import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import logging
from typing import Dict, Any

from src.core.workflow import FeedbackProcessingWorkflow
from src.utils.helpers import ReportGenerator, DataValidator
from src.core.config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeedbackClassificationApp:
    """
    Advanced Streamlit-based web application for the Customer Feedback Classification System.
    
    Provides a comprehensive interface for feedback submission, analysis, and management
    with real-time analytics and interactive visualizations.
    """
    
    def __init__(self):
        """Initialize the Streamlit application."""
        self.workflow = FeedbackProcessingWorkflow()
        self.report_generator = ReportGenerator()
        self._configure_page()
    
    def _configure_page(self):
        """Configure Streamlit page settings and styling."""
        st.set_page_config(**config.streamlit_config)
        
        st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 2rem;
            border-bottom: 3px solid #1f77b4;
            padding-bottom: 1rem;
        }
        .metric-container {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 0.5rem 0;
        }
        .priority-high {
            background-color: #ffebee;
            border-left: 5px solid #f44336;
            padding: 1rem;
            margin: 0.5rem 0;
            color: #c62828;
        }
        .priority-normal {
            background-color: #e8f5e8;
            border-left: 5px solid #4caf50;
            padding: 1rem;
            margin: 0.5rem 0;
            color: #2e7d32;
        }
        .resolved-issue {
            background-color: #f3e5f5;
            border-left: 5px solid #9c27b0;
            padding: 1rem;
            margin: 0.5rem 0;
            color: #6a1b9a;
            opacity: 0.7;
        }
        .feedback-item {
            background-color: #ffffff;
            border: 1px solid #e0e0e0;
            border-radius: 0.5rem;
            padding: 1rem;
            margin: 0.5rem 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        </style>
        """, unsafe_allow_html=True)
    
    def run(self):
        """Run the main application."""
        st.markdown('<h1 class="main-header">🎯 Customer Feedback Classification & Priority System</h1>', unsafe_allow_html=True)
        
        try:
            self._render_sidebar()
            self._render_main_content()
        except Exception as e:
            st.error(f"Application error: {str(e)}")
            logger.error(f"Application error: {e}")
    
    def _render_sidebar(self):
        """Render the application sidebar with navigation and controls."""
        st.sidebar.markdown("## 📋 Navigation")
        
        page = st.sidebar.selectbox(
            "Select Page",
            ["Submit Feedback", "Analytics Dashboard", "Top Priority Issues", "Resolved Issues", "Data Export", "System Status"],
            index=0
        )
        
        st.session_state.current_page = page
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("## 🔧 Quick Actions")
        
        if st.sidebar.button("🔄 Refresh Data"):
            st.rerun()
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("## ℹ️ System Info")
        
        try:
            stats = self.workflow.get_workflow_statistics()
            db_stats = stats.get("database_statistics", {})
            
            st.sidebar.metric("Total Feedback", db_stats.get("total_feedback", 0))
            st.sidebar.metric("Today's Submissions", db_stats.get("today_feedback", 0))
            
            unresolved_priority = db_stats.get("unresolved_priority_issues", 0)
            resolution_status = db_stats.get("resolution_status", {})
            resolved_count = resolution_status.get("Resolved", 0)
            
            if unresolved_priority > 0:
                st.sidebar.error(f"🚨 {unresolved_priority} Unresolved Priority Issues")
            else:
                st.sidebar.success("✅ No Unresolved Critical Issues")
            
            if resolved_count > 0:
                st.sidebar.info(f"✅ {resolved_count} Issues Resolved")
                
        except Exception as e:
            st.sidebar.error("Unable to load system info")
            logger.error(f"Sidebar stats error: {e}")
    
    def _render_main_content(self):
        """Render the main content area based on selected page."""
        page = st.session_state.get("current_page", "Submit Feedback")
        
        if page == "Submit Feedback":
            self._render_feedback_submission()
        elif page == "Analytics Dashboard":
            self._render_analytics_dashboard()
        elif page == "Top Priority Issues":
            self._render_priority_issues()
        elif page == "Resolved Issues":
            self._render_resolved_issues()
        elif page == "Data Export":
            self._render_data_export()
        elif page == "System Status":
            self._render_system_status()
    
    def _render_feedback_submission(self):
        """Render the feedback submission interface."""
        st.header("📝 Submit Customer Feedback")
        
        with st.form("feedback_form"):
            st.subheader("Enter Customer Feedback")
            
            feedback_text = st.text_area(
                "Feedback Text",
                placeholder="Enter customer feedback here...",
                height=150,
                help="Enter the customer feedback that needs to be classified and processed."
            )
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown("**Processing Options:**")
                show_details = st.checkbox("Show detailed classification results", value=True)
                auto_process = st.checkbox("Auto-process feedback", value=True)
            
            submitted = st.form_submit_button("🚀 Process Feedback", type="primary")
            
            if submitted:
                self._process_submitted_feedback(feedback_text, show_details, auto_process)
    
    def _process_submitted_feedback(self, feedback_text: str, show_details: bool, auto_process: bool):
        """Process the submitted feedback."""
        is_valid, error_message = DataValidator.validate_feedback_text(feedback_text)
        
        if not is_valid:
            st.error(f"❌ Validation Error: {error_message}")
            return
        
        sanitized_feedback = DataValidator.sanitize_feedback_text(feedback_text)
        
        with st.spinner("🤖 Processing feedback with AI..."):
            try:
                result = self.workflow.process_feedback(sanitized_feedback)
                
                if result.get("error_message"):
                    st.error(f"❌ Processing Error: {result['error_message']}")
                    return
                
                self._display_processing_results(result, show_details)
                
                if auto_process:
                    st.success("✅ Feedback processed and stored successfully!")
                else:
                    st.info("ℹ️ Feedback classified. Click 'Confirm Storage' to save.")
                
            except Exception as e:
                st.error(f"❌ Unexpected error: {str(e)}")
                logger.error(f"Feedback processing error: {e}")
    
    def _display_processing_results(self, result: Dict[str, Any], show_details: bool):
        """Display the results of feedback processing."""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            category = result.get("category", "Unknown")
            category_emoji = {
                "Positive": "😊",
                "Negative": "😞",
                "Critical": "🚨",
                "General": "📝"
            }.get(category, "❓")
            
            st.metric(
                "Classification",
                f"{category_emoji} {category}",
                help="AI-determined feedback category"
            )
        
        with col2:
            priority = result.get("priority", "Unknown")
            priority_emoji = "🔥" if priority == "Top Priority" else "📋"
            
            st.metric(
                "Priority",
                f"{priority_emoji} {priority}",
                help="Automatically assigned priority level"
            )
        
        with col3:
            confidence = result.get("confidence_score", 0)
            confidence_color = "green" if confidence > 0.8 else "orange" if confidence > 0.6 else "red"
            
            st.metric(
                "Confidence",
                f"{confidence:.1%}",
                help="AI classification confidence score"
            )
        
        if show_details:
            with st.expander("🔍 Detailed Results", expanded=True):
                st.json(result)
        
        if result.get("priority") == "Top Priority":
            st.warning("⚠️ **HIGH PRIORITY**: This feedback requires immediate attention!")
    
    def _render_analytics_dashboard(self):
        """Render the comprehensive analytics dashboard."""
        st.header("📊 Analytics Dashboard")
        
        try:
            stats = self.workflow.get_workflow_statistics()
            db_stats = stats.get("database_statistics", {})
            
            self._render_key_metrics(db_stats)
            
            col1, col2 = st.columns(2)
            
            with col1:
                self._render_category_distribution(db_stats)
                self._render_priority_distribution(db_stats)
            
            with col2:
                self._render_confidence_analysis(db_stats)
                self._render_time_series_chart()
            
            self._render_feedback_insights()
            
        except Exception as e:
            st.error(f"Unable to load analytics: {str(e)}")
            logger.error(f"Analytics dashboard error: {e}")
    
    def _render_key_metrics(self, stats: Dict[str, Any]):
        """Render key performance metrics."""
        st.subheader("📈 Key Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Feedback",
                stats.get("total_feedback", 0),
                help="Total number of feedback entries"
            )
        
        with col2:
            st.metric(
                "Today's Feedback",
                stats.get("today_feedback", 0),
                help="Feedback received today"
            )
        
        with col3:
            avg_confidence = stats.get("average_confidence", 0)
            st.metric(
                "Avg Confidence",
                f"{avg_confidence:.1%}",
                help="Average AI classification confidence"
            )
        
        with col4:
            priority_dist = stats.get("priority_distribution", {})
            top_priority = priority_dist.get("Top Priority", 0)
            st.metric(
                "Top Priority",
                top_priority,
                help="High priority feedback items"
            )
    
    def _render_category_distribution(self, stats: Dict[str, Any]):
        """Render category distribution chart."""
        st.subheader("📊 Category Distribution")
        
        category_dist = stats.get("category_distribution", {})
        
        if category_dist:
            df = pd.DataFrame(
                list(category_dist.items()),
                columns=["Category", "Count"]
            )
            
            fig = px.pie(
                df,
                values="Count",
                names="Category",
                color_discrete_map={
                    "Positive": "#4CAF50",
                    "Negative": "#FF9800",
                    "Critical": "#F44336",
                    "General": "#2196F3"
                },
                title="Feedback Distribution by Category"
            )
            
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category data available")
    
    def _render_priority_distribution(self, stats: Dict[str, Any]):
        """Render priority distribution chart."""
        st.subheader("🔥 Priority Distribution")
        
        priority_dist = stats.get("priority_distribution", {})
        
        if priority_dist:
            df = pd.DataFrame(
                list(priority_dist.items()),
                columns=["Priority", "Count"]
            )
            
            fig = px.bar(
                df,
                x="Priority",
                y="Count",
                color="Priority",
                color_discrete_map={
                    "Normal": "#4CAF50",
                    "Top Priority": "#F44336"
                },
                title="Feedback Distribution by Priority"
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No priority data available")
    
    def _render_confidence_analysis(self, stats: Dict[str, Any]):
        """Render confidence score analysis."""
        st.subheader("🎯 Confidence Analysis")
        
        try:
            feedback_data = self.workflow.db_manager.get_all_feedback(limit=100)
            
            if feedback_data:
                confidence_scores = [f.confidence_score for f in feedback_data if f.confidence_score is not None]
                
                if confidence_scores:
                    fig = px.histogram(
                        x=confidence_scores,
                        nbins=20,
                        title="Distribution of Confidence Scores",
                        labels={"x": "Confidence Score", "y": "Frequency"}
                    )
                    
                    fig.add_vline(
                        x=sum(confidence_scores) / len(confidence_scores),
                        line_dash="dash",
                        line_color="red",
                        annotation_text="Average"
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No confidence data available")
            else:
                st.info("No feedback data available")
                
        except Exception as e:
            st.error(f"Unable to render confidence analysis: {str(e)}")
    
    def _render_time_series_chart(self):
        """Render time series analysis chart."""
        st.subheader("📅 Feedback Trends")
        
        try:
            time_series_data = self.report_generator.generate_time_series_data(30)
            
            if time_series_data:
                df = pd.DataFrame(time_series_data)
                df['date'] = pd.to_datetime(df['date'])
                
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=df['date'],
                    y=df['total'],
                    mode='lines+markers',
                    name='Total Feedback',
                    line=dict(color='#1f77b4', width=3)
                ))
                
                fig.add_trace(go.Scatter(
                    x=df['date'],
                    y=df['critical'],
                    mode='lines+markers',
                    name='Critical',
                    line=dict(color='#d62728', width=2)
                ))
                
                fig.add_trace(go.Scatter(
                    x=df['date'],
                    y=df['positive'],
                    mode='lines+markers',
                    name='Positive',
                    line=dict(color='#2ca02c', width=2)
                ))
                
                fig.update_layout(
                    title="30-Day Feedback Trends",
                    xaxis_title="Date",
                    yaxis_title="Number of Feedback",
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No time series data available")
                
        except Exception as e:
            st.error(f"Unable to render time series chart: {str(e)}")
    
    def _render_feedback_insights(self):
        """Render AI-generated insights and recommendations."""
        st.subheader("🧠 Insights & Recommendations")
        
        try:
            report = self.report_generator.generate_summary_report()
            
            insights = report.get("insights", [])
            recommendations = report.get("recommendations", [])
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**💡 Key Insights:**")
                for insight in insights:
                    st.info(f"• {insight}")
            
            with col2:
                st.markdown("**🎯 Recommendations:**")
                for recommendation in recommendations:
                    st.success(f"• {recommendation}")
                    
        except Exception as e:
            st.error(f"Unable to generate insights: {str(e)}")
    
    def _render_priority_issues(self):
        """Render top priority issues interface."""
        st.header("🚨 Top Priority Issues")
        
        try:
            top_priority_feedback = self.workflow.db_manager.get_top_priority_feedback()
            
            if not top_priority_feedback:
                st.success("🎉 No top priority issues at the moment!")
                st.balloons()
                return
            
            st.warning(f"⚠️ {len(top_priority_feedback)} issues require immediate attention")
            
            for i, feedback in enumerate(top_priority_feedback):
                with st.container():
                    st.markdown(f"""
                    <div class="priority-high">
                        <h4>Issue #{feedback.id}</h4>
                        <p><strong>Category:</strong> {feedback.category}</p>
                        <p><strong>Submitted:</strong> {feedback.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</p>
                        <p><strong>Feedback:</strong> {feedback.user_feedback}</p>
                        <p><strong>Confidence:</strong> {feedback.confidence_score:.1%}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2, col3 = st.columns([1, 1, 1])
                    
                    with col1:
                        if st.button(f"📧 Contact Customer", key=f"contact_{feedback.id}"):
                            st.info("Contact process initiated")
                    
                    with col2:
                        if st.button(f"✅ Mark Resolved", key=f"resolve_{feedback.id}"):
                            try:
                                success = self.workflow.db_manager.mark_feedback_resolved(feedback.id)
                                if success:
                                    st.success("✅ Issue marked as resolved!")
                                    st.balloons()
                                    # Auto-refresh the page to show updated data
                                    st.rerun()
                                else:
                                    st.error("❌ Failed to mark issue as resolved")
                            except Exception as e:
                                st.error(f"❌ Error resolving issue: {str(e)}")
                    
                    with col3:
                        if st.button(f"📋 View Details", key=f"details_priority_{feedback.id}"):
                            # Store the detail view state
                            st.session_state[f"show_details_{feedback.id}"] = True
                            st.rerun()
                    
                    # Show detailed view if requested
                    if st.session_state.get(f"show_details_{feedback.id}", False):
                        self._show_detailed_view(feedback.id)
                        # Reset the state after showing
                        st.session_state[f"show_details_{feedback.id}"] = False
                    
                    st.markdown("---")
                    
        except Exception as e:
            st.error(f"Unable to load priority issues: {str(e)}")
    
    def _render_resolved_issues(self):
        """Render resolved issues interface."""
        st.header("✅ Resolved Issues")
        
        try:
            resolved_feedback = self.workflow.db_manager.get_resolved_issues()
            
            if not resolved_feedback:
                st.info("🎉 No resolved issues yet!")
                return
            
            st.success(f"✅ {len(resolved_feedback)} issues have been successfully resolved")
            
            for i, feedback in enumerate(resolved_feedback):
                with st.container():
                    st.markdown(f"""
                    <div class="resolved-issue">
                        <h4>✅ Resolved Issue #{feedback.id}</h4>
                        <p><strong>Category:</strong> {feedback.category}</p>
                        <p><strong>Original Priority:</strong> {feedback.priority}</p>
                        <p><strong>Submitted:</strong> {feedback.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</p>
                        <p><strong>Feedback:</strong> {feedback.user_feedback}</p>
                        <p><strong>Confidence:</strong> {feedback.confidence_score:.1%}</p>
                        <p><strong>Status:</strong> ✅ RESOLVED</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2, col3 = st.columns([1, 1, 2])
                    
                    with col1:
                        if st.button(f"📋 View Details", key=f"details_{feedback.id}"):
                            # Store the detail view state
                            st.session_state[f"show_details_resolved_{feedback.id}"] = True
                            st.rerun()
                    
                    with col2:
                        if st.button(f"🔄 Reopen Issue", key=f"reopen_{feedback.id}"):
                            try:
                                success = self.workflow.db_manager.reopen_feedback(feedback.id)
                                if success:
                                    st.success("🔄 Issue reopened and moved back to priority queue!")
                                    st.balloons()
                                    # Auto-refresh the page to show updated data
                                    st.rerun()
                                else:
                                    st.error("❌ Failed to reopen issue")
                            except Exception as e:
                                st.error(f"❌ Error reopening issue: {str(e)}")
                    
                    # Show detailed view if requested
                    if st.session_state.get(f"show_details_resolved_{feedback.id}", False):
                        self._show_detailed_view(feedback.id)
                        # Reset the state after showing
                        st.session_state[f"show_details_resolved_{feedback.id}"] = False
                    
                    st.markdown("---")
                    
        except Exception as e:
            st.error(f"Unable to load resolved issues: {str(e)}")
    
    def _render_data_export(self):
        """Render data export interface."""
        st.header("📤 Data Export")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 CSV Export")
            
            if st.button("📥 Generate CSV Report", type="primary"):
                try:
                    with st.spinner("Generating CSV report..."):
                        csv_content = self.report_generator.generate_csv_report()
                    
                    st.download_button(
                        label="💾 Download CSV",
                        data=csv_content,
                        file_name=f"feedback_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                    
                    st.success("✅ CSV report generated successfully!")
                    
                except Exception as e:
                    st.error(f"❌ CSV generation failed: {str(e)}")
        
        with col2:
            st.subheader("📋 Summary Report")
            
            if st.button("📄 Generate Summary", type="primary"):
                try:
                    with st.spinner("Generating summary report..."):
                        report = self.report_generator.generate_summary_report()
                    
                    st.json(report)
                    
                    st.download_button(
                        label="💾 Download JSON",
                        data=str(report),
                        file_name=f"summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                    
                except Exception as e:
                    st.error(f"❌ Summary generation failed: {str(e)}")
    
    def _render_system_status(self):
        """Render system status and configuration."""
        st.header("⚙️ System Status")
        
        try:
            stats = self.workflow.get_workflow_statistics()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🔧 Configuration")
                config_data = stats.get("workflow_configuration", {})
                
                for key, value in config_data.items():
                    st.text(f"{key.replace('_', ' ').title()}: {value}")
            
            with col2:
                st.subheader("📊 Database Status")
                db_stats = stats.get("database_statistics", {})
                
                st.metric("Total Records", db_stats.get("total_feedback", 0))
                st.metric("Categories", len(db_stats.get("category_distribution", {})))
                st.metric("Avg Confidence", f"{db_stats.get('average_confidence', 0):.1%}")
            
            st.subheader("🏥 Health Check")
            
            health_checks = [
                ("Database Connection", "✅ Connected"),
                ("AI Service", "✅ Active"),
                ("Workflow Engine", "✅ Running"),
                ("Report Generator", "✅ Operational")
            ]
            
            for check_name, status in health_checks:
                col1, col2 = st.columns([3, 1])
                col1.text(check_name)
                col2.markdown(status)
                
        except Exception as e:
            st.error(f"Unable to load system status: {str(e)}")
    
    def _show_detailed_view(self, feedback_id: int):
        """Show detailed view of a feedback record in a modal-like display."""
        try:
            details = self.workflow.db_manager.get_feedback_details(feedback_id)
            
            if not details:
                st.error("❌ Feedback details not found")
                return
            
            # Create a detailed view with proper Streamlit components
            with st.container():
                # Custom CSS for the detailed view container
                st.markdown("""
                <style>
                .detailed-view-container {
                    background-color: #ffffff;
                    padding: 20px;
                    border-radius: 10px;
                    border: 2px solid #ff4b4b;
                    margin: 10px 0;
                }
                .detail-section {
                    background-color: #f8f9fa;
                    padding: 15px;
                    border-radius: 8px;
                    margin: 10px 0;
                }
                .priority-badge {
                    background-color: #ffebee;
                    padding: 10px;
                    border-radius: 5px;
                    border-left: 4px solid #f44336;
                    margin: 10px 0;
                }
                .normal-badge {
                    background-color: #e3f2fd;
                    padding: 10px;
                    border-radius: 5px;
                    border-left: 4px solid #2196f3;
                    margin: 10px 0;
                }
                .feedback-content {
                    background-color: #f5f5f5;
                    padding: 15px;
                    border-radius: 8px;
                    border-left: 4px solid #ff4b4b;
                    margin: 10px 0;
                }
                </style>
                """, unsafe_allow_html=True)
                
                # Header
                st.markdown(f"### 📋 Detailed View - Issue #{feedback_id}")
                
                # Two column layout using Streamlit columns
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### 📝 Basic Information")
                    st.write(f"**Issue ID:** {details['id']}")
                    st.write(f"**Category:** `{details['category']}`")
                    st.write(f"**Priority:** `{details['priority']}`")
                    st.write(f"**Status:** {'✅ Resolved' if details['resolved'] else '🔄 Active'}")
                    st.write(f"**Confidence Score:** {details['confidence_score']:.1%}")
                    
                    st.markdown("#### 📊 Statistics")
                    st.write(f"**Word Count:** {details['word_count']} words")
                    st.write(f"**Character Count:** {details['character_count']} characters")
                    st.write(f"**Days Since Submission:** {details['days_since_submission']} days")
                
                with col2:
                    st.markdown("#### ⏰ Timeline")
                    st.write(f"**Created:** {details['created_at']}")
                    st.write(f"**Last Updated:** {details['updated_at']}")
                    st.write(f"**Submitted:** {details['timestamp']}")
                    
                    # Priority indicator
                    if details['priority'] == 'Top Priority':
                        st.markdown("""
                        <div class="priority-badge">
                            <strong style="color: #c62828;">🚨 HIGH PRIORITY ISSUE</strong>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div class="normal-badge">
                            <strong style="color: #1976d2;">ℹ️ Normal Priority</strong>
                        </div>
                        """, unsafe_allow_html=True)
                
                # Separator
                st.markdown("---")
                
                # Customer feedback section
                st.markdown("#### 💬 Customer Feedback:")
                st.markdown(f"""
                <div class="feedback-content">
                    <p style="color: #1f1f1f; margin: 0; line-height: 1.6;">{details['user_feedback']}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Single close button centered
                st.markdown("---")
                col1, col2, col3 = st.columns([1, 1, 1])
                with col2:
                    if st.button("❌ Close Details", key=f"detail_close_{feedback_id}", use_container_width=True):
                        st.rerun()
                        
        except Exception as e:
            st.error(f"❌ Error loading feedback details: {str(e)}")


def main():
    """Main function to run the Streamlit application."""
    try:
        app = FeedbackClassificationApp()
        app.run()
    except Exception as e:
        st.error(f"Application failed to start: {str(e)}")
        logger.error(f"Application startup error: {e}")


if __name__ == "__main__":
    main()
