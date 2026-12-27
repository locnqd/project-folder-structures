# Routers

- **Here:** the addresses of the API, one file for each topic. `main.py` adds each file with `app.include_router`.
- **Not here:** the work behind an address. It goes in `services/`.
- **Name:** the topic, in small letters, such as `users.py`. Import it with `from routers import users`, without a dot before `routers`.
