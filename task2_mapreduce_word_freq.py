import requests
import string
import collections
import concurrent.futures
import matplotlib.pyplot as plt


def download_text(url: str) -> str:
    """Завантажити текстовий вміст за URL."""
    response = requests.get(url)
    response.raise_for_status()
    return response.text


def tokenize(text: str) -> list[str]:
    """Розбити текст на список слів, видаляючи пунктуацію."""
    translator = str.maketrans("", "", string.punctuation)
    return text.translate(translator).lower().split()


def map_function(chunk: list[str]) -> collections.Counter:
    """Map: рахує частоту слів у шматку тексту."""
    return collections.Counter(chunk)


def reduce_function(counters: list[collections.Counter]) -> collections.Counter:
    """Reduce: об'єднує всі лічильники частоти в один."""
    total_counter = collections.Counter()
    for counter in counters:
        total_counter.update(counter)
    return total_counter


def mapreduce_word_count(words: list[str], num_workers: int = 4) -> collections.Counter:
    """MapReduce: паралельне підрахування частоти слів."""
    chunk_size = len(words) // num_workers
    chunks = [words[i:i + chunk_size] for i in range(0, len(words), chunk_size)]

    with concurrent.futures.ThreadPoolExecutor(max_workers=num_workers) as executor:
        mapped = list(executor.map(map_function, chunks))

    return reduce_function(mapped)


def visualize_top_words(counter: collections.Counter, top_n: int = 10):
    """Візуалізація топ N слів за частотою."""
    top_words = counter.most_common(top_n)
    words, freqs = zip(*top_words)

    plt.figure(figsize=(10, 6))
    plt.barh(words, freqs, color='skyblue')
    plt.xlabel("Frequency")
    plt.ylabel("Words")
    plt.title(f"Top {top_n} Most Frequent Words")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    # === Вхідні дані ===
    url = "https://www.gutenberg.org/files/1342/1342-0.txt"  # приклад: "Pride and Prejudice" by Jane Austen

    try:
        print("Завантаження тексту...")
        text = download_text(url)

        print("Токенізація тексту...")
        words = tokenize(text)

        print("Обробка частоти слів через MapReduce...")
        word_frequencies = mapreduce_word_count(words, num_workers=6)

        print("Візуалізація...")
        visualize_top_words(word_frequencies, top_n=10)

    except Exception as e:
        print(f"Помилка: {e}")