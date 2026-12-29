# Assets

Files that the game loads while it runs. The files that artists edit, such as `.blend` or `.psd` files, go elsewhere, for example into `assets-source/`.

- In a folder of one type, make one folder for each thing, such as `textures/player/`.
- Add folders such as `videos/`, `levels/` or `ui/` when you need them.
- Does your game load quests or dialogue from files? Make `quests/`, `dialogue/` or one folder for each stretch of the story, where your tool loads files from. Never change an id that a saved game can hold, and run the checker of your tool, if it has one.
- Players get these files. Keep the plan and the secrets of the story elsewhere.
- Let your code look for these files from where the game is, not from the folder from which the program was started. Many engines do this for you.
- With an engine of your own: start at the program file (in Rust, `std::env::current_exe()`) and go up, folder by folder, until one holds this folder, at its path from the top of your project. A path alone, such as `assets/player.png`, works only when the game is started from the top folder.
- When you give your game to others, send this folder along. With an engine of your own, put it beside the program, at the same path. If the path begins with the name of the program, give the program another name.
- Does your code load all files of a folder? Let it choose them by their ending, such as `.ogg`, or it also gets the `README.md`.
- GitHub blocks files larger than 100 MiB. Decide whether you use [Git LFS](https://git-lfs.com) before you add your first large file.
