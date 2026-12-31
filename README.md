# emd-weights

Dwa modele z Hugging Face na licencji [Apache 2.0](LICENSE).

| Model i karta modelu | Źródło | Wagi |
| --- | --- | --- |
| [all-MiniLM-L6-v2](all-MiniLM-L6-v2/README.md) | [sentence-transformers](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) | Git |
| [jina-embeddings-v2-base-code](jina-embeddings-v2-base-code/README.md) | [jinaai](https://huggingface.co/jinaai/jina-embeddings-v2-base-code/tree/516f4baf13dec4ddddda8631e019b5737c8bc250) | Git LFS |

## Pobranie wag Jina

**[Pobierz jina-embeddings-v2-base-code.zip (1,42 GB)](https://github.com/bozk49/emd-weights/releases/download/jina-v2-base-code-516f4ba/jina-embeddings-v2-base-code.zip)**

Rozpakuj ZIP, aby uzyskać komplet wag, tokenizer i konfigurację modelu bez Git LFS. [Wydanie na GitHubie](https://github.com/bozk49/emd-weights/releases/tag/jina-v2-base-code-516f4ba) zawiera sumę SHA-256 archiwum.

### Pobranie przez Git LFS

Zainstaluj [Git LFS](https://git-lfs.com/). Jeśli masz już repozytorium, uruchom w nim
poniższe polecenia, aby pobrać wagi Jina (około 1,77 GB).

```sh
git lfs install
git pull --ff-only
git lfs pull
```

Warianty ONNX znajdziesz w [katalogu onnx](jina-embeddings-v2-base-code/onnx/).
W przypadku Transformers konfiguracja Jina odwołuje się do kodu
[jinaai/jina-bert-v2-qk-post-norm](https://huggingface.co/jinaai/jina-bert-v2-qk-post-norm).
Przed użyciem offline w tym trybie przygotuj również ten kod.

## Użycie lokalne MiniLM

Zainstaluj `sentence-transformers` i uruchom poniższy kod z głównego katalogu repozytorium.

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("./all-MiniLM-L6-v2", local_files_only=True)
print(model.encode(["An example sentence."]).shape)  # (1, 384)
```

## Ponowne pobranie i weryfikacja

```sh
python -m pip install huggingface_hub==1.5.0
python download_model.py minilm
python download_model.py jina
```

Skrypt korzysta z `snapshot_download`, pobiera przypiętą wersję modelu i sprawdza
rozmiary oraz sumy kontrolne plików względem metadanych Hugging Face.
Pomija jedynie źródłowy plik `.gitattributes`, ponieważ repozytorium ma własne ustawienia Git.
Bez argumentu skrypt pobiera MiniLM. Każde z poleceń pobiera tylko wybrany model.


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
