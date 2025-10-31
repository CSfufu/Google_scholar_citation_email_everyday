"""
Google Scholar citation scraper module.
Supports both scholarly library and SerpAPI for scraping.
"""

import time
import logging
import requests
from typing import Dict, List, Optional

try:
    from scholarly import scholarly, ProxyGenerator
    SCHOLARLY_AVAILABLE = True
except ImportError:
    SCHOLARLY_AVAILABLE = False
    logging.warning("scholarly library not available")

logger = logging.getLogger(__name__)


class ScholarScraper:
    """Scraper for Google Scholar citation data."""
    
    def __init__(self, user_id: str, max_retries: int = 3, retry_delay: int = 5, 
                 use_serpapi: bool = False, serpapi_key: str = None, language: str = "en"):
        """
        Initialize the scraper.
        
        Args:
            user_id: Google Scholar user ID
            max_retries: Maximum number of retry attempts
            retry_delay: Delay between retries in seconds
            use_serpapi: Whether to use SerpAPI instead of scholarly library
            serpapi_key: SerpAPI key (required if use_serpapi is True)
            language: Language for Google Scholar (e.g., 'en', 'zh-CN')
        """
        self.user_id = user_id
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.use_serpapi = use_serpapi
        self.serpapi_key = serpapi_key
        self.language = language
        
        if self.use_serpapi and not self.serpapi_key:
            raise ValueError("SerpAPI key is required when use_serpapi is True")
        
        if not self.use_serpapi and not SCHOLARLY_AVAILABLE:
            raise ValueError("scholarly library is not available. Please install it or use SerpAPI.")
    
    def setup_proxy(self) -> None:
        """Set up proxy for scholarly (optional, helps avoid rate limiting)."""
        try:
            pg = ProxyGenerator()
            # Try to use free proxies (may not always work)
            success = pg.FreeProxies()
            if success:
                scholarly.use_proxy(pg)
                logger.info("Proxy setup successful")
            else:
                logger.warning("Failed to setup proxy, continuing without proxy")
        except Exception as e:
            logger.warning(f"Proxy setup failed: {e}, continuing without proxy")
    
    def get_author_data_serpapi(self) -> Optional[Dict]:
        """
        Fetch author data from Google Scholar using SerpAPI.
        
        Returns:
            Dictionary containing author data or None if failed
        """
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Fetching author data via SerpAPI (attempt {attempt + 1}/{self.max_retries})")
                
                # Build SerpAPI request URL
                params = {
                    'engine': 'google_scholar_author',
                    'author_id': self.user_id,
                    'hl': self.language,
                    'api_key': self.serpapi_key,
                    'num': 100  # Get up to 100 articles
                }
                
                # Make request to SerpAPI
                response = requests.get('https://serpapi.com/search.json', params=params, timeout=30)
                response.raise_for_status()
                
                data = response.json()
                
                # Check for errors
                if 'error' in data:
                    raise Exception(f"SerpAPI error: {data['error']}")
                
                logger.info("Successfully fetched author data from SerpAPI")
                return data
                
            except Exception as e:
                logger.error(f"Attempt {attempt + 1} failed: {e}")
                if attempt < self.max_retries - 1:
                    logger.info(f"Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    logger.error("All retry attempts failed")
                    return None
        
        return None
    
    def get_author_data_scholarly(self) -> Optional[Dict]:
        """
        Fetch author data from Google Scholar using scholarly library.
        
        Returns:
            Dictionary containing author data or None if failed
        """
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Fetching author data via scholarly (attempt {attempt + 1}/{self.max_retries})")
                
                # Search for author by ID
                author = scholarly.search_author_id(self.user_id)
                
                # Fill with all available information
                author_data = scholarly.fill(author, sections=['basics', 'publications'])
                
                return author_data
                
            except Exception as e:
                logger.error(f"Attempt {attempt + 1} failed: {e}")
                if attempt < self.max_retries - 1:
                    logger.info(f"Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    logger.error("All retry attempts failed")
                    return None
        
        return None
    
    def get_author_data(self) -> Optional[Dict]:
        """
        Fetch author data from Google Scholar.
        Uses SerpAPI if configured, otherwise falls back to scholarly library.
        
        Returns:
            Dictionary containing author data or None if failed
        """
        if self.use_serpapi:
            return self.get_author_data_serpapi()
        else:
            return self.get_author_data_scholarly()
    
    def parse_citation_data_serpapi(self, author_data: Dict) -> Dict:
        """
        Parse author data from SerpAPI and extract citation information.
        
        Args:
            author_data: Raw author data from SerpAPI
            
        Returns:
            Parsed citation data
        """
        if not author_data:
            return {
                'success': False,
                'error': 'No author data available'
            }
        
        try:
            # Extract basic info
            author_info = author_data.get('author', {})
            name = author_info.get('name', 'Unknown')
            affiliation = author_info.get('affiliations', 'Unknown')
            
            # Extract citation stats from cited_by table
            cited_by_data = author_data.get('cited_by', {})
            citation_table = cited_by_data.get('table', [])
            
            total_citations = 0
            h_index = 0
            i10_index = 0
            
            for item in citation_table:
                if 'citations' in item:
                    total_citations = item['citations'].get('all', 0)
                elif 'h_index' in item:
                    h_index = item['h_index'].get('all', 0)
                elif 'i10_index' in item:
                    i10_index = item['i10_index'].get('all', 0)
            
            # Extract publications
            publications = []
            for article in author_data.get('articles', []):
                cited_by_info = article.get('cited_by', {})
                # Ensure citations is always an integer, handle None values
                citations = cited_by_info.get('value', 0) if cited_by_info else 0
                citations = citations if citations is not None else 0
                
                pub_info = {
                    'title': article.get('title', 'Unknown'),
                    'citations': citations,
                    'year': article.get('year', 'N/A'),
                    'authors': article.get('authors', 'Unknown'),
                    'venue': article.get('publication', 'N/A'),
                    'link': article.get('link', '')
                }
                publications.append(pub_info)
            
            # Sort publications by citations (descending)
            publications.sort(key=lambda x: x['citations'] if x['citations'] is not None else 0, reverse=True)
            
            return {
                'success': True,
                'name': name,
                'affiliation': affiliation,
                'total_citations': total_citations,
                'h_index': h_index,
                'i10_index': i10_index,
                'publications': publications,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            logger.error(f"Error parsing SerpAPI citation data: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def parse_citation_data_scholarly(self, author_data: Dict) -> Dict:
        """
        Parse author data from scholarly library and extract citation information.
        
        Args:
            author_data: Raw author data from scholarly
            
        Returns:
            Parsed citation data
        """
        if not author_data:
            return {
                'success': False,
                'error': 'No author data available'
            }
        
        try:
            # Extract basic info
            name = author_data.get('name', 'Unknown')
            affiliation = author_data.get('affiliation', 'Unknown')
            
            # Extract citation stats
            citedby = author_data.get('citedby', 0)
            h_index = author_data.get('hindex', 0)
            i10_index = author_data.get('i10index', 0)
            
            # Extract publications
            publications = []
            for pub in author_data.get('publications', []):
                # Ensure citations is always an integer
                citations = pub.get('num_citations', 0)
                citations = citations if citations is not None else 0
                
                pub_info = {
                    'title': pub.get('bib', {}).get('title', 'Unknown'),
                    'citations': citations,
                    'year': pub.get('bib', {}).get('pub_year', 'N/A'),
                    'authors': pub.get('bib', {}).get('author', 'Unknown'),
                    'venue': pub.get('bib', {}).get('venue', 'N/A')
                }
                publications.append(pub_info)
            
            # Sort publications by citations (descending)
            publications.sort(key=lambda x: x['citations'] if x['citations'] is not None else 0, reverse=True)
            
            return {
                'success': True,
                'name': name,
                'affiliation': affiliation,
                'total_citations': citedby,
                'h_index': h_index,
                'i10_index': i10_index,
                'publications': publications,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            logger.error(f"Error parsing scholarly citation data: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def parse_citation_data(self, author_data: Dict) -> Dict:
        """
        Parse author data and extract citation information.
        
        Args:
            author_data: Raw author data from SerpAPI or scholarly
            
        Returns:
            Parsed citation data
        """
        if self.use_serpapi:
            return self.parse_citation_data_serpapi(author_data)
        else:
            return self.parse_citation_data_scholarly(author_data)
    
    def get_citation_data(self) -> Dict:
        """
        Get complete citation data for the author.
        
        Returns:
            Dictionary containing parsed citation data
        """
        logger.info(f"Starting citation data collection for user: {self.user_id}")
        
        # Get raw author data
        author_data = self.get_author_data()
        
        # Parse and return
        citation_data = self.parse_citation_data(author_data)
        
        if citation_data.get('success'):
            logger.info(f"Successfully retrieved citation data: {citation_data['total_citations']} total citations")
        else:
            logger.error(f"Failed to retrieve citation data: {citation_data.get('error')}")
        
        return citation_data


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("Scholar scraper module - use main.py to run the monitor")

