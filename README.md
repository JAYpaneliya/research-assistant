# Research Assistant 🔍

A web-based research assistant that answers questions by searching the web and synthesizing information from multiple sources using AI.

## Features

✅ Intelligent query decomposition  
✅ Multi-source web search  
✅ AI-powered answer synthesis  
✅ Proper source citations  
✅ Clean, responsive UI  
✅ Error handling and validation  

## How It Works

1. **Query Decomposition**: User's question is broken down into 2-4 targeted search queries using GPT
2. **Web Search**: Each query is searched using Tavily Search API
3. **Synthesis**: GPT analyzes all search results and generates a comprehensive answer
4. **Citation**: Sources are properly cited and displayed to the user

## Tech Stack

- **Backend**: Python 3.8+, Flask
- **LLM**: OpenRouter
- **Search**: Tavily Search API
- **Frontend**: HTML, CSS, JavaScript

## Prerequisites

- Python 3.8 or higher
- OPENROUTER_API_KEY
- Tavily API key

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/research-assistant.git
cd research-assistant
```

### 2. Create virtual environment
```bash
python -m venv venv

# Activate:
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
Create a `.env` file in the project root:
```env
OPENROUTER_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
FLASK_SECRET_KEY=your_random_secret_key_here
```

## Usage

### Running the Application
```bash
python app.py
```

Visit: `http://localhost:5000`

### Example Questions

- What are the latest developments in quantum computing?
- How does climate change affect ocean ecosystems?
- What are the health benefits of Mediterranean diet?
- Explain the recent changes in cryptocurrency regulations

### API Usage

You can also use the research endpoint directly:
```bash
curl -X POST http://localhost:5000/research \
  -H "Content-Type: application/json" \
  -d '{"question": "What is artificial intelligence?"}'
```

## Project Structure