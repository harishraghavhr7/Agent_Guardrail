from urllib.parse import urlparse
u = urlparse("postgresql://user:pass@postgres:5432/guardrail")
print(u.hostname, u.port)  # => ('postgres', 5432) or (None if no port)