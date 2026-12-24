---
title: {{ .Title | jsonify (dict "noHTMLEscape" true) }}
url: {{ .Permalink }}
description: {{ partial "func/page-description.html" . | jsonify (dict "noHTMLEscape" true) }}
---

> For every page on this site, see [llms.txt]({{ "llms.txt" | absURL }}).

{{ partial "markdown-page.md" . }}
