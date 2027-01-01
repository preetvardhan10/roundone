# Sources

One JSON file per place RoundOne looks for openings.

```json
{
  "id": "acme-careers",
  "company": "Acme Corp",
  "kind": "career_page",
  "url": "https://acme.example/careers",
  "poll_minutes": 360,
  "parser": "generic"
}
```

- `id` lowercase slug, unique across files
- `kind` `career_page` for a company job board, `circular` for a college placement notice
- `poll_minutes` how often to check, between 5 and 10080 (a week)
- `parser` which parser handles the page; `generic` until a site needs its own

The two files here are placeholders that document the shape. Real sources are added
one at a time, each checked by hand before it goes in.
