# Shared code

- **Here:** what two or more features use, such as the connection to the database.
- **Not here:** code that only one feature uses. It stays in `features/FEATURE_NAME/`.
- **Import:** `from shared import database`, without a dot before `shared`.
