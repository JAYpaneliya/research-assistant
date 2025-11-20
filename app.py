"""
Main Flask application for Research Assistant
"""
from flask import Flask, render_template, request, jsonify
from config import Config
from src.query_decomposer import QueryDecomposer
from src.search_handler import SearchHandler
from src.synthesizer import Synthesizer
from src.citation_manager import CitationManager

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Validate configuration
try:
    Config.validate()
except ValueError as e:
    print(f"Configuration Error: {e}")
    print("Please check your .env file and ensure all API keys are set.")
    exit(1)

# Initialize components
query_decomposer = QueryDecomposer()
search_handler = SearchHandler()
synthesizer = Synthesizer()
citation_manager = CitationManager()

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')

@app.route('/research', methods=['POST'])
def research():
    """
    Main research endpoint
    
    Expected JSON:
        {
            "question": "user's question here"
        }
    
    Returns:
        {
            "success": true/false,
            "question": "original question",
            "queries": ["query1", "query2"],
            "answer": "synthesized answer",
            "sources": [{title, url}],
            "error": "error message if any"
        }
    """
    try:
        # Get question from request
        data = request.get_json()
        user_question = data.get('question', '').strip()
        
        # Validate input
        if not user_question:
            return jsonify({
                'success': False,
                'error': 'Question cannot be empty'
            }), 400
        
        if len(user_question) > Config.MAX_QUERY_LENGTH:
            return jsonify({
                'success': False,
                'error': f'Question too long (max {Config.MAX_QUERY_LENGTH} characters)'
            }), 400
        
        # Step 1: Decompose question into search queries
        print(f"Decomposing question: {user_question}")
        search_queries = query_decomposer.decompose(user_question)
        print(f"Generated queries: {search_queries}")
        
        # Step 2: Execute searches
        print("Executing searches...")
        search_results = search_handler.search(search_queries)
        print(f"Found {len(search_results)} results")
        
        # Step 3: Synthesize answer
        print("Synthesizing answer...")
        synthesis_result = synthesizer.synthesize(user_question, search_results)
        
        # Step 4: Format response
        response = {
            'success': True,
            'question': user_question,
            'queries': search_queries,
            'answer': synthesis_result['answer'],
            'sources': synthesis_result['sources_used'],
            'total_sources_found': len(search_results)
        }
        
        return jsonify(response)
        
    except Exception as e:
        print(f"Error in research endpoint: {e}")
        return jsonify({
            'success': False,
            'error': f'An error occurred: {str(e)}'
        }), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    print("Starting Research Assistant...")
    print("Visit: http://localhost:5000")
    app.run(debug=Config.DEBUG, port=5000)