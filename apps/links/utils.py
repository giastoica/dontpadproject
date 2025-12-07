import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS

def fetch_url_metadata(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        title = soup.title.string.strip() if soup.title else None
        
        description = None
        # Try to find meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'}) or soup.find('meta', attrs={'property': 'og:description'})
        if meta_desc:
            description = meta_desc.get('content', '').strip()
            
        return {
            'title': title,
            'description': description
        }
    except Exception as e:
        print(f"Error fetching metadata for {url}: {e}")
        return None

def get_url_for_topic(topic):
    """
    Attempts to find a URL for a given topic.
    1. Checks internal dictionary of common tech sites.
    2. Tries DuckDuckGo search.
    3. Falls back to a Google Search URL.
    """
    topic_lower = topic.lower()
    
    # 1. Internal Dictionary
    common_sites = {
        'python': 'https://www.python.org',
        'django': 'https://www.djangoproject.com',
        'google': 'https://www.google.com',
        'github': 'https://github.com',
        'stackoverflow': 'https://stackoverflow.com',
        'reddit': 'https://www.reddit.com',
        'hacker news': 'https://news.ycombinator.com',
        'react': 'https://react.dev',
        'vue': 'https://vuejs.org',
        'angular': 'https://angular.io',
        'docker': 'https://www.docker.com',
        'kubernetes': 'https://kubernetes.io',
        'aws': 'https://aws.amazon.com',
        'microsoft': 'https://www.microsoft.com',
        'openai': 'https://openai.com',
        'linux': 'https://www.kernel.org',
        'ubuntu': 'https://ubuntu.com',
        'mozilla': 'https://www.mozilla.org',
        'mdn': 'https://developer.mozilla.org',
        'w3schools': 'https://www.w3schools.com',
        'youtube': 'https://www.youtube.com',
        'netflix': 'https://www.netflix.com',
        'twitter': 'https://twitter.com',
        'x': 'https://twitter.com',
        'facebook': 'https://www.facebook.com',
        'instagram': 'https://www.instagram.com',
        'linkedin': 'https://www.linkedin.com',
    }
    
    # Exact match only for common sites to avoid generic links for specific queries
    # e.g. "Microsoft Azure" should not return "microsoft.com"
    if topic_lower in common_sites:
        return common_sites[topic_lower]
        
    # 2. Try Search (First priority for specific topics)
            
    # 2. Try Search (Best Effort)
    try:
        results = DDGS().text(topic, max_results=1)
        if results and len(results) > 0:
            return results[0]['href']
    except:
        pass
        
    # 3. Fallback
    return f"https://www.google.com/search?q={topic.replace(' ', '+')}"
