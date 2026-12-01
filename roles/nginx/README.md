# nginx

Install and configure Nginx web hosting.

## Table of contents

- [Requirements](#requirements)
- [Default Variables](#default-variables)
  - [nginx_apt_pinning_files](#nginx_apt_pinning_files)
  - [nginx_apt_suite](#nginx_apt_suite)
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

## HTTP/2

HTTP/2 is enabled by default for HTTPS virtual hosts rendered by this role.
The role uses Nginx's modern `http2 on;` directive in the shared HTTPS server
block, so it does not need to be configured separately for each site.

The role installs Nginx from the official nginx.org repository, whose supported
Ubuntu packages provide this directive (Nginx 1.25.1 and later).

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
