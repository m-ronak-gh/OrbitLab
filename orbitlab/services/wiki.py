import requests

CONCEPT_WIKI_MAP = {
    'keplers_laws':      'Kepler%27s_laws_of_planetary_motion',
    'two_body':          'Two-body_problem',
    'three_body':        'Three-body_problem',
    'lagrange_points':   'Lagrange_point',
    'orbital_mechanics': 'Orbital_mechanics',
    'escape_velocity':   'Escape_velocity',
    'hill_sphere':       'Hill_sphere',
    'tidal_locking':     'Tidal_locking',
    'hohmann':           'Hohmann_transfer_orbit',
    'vis_viva':          'Vis-viva_equation',
}

# Human-readable labels for display
CONCEPT_LABELS = {
    'keplers_laws':      "Kepler's Laws",
    'two_body':          'Two-Body Problem',
    'three_body':        'Three-Body Problem',
    'lagrange_points':   'Lagrange Points',
    'orbital_mechanics': 'Orbital Mechanics',
    'escape_velocity':   'Escape Velocity',
    'hill_sphere':       'Hill Sphere',
    'tidal_locking':     'Tidal Locking',
    'hohmann':           'Hohmann Transfer',
    'vis_viva':          'Vis-Viva Equation',
}


def fetch_wiki_summary(page_key):
    title = CONCEPT_WIKI_MAP.get(page_key)
    if not title:
        return None
    try:
        url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{title}'
        r = requests.get(url, timeout=5,
                         headers={'User-Agent': 'OrbitLab (educational)'})
        if r.status_code == 200:
            d = r.json()
            return {
                'title':   d.get('title', ''),
                'extract': d.get('extract', ''),
                'url':     d.get('content_urls', {}).get('desktop', {}).get('page', ''),
            }
    except Exception:
        pass
    return None
