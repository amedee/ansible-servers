# postfix

Configure Postfix mail delivery and filtering.

## Table of contents

- [Requirements](#requirements)
- [Default Variables](#default-variables)
  - [postfix_inbound](#postfix_inbound)
  - [postfix_invalid_recipients](#postfix_invalid_recipients)
  - [postfix_recipient_domains](#postfix_recipient_domains)
  - [postfix_ses_sendmail_commit](#postfix_ses_sendmail_commit)
- [Dependencies](#dependencies)
- [License](#license)
- [Author](#author)

---

## Requirements

- Minimum Ansible version: `2.21`

## Default Variables

### postfix_inbound

#### Default value

```YAML
postfix_inbound: false
```

### postfix_invalid_recipients

#### Default value

```YAML
postfix_invalid_recipients: []
```

### postfix_recipient_domains

#### Default value

```YAML
postfix_recipient_domains:
  - localhost
```

### postfix_ses_sendmail_commit

#### Default value

```YAML
postfix_ses_sendmail_commit: e507694325521be64dd1b1a91b1fa825bcdfd94c491251bdbbb4355de7ed8f90
```

## Dependencies

None.

## License

MIT

## Author

[Ameðea Van Gasse](https://amedee.be)
