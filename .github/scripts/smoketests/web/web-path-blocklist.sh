#!/usr/bin/env bash
set -euo pipefail

blocked_paths=(
	'/.env'
	'/.env.production'
	'/.git'
	'/.git/config'
	'/.ssh'
	'/.ssh/id_rsa'
	'/actuator'
	'/actuator/health'
	'/HTML'
	'/HTML/index.html'
	'/config.json'
	'/.env.production?smoke_test=1'
	'/config.json?smoke_test=1'
)

allowed_paths=(
	'/'
	'/wp-content/'
	'/.well-known/'
	'/api/'
	'/config/'
)

blocked_checks=0
allowed_checks=0

for scheme in http https; do
	for path in "${blocked_paths[@]}"; do
		set +e
		status="$(curl --max-time 10 --silent --output /dev/null --write-out '%{http_code}' "${scheme}://${INPUTS_HOST}${path}" 2>/dev/null)"
		curl_status=$?
		set -e

		if [[ "${status}" != '000' ]] ||
			((curl_status != 52 && curl_status != 56 && curl_status != 92)); then
			printf 'Expected an empty response for blocked path %q over %s (curl exit %s, HTTP status %s)\n' "${path}" "${scheme}" "${curl_status}" "${status}" >&2
			exit 1
		fi

		blocked_checks=$((blocked_checks + 1))
	done

	for path in "${allowed_paths[@]}"; do
		status="$(curl --max-time 10 --silent --show-error --output /dev/null --write-out '%{http_code}' "${scheme}://${INPUTS_HOST}${path}")"
		if [[ "${status}" == '000' || "${status}" == '444' ]]; then
			printf 'Expected an HTTP response for allowed path %q over %s (HTTP status %s)\n' "${path}" "${scheme}" "${status}" >&2
			exit 1
		fi

		allowed_checks=$((allowed_checks + 1))
	done
done

{
	echo "blocked=${blocked_checks}"
	printf 'allowed=%s\n' "${allowed_checks}"
} >>"${GITHUB_OUTPUT}"
