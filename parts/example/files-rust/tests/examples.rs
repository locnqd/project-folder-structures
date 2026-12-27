//! Runs every .rs file directly in examples/, not in folders below it, so that none of them goes stale.

use std::{fs, process::Command};

#[test]
fn examples_run() {
    for file in fs::read_dir("examples").unwrap() {
        let path = file.unwrap().path();
        if path.extension().is_some_and(|ending| ending == "rs") {
            let name = path.file_stem().unwrap();
            let done = Command::new(env!("CARGO"))
                .args(["run", "--quiet", "--example"])
                .arg(name)
                .status()
                .unwrap();
            assert!(done.success(), "{} fails", path.display());
        }
    }
}
