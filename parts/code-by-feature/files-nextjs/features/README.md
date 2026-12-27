# Features

- **Here:** one folder for each thing that the app does, such as `billing/`, with its components, other code and tests.
- **Not here:** addresses. `app/FOLDER_NAME/page.tsx` stays short and shows a component from here, and `app/api/FOLDER_NAME/route.ts` calls code from here. Code moves to `shared/` once a second feature needs it.
- **Tests:** a test of one feature lies in that feature, whatever it touches. `tests/` is for tests across features.
- **Name:** the feature, in small letters. `app/page.tsx` imports from `../features/billing/` and the name of the file.
