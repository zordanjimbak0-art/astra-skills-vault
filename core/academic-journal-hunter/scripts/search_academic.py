import sys
import json
import urllib.request
import urllib.parse

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def search_crossref(query, rows=5):
    encoded_q = urllib.parse.quote(query)
    url = f"https://api.crossref.org/works?query={encoded_q}&rows={rows}&select=DOI,title,author,published,container-title"
    headers = {"User-Agent": "AstraAcademicHunter/1.0 (mailto:daffa@astra.ai)"}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=12) as response:
            data = json.loads(response.read().decode('utf-8'))
            items = data.get('message', {}).get('items', [])
            results = []
            for item in items:
                title = item.get('title', ['Tanpa Judul'])[0]
                doi = item.get('DOI', '')
                journal = item.get('container-title', ['Jurnal Tidak Diketahui'])[0]
                year = ''
                if 'published' in item and 'date-parts' in item['published']:
                    dp = item['published']['date-parts']
                    if dp and dp[0]:
                        year = str(dp[0][0])
                authors = []
                for a in item.get('author', []):
                    f = a.get('family', '')
                    g = a.get('given', '')
                    authors.append(f"{f}, {g[0]}." if f and g else f)
                author_str = ', '.join(authors) if authors else 'Anonim'
                results.append({
                    'title': title,
                    'authors': author_str,
                    'year': year,
                    'journal': journal,
                    'doi': doi,
                    'citation_apa': f"{author_str} ({year}). {title}. {journal}. https://doi.org/{doi}"
                })
            return results
    except Exception as e:
        print(f"Error searching Crossref: {e}")
        return []

if __name__ == '__main__':
    q = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else 'offset printing make ready waste packaging'
    print(f'Mencari literatur untuk: "{q}"')
    res = search_crossref(q)
    for i, r in enumerate(res, 1):
        print(f"[{i}] {r['citation_apa']}")
