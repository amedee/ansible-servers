#!/usr/bin/env bash
set -euo pipefail

get_cache_status() {
	curl --max-time 10 --silent --show-error --output /dev/null --dump-header - \
		"https://${INPUTS_HOST}${1}" |
		tr -d '\r' |
		awk 'BEGIN { IGNORECASE=1 } tolower($1) == "x-fastcgi-cache:" { print $2 }'
}

query_status="$(get_cache_status "/?smoketest=$(date +%s)")"
wp_admin_status="$(get_cache_status "/wp-admin/")"
wp_login_status="$(get_cache_status "/wp-login.php")"
wp_json_status="$(get_cache_status "/wp-json/")"
xmlrpc_status="$(get_cache_status "/xmlrpc.php")"

{
	echo "status=${query_status}"
	echo "wp_admin=${wp_admin_status}"
	echo "wp_login=${wp_login_status}"
	echo "wp_json=${wp_json_status}"
	echo "xmlrpc=${xmlrpc_status}"
} >>"${GITHUB_OUTPUT}"

test "${query_status}" = "BYPASS"
test "${wp_admin_status}" = "BYPASS"
test "${wp_login_status}" = "BYPASS"
test "${wp_json_status}" = "BYPASS"
test "${xmlrpc_status}" = "BYPASS"
