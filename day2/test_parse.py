import xml.etree.ElementTree as ET
import requests
import re

FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"

def clean_html_tags(html_str):
    # Replace <a href="url">text</a> with "text (url)" or just keep the text
    def replace_link(match):
        href = match.group(1)
        text = match.group(2)
        text_clean = re.sub(r'<[^>]+>', '', text)
        if href.startswith('http'):
            return f"{text_clean} ({href})"
        return text_clean

    temp = re.sub(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', replace_link, html_str, flags=re.DOTALL | re.IGNORECASE)
    temp = re.sub(r'<[^>]+>', '', temp)
    temp = re.sub(r'\s+', ' ', temp).strip()
    return temp

def split_html_content(html):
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

def fetch_and_parse_notes():
    response = requests.get(FEED_URL)
    response.raise_for_status()
    root = ET.fromstring(response.content)
    ns = {'atom': 'http://www.w3.org/2005/Atom'}
    
    entries = []
    for entry_elem in root.findall('atom:entry', ns):
        title = entry_elem.find('atom:title', ns).text
        updated = entry_elem.find('atom:updated', ns).text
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
            
    return entries

if __name__ == "__main__":
    entries = fetch_and_parse_notes()
    print(f"Total entries: {len(entries)}")
    for i in range(min(5, len(entries))):
        print(f"\n--- Entry {i+1} ---")
        print(f"Date: {entries[i]['date']}")
        print(f"Category: {entries[i]['category']}")
        print(f"Text Preview: {entries[i]['content_text'][:150]}...")
        print(f"HTML Preview: {entries[i]['content_html'][:150]}...")
