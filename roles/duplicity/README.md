# duplicity

Install Duplicity and preserve its package archives through an APT hook.

## Table of contents

- [Requirements](#requirements)
- [Default Variables](#default-variables)
  - [duplicity_blocked_versions](#duplicity_blocked_versions)
- [Dependencies](#dependencies)
- [License](#license)
- [Author](#author)

---

## Requirements

- Minimum Ansible version: `2.21`

## Default Variables

### duplicity_blocked_versions

#### Default value

```YAML
duplicity_blocked_versions:
  - 3.0.1*
  - 3.0.5*
  - 3.2.0*
```

## Dependencies

None.

## License

MIT

## Author

[Ameðea Van Gasse](https://amedee.be)
