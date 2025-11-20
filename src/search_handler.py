"""
Search Handler: Executes web searches and retrieves results
"""
from tavily import TavilyClient
from config import Config

class SearchHandler:
    """Handles web search operations"""
    
    def __init__(self):
        self.client = TavilyClient(api_key=Config.TAVILY_API_KEY)
    
    def search(self, queries):
        """
        Execute searches for multiple queries
        
        Args:
            queries (list): List of search query strings
            
        Returns:
            list: List of search result dictionaries
        """
        all_results = []
        
        for query in queries:
            try:
                # Perform search
                response = self.client.search(
                    query=query,
                    max_results=Config.MAX_SEARCH_RESULTS,
                    search_depth="basic"
                )
                
                # Extract relevant information
                for result in response.get('results', []):
                    all_results.append({
                        'title': result.get('title', 'Untitled'),
                        'url': result.get('url', ''),
                        'content': result.get('content', ''),
                        'score': result.get('score', 0),
                        'query': query
                    })
                    
            except Exception as e:
                print(f"Error searching for '{query}': {e}")
                continue
        
        # Remove duplicates based on URL
        unique_results = []
        seen_urls = set()
        
        for result in all_results:
            if result['url'] not in seen_urls:
                seen_urls.add(result['url'])
                unique_results.append(result)
        
        # Sort by relevance score
        unique_results.sort(key=lambda x: x.get('score', 0), reverse=True)
        
        return unique_results[:10]  # Return top 10 results