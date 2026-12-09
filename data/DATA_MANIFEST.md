# Data manifest (large files)

The corpus and vector indexes are not in git. They are distributed through the
cloud-storage link in `DATA_LINK.md` (the course allows this for large data and
models), and every file below has a SHA-256 so a reviewer can verify the download.

| File | Size | SHA-256 |
| --- | ---: | --- |
| `data/corpus.db` | 1.33 GB | `68084306e59d3575ae14c015c8eeae7084a02ab0c2a4e2688e3146b75c8d6824` |
| `data/vectors/vectors.npy` | 79.6 MB | `dd3ea56afaf889a4f4678bf7213102be666fde35b037cc8a10948d5156143abb` |
| `data/chunk_vectors/index_d8e91e9a567e.usearch` | 362 MB | `0b0c0824ee41b4cd8934363a4ed15b732b92b2081827675dfbbab46e232a058b` |
| `data/chunk_vectors/vectors_d8e91e9a567e.npy` | 330 MB | `d0d9f5d1d2199bfd8a1dd5f0320a718e9a8b8ef9f86284d882fa09b7d302b68d` |
| `data/chunk_vectors/ids_d8e91e9a567e.json` | 4.5 MB | `16af4b6c58affd4ed456d31fbbff4307a16cb1e1c172ad0af489fd86743c86c3` |
| `data/window_vectors/index_b94c27856bcd.usearch` | 1.06 GB | `7d26120c83bf69dc7ef6bb63281895b8eb24d57f802641e0bef6357ee84f513f` |
| `data/window_vectors/vectors_b94c27856bcd.npy` | 994 MB | `5940c91f01b83f7d58bcae4a3d4ea1e26a1f1dfcdf68428b47a19518f40f7289` |
| `data/window_vectors/ids_b94c27856bcd.json` | 15.0 MB | `166c4cc4f958cf4f0083b9d45d4f1ba8ae4ff4fa0b7b152991c166261f63f70c` |
| `data/window_vectors/windows_b94c27856bcd.jsonl` | 21.6 MB | `c18e5d06c3d4657a7b12474865c3d933076de079257b3c8e17fb0b92cbf4c622` |

Small sidecar files travel with the indexes: `data/vectors/manifest.json`,
`data/vectors/ids.json`, `data/chunk_vectors/manifest.json`,
`data/window_vectors/manifest.json`.

The article index is an exact numpy matrix (`vectors.npy`) built with
`BAAI/bge-small-zh-v1.5` (512 dimensions). The chunk and window indexes were
built earlier with MiniLM (384 dimensions) and are kept for the development
ablation only; the final system uses the article index.

## Verify a download

```powershell
python -m tools.verify_data
```

The script reads this table and compares each file's SHA-256; it exits non-zero
if a file is missing or differs.

## Rebuild instead of download

The indexes can be rebuilt from the article snapshot with `src/vector_index.py`
(see `README.md`, Reproduction). The build takes several hours on one machine;
downloading is faster.
