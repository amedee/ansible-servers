# mysql

Install and secure the MySQL database service.

## Table of contents

- [Requirements](#requirements)
- [Default Variables](#default-variables)
  - [mysql_settings](#mysql_settings)
- [Dependencies](#dependencies)
- [License](#license)
- [Author](#author)

---

## Requirements

- Minimum Ansible version: `2.21`

## Default Variables

### mysql_settings

#### Default value

```YAML
mysql_settings:
  - option: max_connections
    value: '30'
  - option: innodb_log_buffer_size
    value: 16M
  - option: key_buffer_size
    value: 4M
  - option: performance_schema_digests_size
    value: '2000'
  - option: performance_schema_events_statements_history_long_size
    value: '0'
  - option: performance_schema_events_transactions_history_long_size
    value: '0'
  - option: performance_schema_events_waits_history_long_size
    value: '0'
  - option: performance_schema_events_stages_history_long_size
    value: '0'
  - option: disable_log_bin
    allow_no_value: true
    enabled: true
```

## Dependencies

None.

## License

MIT

## Author

[Ameðea Van Gasse](https://amedee.be)
