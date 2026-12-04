# mailinabox

Configure Mail-in-a-Box backups, DNS, firewall, and web settings.

## Table of contents

- [Requirements](#requirements)
- [Default Variables](#default-variables)
  - [mailinabox__backup_age](#mailinabox__backup_age)
  - [mailinabox__backup_target](#mailinabox__backup_target)
- [Dependencies](#dependencies)
- [License](#license)
- [Author](#author)

---

## Requirements

This role requires a Mail-in-a-Box installation with
`/root/mailinabox/tools/dns_update` available.

- Minimum Ansible version: `2.21`

## Default Variables

### mailinabox__backup_age

#### Default value

```YAML
mailinabox__backup_age: 3
```

### mailinabox__backup_target

#### Default value

```YAML
mailinabox__backup_target: s3://s3.us-east-1.amazonaws.com/backups-by-amedee/mail-in-a-box
```

## Dependencies

None.

## License

MIT

## Author

[Ameðea Van Gasse](https://amedee.be)
