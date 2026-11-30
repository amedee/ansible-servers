#!/usr/bin/env bash
set -euo pipefail

feed="$(curl --fail --silent --show-error --location --max-redirs 5 "https://${INPUTS_HOST}/feed/?smoketest=1")"
grep -qiE '<rss([[:space:]>])' <<<"${feed}"

item_count="$(awk 'BEGIN { count = 0 } { text = text $0 "\n" } END {
	while (match(text, /<item([[:space:]>])/)) {
		count++
		text = substr(text, RSTART + RLENGTH)
	}
	print count
}' <<<"${feed}")"
latest_title="$(echo "${feed}" | tr '\n' ' ' |
	{ grep -oP '(?s)<item\b[^>]*>\s*<title(?:\s[^>]*)?>\s*(?:<!\[CDATA\[)?\K.*?(?=(?:\]\]>)?\s*</title>)' || true; } |
	sed -n '1p' |
	sed -E 's/[[:space:]]+$//' |
	tr -d '\r')"

{
	echo "item_count=${item_count}"
	echo "latest_title=${latest_title}"
} >>"${GITHUB_OUTPUT}"
