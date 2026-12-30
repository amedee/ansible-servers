#!/usr/bin/env bash
set -euo pipefail

blocked_user_agents=(
	'GO-HTTP-CLIENT scanner probe'
	'automated FRIENDICA scanner'
	'FEDIMON scanning probe'
)

allowed_user_agents=(
	'curl'
	'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
)

blocked_checks=0
allowed_checks=0

for scheme in http https; do
	for user_agent in "${blocked_user_agents[@]}"; do
		set +e
		status="$(curl --max-time 10 --silent --output /dev/null --write-out '%{http_code}' --user-agent "${user_agent}" "${scheme}://${INPUTS_HOST}/user-agent-blocklist-smoketest" 2>/dev/null)"
		curl_status=$?
		set -e

		if [[ "${status}" != '000' ]] ||
			((curl_status != 52 && curl_status != 56 && curl_status != 92)); then
			printf 'Expected an empty response for blocked user agent %q over %s (curl exit %s, HTTP status %s)\n' "${user_agent}" "${scheme}" "${curl_status}" "${status}" >&2
			exit 1
		fi

		blocked_checks=$((blocked_checks + 1))
	done

	for user_agent in "${allowed_user_agents[@]}"; do
		status="$(curl --max-time 10 --silent --show-error --output /dev/null --write-out '%{http_code}' --user-agent "${user_agent}" "${scheme}://${INPUTS_HOST}/")"

		if [[ "${status}" == '000' || "${status}" == '444' ]]; then
			printf 'Expected a normal HTTP response for allowed user agent %q over %s (HTTP status %s)\n' "${user_agent}" "${scheme}" "${status}" >&2
			exit 1
		fi

		allowed_checks=$((allowed_checks + 1))
	done
done

{
	echo "blocked=${blocked_checks}"
	echo "allowed=${allowed_checks}"
} >>"${GITHUB_OUTPUT}"
