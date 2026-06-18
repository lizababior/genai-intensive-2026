# Schema Validation Report

Skill: `database-schema-validator` → `scripts/validate_schema.py`
Input: `bad_schema.sql`

```
$ python validate_schema.py bad_schema.sql
Schema validation passed.
(exit code: 0)
```

**Result:** PASS. Despite the filename, the schema is compliant — all tables are
`snake_case`, each has an `id` PRIMARY KEY, and there are no `DROP TABLE` statements.
