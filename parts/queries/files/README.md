# SQL queries

The SQL files of the program: what it asks its database. One query in each file, and the name of the file says what it does, such as `find_user_by_id.sql`.

Never build a query by pasting in text that a user typed: that person could then change what the query does (SQL injection). Use parameters: the query holds a mark, such as `?`, `$1` or `:name`, and the value goes to your database library beside the query. Which mark to write depends on that library. More: [OWASP on SQL injection](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html).
