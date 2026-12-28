# Jobs

- **Here:** what the clock starts, such as a report every morning.
- **Not here:** the work itself. Put it in `services/`, so that other code can call it too.
- **Name:** what the job does, in small letters, such as `daily_report.py`. Import it with `from jobs import daily_report`, without a dot before `jobs`.
