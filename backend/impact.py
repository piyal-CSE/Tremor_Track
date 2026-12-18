"""Normalize public USGS event products without deriving new loss estimates."""
import math
import time

# USGS PDL product documentation: root-level LossPAGER filenames and
# ShakeMap download/ paths. Some historical products use the alternate layout.
PRODUCT_FILES = {
    'shakemap': ('intensity.jpg', 'intensity.png', 'grid.xml', 'summary.pdf', 'pga.jpg', 'pgv.jpg'),
    'losspager': ('onepager.pdf', 'summary.pdf', 'pager.xml', 'exposure.png',
                  'exposure.pdf', 'alertfatal.png', 'alertfatal.pdf', 'alertecon.png',
                  'alertecon.pdf', 'json/exposures.json', 'json/alerts.json', 'json/losses.json'),
}


def number(value, minimum=None, maximum=None):
    if isinstance(value, bool):
        return None
    try:
        n = float(value)
        if not math.isfinite(n) or (minimum is not None and n < minimum) or (maximum is not None and n > maximum):
            return None
        return n
    except (ValueError, TypeError, OverflowError):
        return None


def alert(value):
    return value.lower() if isinstance(value, str) and value.lower() in ('green', 'yellow', 'orange', 'red') else None


def obj(value):
    return value if isinstance(value, dict) else {}


def normalize_products(raw, safe_url):
    out = {}
    for kind, filenames in PRODUCT_FILES.items():
        candidates = obj(raw).get(kind)
        candidates = [p for p in candidates if isinstance(p, dict) and str(p.get('status', '')).upper() != 'DELETE'] if isinstance(candidates, list) else []
        candidates.sort(key=lambda p: (number(p.get('preferredWeight')) or 0, number(p.get('updateTime'), 0) or 0), reverse=True)
        result = []
        for p in candidates[:20]:
            contents = obj(p.get('contents'))
            links = {}
            # Preserve original content keys for existing API clients.
            for name in filenames:
                for key in (name, 'download/' + name):
                    url = safe_url(obj(contents.get(key)).get('url'))
                    if url:
                        links[key] = url
            props = obj(p.get('properties'))
            result.append({'updateTime': number(p.get('updateTime'), 0, 8640000000000000),
                           'source': p.get('source') if isinstance(p.get('source'), str) else None,
                           'links': links, 'alertlevel': alert(props.get('alertlevel')),
                           'maxmmi': number(props.get('maxmmi'), 0, 12)})
        out[kind] = result
    return out


def build_report(event_id, detail, safe_url):
    p = detail['properties']
    if not isinstance(p, dict):
        raise ValueError('Invalid USGS event properties')
    products = normalize_products(p.get('products'), safe_url)
    preferred = next(iter(products['losspager']), {})
    flag = p.get('tsunami')
    return {
        'event_id': event_id,
        'reported_mmi': number(p.get('mmi'), 0, 12),
        'reported_cdi': number(p.get('cdi'), 0, 12),
        'pager_alert': alert(p.get('alert')) or preferred.get('alertlevel'),
        'tsunami_flag': flag if type(flag) is int and flag in (0, 1) else None,
        'felt_reports': number(p.get('felt'), 0),
        'official_event': safe_url(p.get('url')),
        'event_updated': number(p.get('updated'), 0, 8640000000000000),
        'retrieved_at': int(time.time() * 1000),
        'products': products,
        'note': 'Missing fields mean unavailable, not zero impact. PAGER estimates are modeled, not confirmed losses. Tsunami flag is not an official warning.',
    }
