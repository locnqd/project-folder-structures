# Assets

Files that the game loads while it runs. The files that artists edit, such as `.blend` or `.psd` files, go elsewhere, for example into `assets-source/`.

- In a folder of one type, make one folder for each thing, such as `textures/player/`.
- Add folders such as `videos/`, `levels/` or `ui/` when you need them.
- Let your code look for these files from where the game is, not from the folder that the player happens to stand in. Many engines do this for you.
- When you give your game to others, send this folder along.
- Does your code load all files of a folder? Let it choose them by their ending, such as `.ogg`, or it also gets the `README.md`.
- GitHub blocks files larger than 100 MiB. Decide whether you use [Git LFS](https://git-lfs.com) before you add your first large file.
