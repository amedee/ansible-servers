#!/usr/bin/env bash
set -euo pipefail

asset="/wp-includes/css/dashicons.min.css"
headers="$(mktemp)"
trap 'rm -f -- "${headers}"' EXIT

status="$(
	curl --max-time 10 --silent --show-error --dump-header "${headers}" \
		--output /dev/null --write-out '%{http_code}' "https://${INPUTS_HOST}${asset}"
)"

cache_control="$(awk '
  BEGIN { IGNORECASE=1 }
  tolower($1) == "cache-control:" {
    sub(/\r$/, "")
    $1 = ""
    sub(/^[[:space:]]+/, "")
    if (value != "") {
      value = value ", "
    }
    value = value $0
  }
  END { print value }
' "${headers}")"

{
	echo "asset=${asset}"
	echo "status=${status}"
	echo "cache_control=${cache_control}"
} >>"${GITHUB_OUTPUT}"

echo "Static asset ${asset}: HTTP ${status}, Cache-Control: ${cache_control}"

cache_control_directives="$(printf '%s' "${cache_control}" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]')"
test "${status}" = "200"
[[ ",${cache_control_directives}," == *,public,* ]]
[[ ",${cache_control_directives}," == *,immutable,* ]]
