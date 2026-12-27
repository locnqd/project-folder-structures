# API routes

- **Here:** one folder for each address that answers with data. `app/api/users/route.ts` answers at `/api/users`.
- **Not here:** pages go beside this folder, in `app/FOLDER_NAME/page.tsx`. Code that several routes use goes in `lib/`.
- **Name:** the folder is the address, in small letters. The file is always `route.ts`.
