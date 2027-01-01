"""Shared static document shell for the commercial learning rooms.

Keep the document structure, accessibility controls and asset order here.
Course builders provide their own trusted, authored lesson body and navigation
records. All labels, URLs and attributes passed as data are escaped.
"""
from html import escape
from learn_navigation import with_navigation

def h(value):
    return escape(str(value),quote=True)

def links(records):
    return ''.join(f'<a href="{h(url)}" data-en="{h(en)}">{h(zh)}</a>'
                   for url,zh,en in records)

def commercial_shell(*, section, zh, en, canonical, main_classes, nav, footer,
                     body, styles=(), scripts=(), spacious_markup=False,
                     nav_label="Course navigation", critical_style=None):
    styles=('/learn/portal.css','/learn/excel/course.css',*styles,'/home/design.css')
    scripts=('/learn/excel/course.js',*scripts)
    css=''.join(f'<link rel="stylesheet" href="{h(url)}">' for url in styles)
    js=''.join(f'<script defer src="{h(url)}"></script>' for url in scripts)
    # Critical CSS is trusted, source-authored code, never lesson/user input.
    critical='' if critical_style is None else f'<style id="{h(critical_style[0])}">{critical_style[1]}</style>'
    head=f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080e1d"><title>{h(zh)} · Light-Year Learn</title><meta name="description" content="{h(zh+' / '+en)}"><link rel="canonical" href="{h(canonical)}"><link rel="icon" href="/home/star.svg" type="image/svg+xml">{critical}{css}{js}</head>'''
    opening=f'<body data-section="{h(section)}" data-title-zh="{h(zh)}" data-title-en="{h(en)}"><a class="skip" href="#main" data-en="Skip to content">跳到内容</a>'
    masthead='<header class="header shell ly-mast"><a class="brand ly-brand" href="https://learn.light-year.space/"><img src="/home/star.svg" width="35" height="35" alt="">Light-Year <small> / LEARN</small></a><nav aria-label="'+h(nav_label)+'">'+links(nav)+'</nav><button type="button" id="language" aria-label="Switch to English">EN</button></header>'
    main=f'<main class="{h(main_classes)}" id="main">{body}</main><footer class="shell footer">{links(footer)}</footer></body></html>'
    separator='\n' if spacious_markup else ''
    return with_navigation(head+'\n'+separator.join([opening,masthead,main]))
