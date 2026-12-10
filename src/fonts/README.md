Subset woff2 files embedded into index.html by build.py (Basic Latin, Latin-1, general punctuation, a few arrows/shapes).
Source: Google Fonts, SIL Open Font License 1.1: Barlow, Barlow Condensed (Jeremy Tribby), IBM Plex Mono (IBM).
Rebuild a subset with fonttools: pyftsubset X.ttf --unicodes="U+0020-007E,U+00A0-00FF,U+2010-2027,U+2030-203A,U+2190-2193,U+2212,U+25A0,U+25CF" --layout-features='kern,liga,tnum,lnum' --flavor=woff2
