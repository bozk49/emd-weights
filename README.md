# emd-weights

## Archiwa MiniLM i Jina

| Model | ZIP bez Git LFS |
| --- | --- |
| all-MiniLM-L6-v2 | [Pobierz ZIP](https://github.com/bozk49/emd-weights/releases/tag/weights-all-minilm-l6-v2-1110a24) |
| jina-embeddings-v2-base-code | [Pobierz ZIP](https://github.com/bozk49/emd-weights/releases/tag/jina-v2-base-code-516f4ba) |

Archiwa są też zapisane w głównym katalogu przez Git LFS. Oba modele mają licencję Apache 2.0.

## Pobieranie

Python 3.11+

```sh
python download_weights.py all
```

Skrypt pobiera wszystkie modele z manifestu, sprawdza SHA-256 i rozpakowuje do `models`.

<!-- weights:start -->
## Code embeddings ZIP downloads

Każde wydanie zawiera pełne pliki modelu z Hugging Face. Duże archiwa są podzielone na części.

| Model | Licencja | ZIP |
| --- | --- | --- |
| [nomic-ai/CodeRankEmbed](https://huggingface.co/nomic-ai/CodeRankEmbed/tree/3c4b60807d71f79b43f3c4363786d9493691f8b1) | mit | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-coderankembed-3c4b608) |
| [microsoft/unixcoder-base](https://huggingface.co/microsoft/unixcoder-base/tree/5604afdc964f6c53782a6813140ade5216b99006) | apache-2.0 | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-unixcoder-base-5604afd) |
| [Salesforce/codet5p-110m-embedding](https://huggingface.co/Salesforce/codet5p-110m-embedding/tree/d9f3a534af4252f04b10cd9f78e05037542d10f6) | bsd-3-clause | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-codet5p-110m-embedding-d9f3a53) |
| [codesage/codesage-small-v2](https://huggingface.co/codesage/codesage-small-v2/tree/4844c2f24b25e181aa43ca058cc73dd2622565c1) | apache-2.0 | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-codesage-small-v2-4844c2f) |
| [jinaai/jina-code-embeddings-0.5b](https://huggingface.co/jinaai/jina-code-embeddings-0.5b/tree/4db235132dafbe56a8b9c5f59b59795ecf58a4a7) | cc-by-nc-4.0 | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-jina-code-embeddings-0.5b-4db2351) |
| [jinaai/jina-code-embeddings-1.5b](https://huggingface.co/jinaai/jina-code-embeddings-1.5b/tree/39aeb4fb9b60f930934c78ae5d749a46287c248a) | cc-by-nc-4.0 | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-jina-code-embeddings-1.5b-39aeb4f) |
| [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/tree/97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3) | apache-2.0 | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-qwen3-embedding-0.6b-97b0c61) |
| [Qodo/Qodo-Embed-1-1.5B](https://huggingface.co/Qodo/Qodo-Embed-1-1.5B/tree/00edfbba8ea9f7810af5ba914c52bc26c6c4f9fc) | other | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-qodo-embed-1-1.5b-00edfbb) |
| [Alibaba-NLP/gte-modernbert-base](https://huggingface.co/Alibaba-NLP/gte-modernbert-base/tree/e7f32e3c00f91d699e8c43b53106206bcc72bb22) | apache-2.0 | [Pobierz](https://github.com/bozk49/emd-weights/releases/tag/weights-gte-modernbert-base-e7f32e3) |

Pobieranie i składanie części wymaga Pythona 3.11+. Przykład

```sh
python download_weights.py
python download_weights.py nomic-ai/CodeRankEmbed
python download_weights.py all
```

Argument `all` pobiera wszystkie modele kolejno. Istniejące ZIP-y o poprawnej sumie są używane ponownie.

Skrypt weryfikuje SHA-256 i rozpakowuje model do katalogu `models`. Licencje i warunki użycia określają autorzy modeli. Modele Jina mają licencję CC BY-NC 4.0, a Qodo Open RAIL++-M.
<!-- weights:end -->
