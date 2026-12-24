{{- /* The Markdown version of one page, without front matter. Shared by
       index.md and llms-full.txt. */ -}}
# {{ if .IsHome }}{{ site.Title }}{{ else }}{{ .Title }}{{ end }}

{{ if .IsHome -}}
{{ with .Params.eyebrow }}{{ . }}

{{ end }}{{ with .Params.statement }}{{ . }}

{{ end }}{{ else }}{{ with .RawSummary }}{{ . }}

{{ end }}{{ end -}}
{{ with strings.TrimSpace .RenderShortcodes }}{{ . }}

{{ end -}}
{{ with .Params.credits }}## Credits

{{ range . }}- {{ .label }}: {{ .value }}
{{ end }}
{{ end -}}
{{ with .Params.education }}## Education

{{ range . }}- {{ .label }}: {{ .value }}
{{ end }}
{{ end -}}
{{ with .Params.recognition }}## Recognition

{{ range . }}- {{ .label }}: {{ .value }}
{{ end }}
{{ end -}}
{{ $page := . -}}
{{ with .Params.gallery }}## Images

{{ range . -}}
{{ $alt := .alt | default .caption -}}
{{ with $page.Resources.GetMatch .src -}}
{{ $w := math.Min 1800 .Width | int -}}
{{ $img := partial "func/process-image.html" (dict "image" . "page" $page "spec" (printf "resize %dx q82" $w)) -}}
![{{ $alt }}]({{ $img.Permalink }})

{{ end -}}
{{ end -}}
{{ end -}}
{{ if or .IsHome (eq .Section "work") -}}
{{ if not .IsPage -}}
## Projects

{{ range (site.GetPage "/work").Pages.ByWeight }}- [{{ .Title }}]({{ .Permalink }}index.md): {{ .RawSummary }}
{{ end -}}
{{ end -}}
{{ end -}}
