"""Apply the approved Learn navigation signature without changing page content.

Course generators use this one helper; static non-life pages and the native
library editions use the same idempotent byte-level transform.
"""
import re

# Shared assets are content-versioned by the portal navigation foundation.
SHARED_CSS = "/home/poetic-navigation.css?v=548e65f58380"
SHARED_JS = "/home/poetic-navigation.js?v=1cb9872860ac"
LEARN_CSS = "/home/learn-navigation.css?v=d99f7db8ea78"
LEARN_JS = "/home/learn-navigation.js?v=f088c63d8587"

def with_navigation(source):
    # Only the first page mast is changed; content headings and breadcrumbs
    # keep their own reading styles. Defer ordering is intentional: the
    # existing course controller builds the live mast before our opt-in.
    source, count = re.subn(r'<header class="(header (?:library-mast|shell ly-mast)|site-header)"(?: data-poetic-navigation)?>',
                            r'<header class="\1" data-poetic-navigation>', source, count=1)
    if count != 1:
        raise ValueError("Expected one published Learn masthead")
    links = (f'<link rel="stylesheet" href="{SHARED_CSS}">'
             f'<link rel="stylesheet" href="{LEARN_CSS}">'
             f'<script defer src="{LEARN_JS}"></script>'
             f'<script defer src="{SHARED_JS}"></script>')
    # Leave an already identical inclusion in its original position to avoid
    # moving a native edition's own generated inline style or metadata.
    if links in source:
        return source
    source = re.sub(r'<link rel="stylesheet" href="/home/(?:poetic|learn)-navigation\.css(?:\?v=[^"]*)?">', '', source)
    source = re.sub(r'<script defer src="/home/(?:poetic|learn)-navigation\.js(?:\?v=[^"]*)?"></script>', '', source)
    return source.replace('</head>', links+'</head>', 1)
