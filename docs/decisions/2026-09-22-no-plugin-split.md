# The plugin stays one plugin; the §10.11 split is declined

**Date:** 2026-09-22 (operator's ruling on the recommendation)

**Why:** the plugin reference forbids a plugin referencing files outside its own directory
("Path traversal: Plugins cannot reference files outside their own directory",
https://code.claude.com/docs/en/plugins-reference). Three plugins by audience would therefore mean
three skill trees, and every `../<skill>/references/…` link a served reader follows over the wire
would cross a plugin boundary and stop resolving; each plugin would also declare and start its own
copy of the MCP server. Descriptions now route by audience (§10.2), which was most of the point.

**Revisit when** a second practice adopts the shape (§11.5), or the plugin system allows a shared
skills root.
