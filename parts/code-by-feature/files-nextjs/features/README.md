# Features

- **Here:** one folder for each thing that the app does, such as `billing/`, with its components, other code and tests.
- **Not here:** addresses. `app/FOLDER_NAME/page.tsx` stays short and shows a component from here. Code that a second feature needs too goes in `shared/` then, not earlier.
- **Name:** the feature, in small letters. `app/page.tsx` imports from `../features/billing/` and the name of the file.
