# Handlers

- **Here:** what happens when a message or an event comes in, such as a command to a bot.
- **Not here:** the work itself. If you have the folder `services/`, put it there, so that other code can call it too.
- **Name:** the topic, in small letters, such as `orders.py`. Import it with `from handlers import orders`, without a dot before `handlers`.
