# Data link (cloud storage)

The course allows large data or model files to be submitted as a cloud-storage
link instead of inside the zip.

**Link:** https://pan.quark.cn/s/87865583df7b
**Share text / code:** `/~de8b3csAhG~:/` — open the link in the Quark app if the
browser asks for it.

The folder is `ISA407_data` (about 4.5 GB):

| Item | Size |
| --- | ---: |
| `corpus.db` | 1.33 GB |
| `vectors/` (bge-small-zh-v1.5, 512-d, plus `model_cache/`) | 0.40 GB |
| `chunk_vectors/` | 0.68 GB |
| `window_vectors/` | 2.07 GB |

Keep the four items as they are; the code expects `data/corpus.db` and
`data/vectors/` relative to the repository root.

Verify after download:

```powershell
python -m tools.verify_data
```

Every file in `data/DATA_MANIFEST.md` has a SHA-256; the corpus hash is
`68084306e59d3575ae14c015c8eeae7084a02ab0c2a4e2688e3146b75c8d6824`.

If the Quark link is unavailable, contact 2385781559@qq.com.
