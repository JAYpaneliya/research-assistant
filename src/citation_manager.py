"""
Citation Manager: Formats and manages source citations
"""

class CitationManager:
    """Manages source citations and formatting"""
    
    @staticmethod
    def format_citations(sources):
        """
        Format sources into citation list
        
        Args:
            sources (list): List of source dictionaries
            
        Returns:
            str: Formatted HTML citations
        """
        if not sources:
            return "<p>No sources cited.</p>"
        
        citations_html = "<ol class='citations-list'>"
        
        for source in sources:
            citations_html += f"""
            <li>
                <strong>{source['title']}</strong><br>
                <a href="{source['url']}" target="_blank" rel="noopener">{source['url']}</a>
            </li>
            """
        
        citations_html += "</ol>"
        return citations_html
    
    @staticmethod
    def validate_sources(sources):
        """Validate that sources have required fields"""
        required_fields = ['title', 'url']
        
        for source in sources:
            for field in required_fields:
                if field not in source or not source[field]:
                    return False
        return True