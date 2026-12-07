# Data link (cloud storage)

The course allows large data or model files to be submitted as a cloud-storage
link instead of inside the zip.

**Link:** _paste the share link here before submitting_

Contents: `data/corpus.db` and the four vector files for the article, chunk and
window indexes (about 4.2 GB in total; the optional model cache adds 0.25 GB).

How the marker should use it:

1. Download and unpack so the `data/` layout matches this repository.
2. Check the files against `data/DATA_MANIFEST.md` with
   `python -m tools.verify_data`.
3. The code then runs with `--db data/corpus.db --vectors data/vectors`.

Suggested hosts: XJTLU OneDrive/SharePoint (institutional account), Baidu Netdisk,
or WeTransfer (note the expiry date). Set the link to "anyone with the link can
view" and keep it valid until at least 2026-12-20.
