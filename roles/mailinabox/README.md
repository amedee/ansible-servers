# mailinabox

Configure Mail-in-a-Box backups, DNS, firewall, and web settings.

## Table of contents

- [Requirements](#requirements)
- [Default Variables](#default-variables)
  - [duplicity_backup_age](#duplicity_backup_age)
  - [duplicity_backup_target](#duplicity_backup_target)
- [Dependencies](#dependencies)
- [License](#license)
- [Author](#author)

---

## Requirements

This role requires a Mail-in-a-Box installation with
`/root/mailinabox/tools/dns_update` available.

- Minimum Ansible version: `2.21`

## Default Variables

### duplicity_backup_age

#### Default value

```YAML
duplicity_backup_age: 3
```

### duplicity_backup_target

#### Default value

```YAML
duplicity_backup_target: s3://s3.us-east-1.amazonaws.com/backups-by-amedee/mail-in-a-box
```

The backup configuration also requires `aws_access_key` and `aws_secret_key` to
be supplied by inventory or the play.

## Dependencies

None.

## License

MIT

## Author

[Ameðea Van Gasse](https://amedee.be)
