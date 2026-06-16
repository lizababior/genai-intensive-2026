import re
import time
import logging
import xml.etree.ElementTree as ET
import requests
from flask import Flask, jsonify, render_template, request

# Initialize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"

# In-memory cache for parsed releases
cache = {
    "releases": None,
    "last_fetched": 0,
    "ttl": 3600  # cache duration: 1 hour (in seconds)
}

def clean_html_tags(html_str):
    """
    Cleans HTML tags and formats links for a text-only representation (like a Tweet).
    """
    # Replace <a href="url">text</a> with "text (url)" if url starts with http
    def replace_link(match):
        href = match.group(1)
        text = match.group(2)
        text_clean = re.sub(r'<[^>]+>', '', text)
        if href.startswith('http'):
            # Truncate long URLs slightly if desired, but standard Twitter intent handles links well
            return f"{text_clean} ({href})"
        return text_clean

    temp = re.sub(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', replace_link, html_str, flags=re.DOTALL | re.IGNORECASE)
    temp = re.sub(r'<[^>]+>', '', temp)
    # Replace multiple spaces/newlines with a single space
    temp = re.sub(r'\s+', ' ', temp).strip()
    return temp

def split_html_content(html):
    """
    Splits the composite release notes HTML into separate release items by parsing <h3> tags.
    """
    pattern = re.compile(r'<h3>(.*?)</h3>', re.IGNORECASE)
    matches = list(pattern.finditer(html))
    
    items = []
    for i in range(len(matches)):
        start = matches[i].end()
        end = matches[i+1].start() if i + 1 < len(matches) else len(html)
        
        category = matches[i].group(1).strip()
        item_html = html[start:end].strip()
        item_text = clean_html_tags(item_html)
        
        items.append({
            'category': category,
            'content_html': item_html,
            'content_text': item_text
        })
        
    if not items and html.strip():
        items.append({
            'category': 'Update',
            'content_html': html.strip(),
            'content_text': clean_html_tags(html)
        })
        
    return items

def fetch_and_parse_notes(force_refresh=False):
    """
    Fetches the BigQuery Release Notes RSS/Atom feed and parses it.
    Uses in-memory cache if not expired or forced.
    """
    current_time = time.time()
    
    if not force_refresh and cache["releases"] is not None and (current_time - cache["last_fetched"]) < cache["ttl"]:
        logger.info("Serving releases from cache")
        return cache["releases"]
    
    logger.info("Fetching release notes from Google source")
    try:
        response = requests.get(FEED_URL, timeout=10)
        response.raise_for_status()
        
        root = ET.fromstring(response.content)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        entries = []
        for entry_elem in root.findall('atom:entry', ns):
            title = entry_elem.find('atom:title', ns).text  # e.g., "June 15, 2026"
            updated = entry_elem.find('atom:updated', ns).text
            
            # Find alternate link
            link_elem = entry_elem.find('atom:link[@rel="alternate"]', ns)
            if link_elem is None:
                link_elem = entry_elem.find('atom:link', ns)
            link = link_elem.get('href') if link_elem is not None else ""
            
            content_elem = entry_elem.find('atom:content', ns)
            raw_html = content_elem.text if content_elem is not None else ""
            
            items = split_html_content(raw_html)
            for idx, item in enumerate(items):
                entries.append({
                    'id': f"{entry_elem.find('atom:id', ns).text or title}_{idx}",
                    'date': title,
                    'updated': updated,
                    'link': link,
                    'category': item['category'],
                    'content_html': item['content_html'],
                    'content_text': item['content_text']
                })
                
        # Cache results
        cache["releases"] = entries
        cache["last_fetched"] = current_time
        return entries
        
    except Exception as e:
        logger.error(f"Error fetching or parsing feed: {e}")
        # Return stale cache if available, else raise exception
        if cache["releases"] is not None:
            logger.warning("Returning stale cache due to fetch error")
            return cache["releases"]
        raise

@app.route('/')
def home():
    # Renders the index.html template
    return render_template('index.html')

@app.route('/api/releases')
def get_releases():
    """
    API endpoint to retrieve release notes.
    Supports a query parameter ?refresh=true to force re-fetch.
    """
    force_refresh = request.args.get('refresh', 'false').lower() == 'true'
    try:
        releases = fetch_and_parse_notes(force_refresh=force_refresh)
        return jsonify({
            'success': True,
            'count': len(releases),
            'releases': releases,
            'cached_at': cache["last_fetched"]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
