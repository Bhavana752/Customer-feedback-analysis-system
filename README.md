# Customer Feedback Classification and Priority System

A comprehensive AI-powered system for classifying customer feedback, managing priorities, and generating actionable insights using LangGraph, Google Gemini AI, and SQLite.

## 🎯 Overview

This system provides an end-to-end solution for processing customer feedback with the following key features:

- **AI-Powered Classification**: Uses Google Gemini AI for intelligent feedback categorization
- **Priority Management**: Automatically elevates critical and negative feedback to top priority
- **LangGraph Workflow**: Robust state management and processing pipeline
- **Advanced Analytics**: Comprehensive reporting and trend analysis
- **Multiple Interfaces**: Web UI (Streamlit) and Command Line Interface
- **Real-time Processing**: Instant feedback classification and storage

## 🏗️ System Architecture

```
├── LangGraph Workflow Engine
│   ├── Feedback Classification Node
│   ├── Priority Evaluation Node
│   └── Database Storage Node
├── Google Gemini AI Integration
├── SQLite Database Management
├── Advanced Web Interface (Streamlit)
├── Command Line Interface
└── Comprehensive Reporting System
```

## 📋 Features

### Core Functionality
- **AI Classification**: Categorizes feedback into Positive, Negative, Critical, or General
- **Priority Detection**: Automatically flags repeated negative/critical feedback as Top Priority
- **State Management**: Robust workflow orchestration using LangGraph
- **Data Persistence**: SQLite database with optimized schema and indexing

### User Interfaces
- **Streamlit Web App**: Interactive dashboard with real-time analytics
- **CLI Interface**: Command-line tools for batch processing and automation
- **Programmatic API**: Python module for integration with other systems

### Analytics & Reporting
- **Real-time Statistics**: Live dashboard with key performance indicators
- **Trend Analysis**: Time-series visualization of feedback patterns
- **CSV Export**: Comprehensive data export functionality
- **AI-Generated Insights**: Automated recommendations based on feedback analysis

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Google Gemini API key

### Installation

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd new_enhancement
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   Create a `.env` file with your API credentials:
   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   LANGSMITH_API_KEY=your_langsmith_key_here
   LANGSMITH_PROJECT=your_project_name
   ```

4. **Initialize System**
   ```bash
   python main.py status
   ```

### Running the Application

#### Web Interface (Recommended)
```bash
python main.py streamlit
```
Access the application at `http://localhost:8501`

#### Command Line Interface
```bash
# Interactive mode
python main.py cli interactive

# Process single feedback
python main.py cli process "The service was excellent!"

# View statistics
python main.py cli stats

# Export data
python main.py cli export feedback_data.csv
```

## 📊 Usage Examples

### Processing Feedback

#### Web Interface
1. Navigate to "Submit Feedback" page
2. Enter customer feedback text
3. Click "Process Feedback"
4. View classification results and priority assignment

#### CLI
```bash
# Process feedback
python main.py cli process "The delivery was delayed and the food was cold"

# Output:
# ✅ FEEDBACK PROCESSED SUCCESSFULLY
# 📝 Feedback ID: 123
# 🏷️  Category: Negative
# 🔥 Priority: Normal
# 🎯 Confidence: 85.2%
```

#### Python Module
```python
from main import FeedbackClassificationSystem

system = FeedbackClassificationSystem()
result = system.process_single_feedback("Great service, very satisfied!")

print(f"Category: {result['category']}")
print(f"Priority: {result['priority']}")
print(f"Confidence: {result['confidence_score']:.1%}")
```

### Analytics and Reporting

#### Generate Reports
```bash
# CSV export
python main.py cli export feedback_report.csv

# Summary report
python main.py cli report summary.json

# View top priority issues
python main.py cli priority
```

#### Web Dashboard
- **Analytics Dashboard**: Real-time metrics and visualizations
- **Top Priority Issues**: List of critical feedback requiring attention
- **Data Export**: Download reports in CSV and JSON formats

## 🏷️ Classification Categories

The system classifies feedback into four categories:

1. **Critical**: Extreme dissatisfaction, anger, or serious issues
   - Keywords: "angry", "worst", "terrible", "pathetic", "hate"
   - Actions: Immediate escalation, contact within 24 hours

2. **Negative**: Dissatisfaction or problems requiring attention
   - Keywords: "delay", "slow", "bad", "not satisfied", "disappointed"
   - Actions: Process improvement, follow-up required

3. **Positive**: Satisfaction, happiness, or praise
   - Keywords: "good", "excellent", "satisfied", "great", "amazing"
   - Actions: Leverage success, identify best practices

4. **General**: Neutral, informational, or unclear sentiment
   - Actions: Standard processing, monitor for patterns

## 🔥 Priority System

The system automatically assigns priorities based on feedback patterns:

- **Normal Priority**: Default for all feedback
- **Top Priority**: Automatically assigned when:
  - Negative or Critical feedback count ≥ 3 (configurable)
  - Critical severity feedback is received

## 📁 Project Structure

```
new_enhancement/
├── src/
│   ├── core/
│   │   ├── models.py          # Data models and state definitions
│   │   ├── config.py          # Configuration management
│   │   ├── ai_classifier.py   # Google Gemini AI integration
│   │   └── workflow.py        # LangGraph workflow engine
│   ├── database/
│   │   └── manager.py         # SQLite database management
│   ├── ui/
│   │   ├── streamlit_app.py   # Web interface
│   │   └── cli.py             # Command line interface
│   └── utils/
│       └── helpers.py         # Utilities and reporting
├── data/                      # Database and exports
├── tests/                     # Test suite
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
├── .env                       # Environment configuration
└── README.md                  # This file
```

## 🔧 Configuration

### Environment Variables
- `GOOGLE_API_KEY`: Required - Google Gemini API key
- `LANGSMITH_API_KEY`: Optional - For tracing and monitoring
- `LANGSMITH_PROJECT`: Optional - Project name for traces

### System Settings
- Priority threshold: 3 negative/critical feedback items (configurable)
- AI model: Google Gemini 1.5 Flash
- Classification temperature: 0.1 (low randomness)
- Database: SQLite with automatic indexing

## 📈 Analytics Features

### Key Metrics
- Total feedback count
- Category distribution
- Priority breakdown
- Average confidence scores
- Daily submission trends

### Visualizations
- Pie charts for category distribution
- Bar charts for priority analysis
- Time series for trend analysis
- Confidence score histograms

### AI-Generated Insights
- Automatic pattern detection
- Actionable recommendations
- Priority escalation alerts
- Performance trend analysis

## 🚦 API Reference

### Core Classes

#### `FeedbackClassificationSystem`
Main system orchestrator
```python
system = FeedbackClassificationSystem()
result = system.process_single_feedback(text)
status = system.get_system_status()
```

#### `FeedbackProcessingWorkflow`
LangGraph workflow engine
```python
workflow = FeedbackProcessingWorkflow()
result = workflow.process_feedback(text)
stats = workflow.get_workflow_statistics()
```

#### `DatabaseManager`
Database operations
```python
db = DatabaseManager()
records = db.get_all_feedback()
priority_items = db.get_top_priority_feedback()
```

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

Test coverage includes:
- AI classification accuracy
- Database operations
- Workflow state management
- Priority logic validation
- Data validation and sanitization

## 📊 Performance

### Benchmarks
- Average classification time: < 2 seconds
- Database query performance: < 100ms
- Memory usage: < 50MB for typical workloads
- Concurrent processing: Supports multiple users

### Scalability
- SQLite database: Suitable for up to 100K records
- AI processing: Limited by Google API rate limits
- Web interface: Handles 10+ concurrent users

## 🔒 Security

### Data Protection
- Input sanitization and validation
- SQL injection prevention
- Environment variable protection
- Secure API key management

### Privacy
- No personally identifiable information logged
- Feedback text stored locally only
- Optional data anonymization features

## 🛠️ Troubleshooting

### Common Issues

1. **API Key Error**
   ```
   Solution: Verify GOOGLE_API_KEY in .env file
   ```

2. **Database Connection Error**
   ```
   Solution: Check database permissions and disk space
   ```

3. **Import Errors**
   ```
   Solution: Install dependencies with pip install -r requirements.txt
   ```

4. **Classification Timeout**
   ```
   Solution: Check internet connection and API quota
   ```

### Debug Mode
Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🎯 Advanced Usage

### Custom Classification
Extend the AI classifier for domain-specific categories:
```python
from src.core.ai_classifier import AIClassificationService

class CustomClassifier(AIClassificationService):
    def get_custom_categories(self):
        return ["Technical", "Billing", "Service", "Product"]
```

### Workflow Customization
Add custom processing nodes:
```python
workflow.add_node("custom_processing", custom_node_function)
workflow.add_edge("classify_feedback", "custom_processing")
```

### Database Extensions
Add custom tables and queries:
```python
db.execute("CREATE TABLE custom_analytics (...)")
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Implement changes with tests
4. Submit a pull request

### Development Setup
```bash
pip install -r requirements-dev.txt
pre-commit install
```

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- LangGraph for workflow orchestration
- Google Gemini for AI capabilities
- Streamlit for rapid UI development
- SQLite for reliable data storage

## 📞 Support

For issues and questions:
- Create GitHub issues for bugs
- Use discussions for questions
- Check documentation for guides

---

**Built with ❤️ using LangGraph, Google Gemini AI, and modern Python technologies**
