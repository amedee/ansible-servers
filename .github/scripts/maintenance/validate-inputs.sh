#!/usr/bin/env bash
set -euo pipefail

: "${REQUESTED_HOST:?REQUESTED_HOST is required}"
: "${REQUESTED_ACTION:?REQUESTED_ACTION is required}"
: "${REQUESTED_BY:?REQUESTED_BY is required}"
: "${GITHUB_OUTPUT:?GITHUB_OUTPUT is required}"
: "${GITHUB_STEP_SUMMARY:?GITHUB_STEP_SUMMARY is required}"

case "${REQUESTED_HOST}" in
select-host)
	echo "::error::Select a target host before starting maintenance."
	exit 1
	;;
all)
	hosts='["amedee.be","box.vangasse.eu"]'
	host_list="amedee.be, box.vangasse.eu"
	;;
amedee.be)
	hosts='["amedee.be"]'
	host_list="amedee.be"
	;;
box.vangasse.eu)
	hosts='["box.vangasse.eu"]'
	host_list="box.vangasse.eu"
	;;
*)
	echo "::error::Unsupported host selection."
	exit 1
	;;
esac

case "${REQUESTED_ACTION}" in
select-action)
	echo "::error::Select a maintenance action before starting."
	exit 1
	;;
update-packages)
	action="update-packages"
	playbook="playbooks/update.yml"
	;;
reboot)
	action="reboot"
	playbook="playbooks/reboot.yml"
	;;
cleanup)
	action="cleanup"
	playbook="playbooks/maintenance-cleanup.yml"
	;;
*)
	echo "::error::Unsupported maintenance action."
	exit 1
	;;
esac

{
	printf 'hosts=%s\n' "${hosts}"
	printf 'host_list=%s\n' "${host_list}"
	printf 'action=%s\n' "${action}"
	printf 'playbook=%s\n' "${playbook}"
} >>"${GITHUB_OUTPUT}"

{
	printf '# Maintenance request\n\n'
	printf '%s\n' \
		"- Requested by: \`${REQUESTED_BY}\`" \
		"- Action: \`${action}\`" \
		"- Targets: \`${host_list}\`" \
		"- Playbook: \`${playbook}\`"
} >>"${GITHUB_STEP_SUMMARY}"

echo "Validated action '${action}' for hosts: ${host_list}"
