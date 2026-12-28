# emd-weights

Katalog [all-MiniLM-L6-v2](all-MiniLM-L6-v2/) zawiera model
[sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41)
z Hugging Face na licencji [Apache 2.0](LICENSE). Pliki modelu są zapisane bezpośrednio w Git.
Po sklonowaniu repozytorium możesz korzystać z nich lokalnie.

## Użycie lokalne

Zainstaluj `sentence-transformers` i uruchom poniższy kod z głównego katalogu repozytorium.

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("./all-MiniLM-L6-v2", local_files_only=True)
print(model.encode(["An example sentence."]).shape)  # (1, 384)
```

## Ponowne pobranie i weryfikacja

```sh
python -m pip install huggingface_hub==1.5.0
python download_model.py
```

Skrypt korzysta z `snapshot_download`, pobiera przypiętą wersję modelu i sprawdza
rozmiary oraz sumy kontrolne plików względem metadanych Hugging Face.
Pomija jedynie źródłowy plik `.gitattributes`, ponieważ repozytorium ma własne ustawienia Git.
Opis wariantów modelu i przykłady użycia znajdziesz w [oryginalnej karcie modelu](all-MiniLM-L6-v2/README.md).
