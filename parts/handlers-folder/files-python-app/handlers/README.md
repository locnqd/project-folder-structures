# Handlers

- **Here:** what happens when a message or an event comes in, such as a command to a bot.
- **Not here:** the work itself. Put it in `services/`, so that other code can call it too.
- **Name:** the topic, in small letters, such as `orders.py`. Import it with `from handlers import orders`, without a dot before `handlers`.
