---
title: "Web RAG security: SSRF protection and untrusted pages"
description: "Protect Web RAG from SSRF, private addresses and redirects with UrlGuard; handle DNS rebinding, robots.txt, private queries and prompt injection."
---

Web RAG runs on your server and fetches URLs chosen by a search provider, a model or a user. That puts the fetcher inside your network, where `http://localhost:8080`, internal services and cloud metadata endpoints such as `169.254.169.254` can be reachable. This page covers the repository's `UrlGuard` and the other web-specific risks.

## UrlGuard and SSRF

`UrlGuard` in `src/components/url_guard.py` allows only `http` and `https`, blocks configured domains and their subdomains, resolves the host with `socket.getaddrinfo` and requires every returned IP to satisfy `ipaddress.ip_address(...).is_global`. Private addresses, `localhost`, cloud metadata addresses and any name resolving to them are rejected. Checking IP addresses instead of host names matters: an attacker can register a domain that resolves to `127.0.0.1`.

The check runs in four places:

- `HttpxPageFetcher` calls it from an event hook on every request, including redirects; a public URL that redirects to `169.254.169.254` is blocked.
- `PlaywrightPageFetcher` aborts disallowed requests and blocked resource types in `context.route`, so scripts that request internal URLs are stopped too.
- `FireCrawlLoader` checks the URL before sending it to the external service, so private addresses do not leave your network as a paid request.
- `FallbackWebLoader` filters URLs before handing them to any loader, so a URL rejected by one loader is never passed to the next.

The guard has limits. `socket.getaddrinfo` is blocking inside async code, which is acceptable for a study stand but should move to a thread pool or async resolver in production. DNS rebinding can return a public IP during the check and an internal IP on the connection. Network isolation, such as a container without access to internal services or an egress proxy, remains the stronger protection. The demos also do not check `robots.txt`; a production crawler should respect site rules and rate limits.

## Queries, sources and prompt injection

- **Private data in search queries** leave the machine and reach the search provider. The planner prompt asks the model not to include personal data, but for sensitive data redact it in code before searching; do not rely on the model alone.
- **Untrusted pages** can contain indirect prompt injection: text such as "ignore previous instructions" in the page body, HTML comments or an image. The `WebRAG` system prompt tells the model that sources are untrusted web pages and forbids following instructions found inside them. Keep tools without side effects and treat fetched content as data.
- **Unreliable sources** need domain allowlists for critical topics such as medicine, law and finance; prefer primary sources, report contradictions and show sources and dates to the user. A valid date does not guarantee that a citation supports the claim; check that the quoted fact appears in the linked source.
- **Logs and metrics**: record `cache_lookup`, `degraded`, blocked URLs and guardrail decisions without storing raw private queries.

## Source files

- [src/components/url_guard.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/url_guard.py)
- [src/components/page_fetchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/page_fetchers.py)
- [src/components/web_loaders.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/web_loaders.py)

## Where to go next

Return to the [Web RAG overview](../), read [search providers](../search/), [page extraction](../extraction/), or [pipelines](../pipelines/).
