# Bra1d Clients Mods — GitHub Pages

A Minecraft mod catalog with search, filters, and automatic updates. GitHub Pages provides hosting and HTTPS.

## Setup
1. Create a public repository at https://github.com/new, for example `bra1d-clients`, with the default branch `main`.
2. Unzip the downloaded project. Upload all files and folders, including the hidden `.github` folder, to the root of your repository. Do not upload the ZIP itself. Use GitHub Desktop or Code → Add file → Upload files.
3. Go to Settings → Pages → Build and deployment → Source → GitHub Actions.
4. Open Actions → Deploy Bra1d Clients to GitHub Pages → Run workflow → main. Skip this step if a deployment has already succeeded.
5. Your URL will appear in Settings → Pages, for example `https://YOUR-USERNAME.github.io/bra1d-clients/`. Enable Enforce HTTPS if available.

## Add mods
- Open the local `editor.html` file in your browser. This editor is not published on GitHub Pages.
- Import the current `mods.json`, add or edit entries and icons, then export `mods.json`. Upload that exported file to the repository root.
- Upload a .jar, .zip, or .mrpack file to the `mods/` directory and commit to main.
- GitHub Actions generates the catalog and deploys the updated site.
- The editor stores descriptions, categories, versions and icons in mods.json. Optional per-file metadata still works; mods.json overrides it.
- Delete a mod by deleting its actual file from the GitHub repository, removing its entry in the local editor, and uploading the updated mods.json. Earlier files may still exist in Git history.

GitHub browser uploads are limited to 25 MiB per file; standard Git uploads support files up to 100 MiB. GitHub Pages is public: do not publish passwords, private data, license keys, or unauthorized files. Uploaded mods are not automatically scanned for malware.

## Local testing
Run `python3 scripts/build.py` and then `python3 -m http.server 8000 --directory _site`. Visit http://localhost:8000. Opening index.html directly may prevent the browser from reading the JSON.

The catalog supports custom mod icons, feature lists, and tags. See mods/README.md for the metadata format.
