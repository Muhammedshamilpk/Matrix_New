try:
    from duckduckgo_search import DDGS
    DDGS_AVAILABLE = True
except ImportError:
    DDGS_AVAILABLE = False
import logging

logger = logging.getLogger("search_util")

def search_company_info(company_name: str, website: str = None):
    """
    Search for company information using DuckDuckGo.
    Returns a summary of search results.
    """
    if not DDGS_AVAILABLE:
        return "Search utility not installed. Please install 'duckduckgo-search'."
    
    # Sanitize inputs
    company_name = str(company_name).strip()
    if website == "Unknown": website = None
    
    try:
        results = []
        with DDGS() as ddgs:
            # First attempt: Specific verification query
            query = f'"{company_name}"'
            if website:
                query += f' OR "{website}"'
            query += " official website linkedin contact"
            
            print(f"[SEARCH] Query: {query}")
            ddgs_gen = ddgs.text(query, max_results=8)
            for r in ddgs_gen:
                results.append(f"Title: {r['title']}\nSnippet: {r['body']}\nLink: {r['href']}\n")
            
            # Second attempt: If first yielded nothing, try broader name search
            if len(results) < 2:
                print(f"[SEARCH] Initial query weak, trying broader name search for {company_name}")
                ddgs_gen_2 = ddgs.text(f"{company_name} company details india international", max_results=5)
                for r in ddgs_gen_2:
                    results.append(f"Title: {r['title']}\nSnippet: {r['body']}\nLink: {r['href']}\n")
        
        if not results:
            return f"No trace of '{company_name}' found on the public internet. It might be a very new startup or a placeholder."
        
        return "\n---\n".join(results)
    except Exception as e:
        logger.error(f"Search failed: {e}")
        return f"Search service encountered a temporary issue. Fallback to general knowledge. Error: {str(e)}"

if __name__ == "__main__":
    # Test search
    print(search_company_info("NizzCorp"))
