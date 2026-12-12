#!/usr/bin/env bash
set -euo pipefail
if [[ $# == 0 ]]; then
  set -- claude
elif [[ $1 == -* ]]; then
  set -- claude "$@"
fi
if [[ $(id -u) != 0 ]]; then
  exec "$@"
fi

uid=${LOCAL_UID:-1000}
gid=${LOCAL_GID:-1000}
if [[ ! $uid =~ ^[1-9][0-9]*$ || ! $gid =~ ^[1-9][0-9]*$ ]]; then
  echo 'LOCAL_UID and LOCAL_GID must be positive, non-root numeric IDs.' >&2
  exit 1
fi
if [[ $(id -g developer) != "$gid" ]]; then
  groupmod -o -g "$gid" developer
fi
if [[ $(id -u developer) != "$uid" ]]; then
  usermod -o -u "$uid" developer
fi
if [[ $(stat -c '%u:%g' /home/developer) != "$uid:$gid" ]]; then
  chown -R "$uid:$gid" /home/developer
fi
export HOME=/home/developer USER=developer LOGNAME=developer
exec gosu developer "$@"
