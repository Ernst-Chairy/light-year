"""Canonical copyright notice, with a generated fallback and live civil year."""
from datetime import date
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def copyright_notice():
    return f'<span>© <span data-copyright-year>{date.today().year}</span> Isaac Cheney</span>'

def copyright_script():
    digest=sha256((ROOT/'home/copyright.js').read_bytes()).hexdigest()[:12]
    return f'<script defer src="/home/copyright.js?v={digest}"></script>'
