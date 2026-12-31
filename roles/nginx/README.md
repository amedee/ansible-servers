# nginx

Install and configure Nginx web hosting.

## Table of contents

- [Requirements](#requirements)
- [Default Variables](#default-variables)
  - [nginx_apt_pinning_files](#nginx_apt_pinning_files)
  - [nginx_apt_suite](#nginx_apt_suite)
  - [nginx_blocked_paths](#nginx_blocked_paths)
  - [nginx_blocked_user_agents](#nginx_blocked_user_agents)
  - [nginx_config_files](#nginx_config_files)
  - [nginx_default_indexfiles](#nginx_default_indexfiles)
  - [nginx_directory](#nginx_directory)
  - [nginx_hostname](#nginx_hostname)
  - [nginx_php_version](#nginx_php_version)
  - [nginx_repositories](#nginx_repositories)
  - [nginx_user](#nginx_user)
- [Dependencies](#dependencies)
- [License](#license)
- [Author](#author)

---

## Requirements

- Minimum Ansible version: `2.21`

## Default Variables

### nginx_apt_pinning_files

#### Default value

```YAML
nginx_apt_pinning_files:
  - etc/apt/preferences.d/pin_nginx.pref
  - etc/apt/preferences.d/pin_php.pref
```

### nginx_apt_suite

#### Default value

```YAML
nginx_apt_suite: "{{ ansible_facts['distribution_release'] }}"
```

### nginx_blocked_paths

#### Default value

```YAML
nginx_blocked_paths:
  exact:
    - /config.json
  regex:
    - ^/\.env(?:\.[^/]+)?$
    - ^/\.git(?:/|$)
    - ^/\.ssh(?:/|$)
    - ^/actuator(?:/|$)
    - ^/HTML(?:/|$)
```

### nginx_blocked_user_agents

#### Default value

```YAML
nginx_blocked_user_agents:
  - Go-http-client
  - Friendica
  - Fedimon
```

### nginx_config_files

#### Default value

```YAML
nginx_config_files:
  - src: etc/nginx/nginx.conf
    dest: /etc/nginx/nginx.conf
  - src: etc/nginx/conf.d/gzip.conf
    dest: /etc/nginx/conf.d/gzip.conf
  - src: etc/nginx/conf.d/fastcgi-cache.conf
    dest: /etc/nginx/conf.d/fastcgi-cache.conf
```

### nginx_default_indexfiles

#### Default value

```YAML
nginx_default_indexfiles:
  - index.php
  - index.html
```

### nginx_directory

#### Default value

```YAML
nginx_directory: "{{ webserver_directory | default('/var/www/html') }}"
```

### nginx_hostname

#### Default value

```YAML
nginx_hostname: "{{ hostname | default('localhost') }}"
```

### nginx_php_version

#### Default value

```YAML
nginx_php_version: "{{ php_version | default('8.5') }}"
```

### nginx_repositories

#### Default value

```YAML
nginx_repositories:
  - name: nginx
    uri: https://nginx.org/packages/ubuntu
    component: nginx
    key: https://nginx.org/keys/nginx_signing.key
```

### nginx_user

#### Default value

```YAML
nginx_user: "{{ webserver_user | default('www-data') }}"
```

## Dependencies

None.

## License

MIT

## Author

[Ameðea Van Gasse](https://amedee.be)
