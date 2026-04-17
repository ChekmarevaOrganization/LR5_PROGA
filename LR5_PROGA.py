import re

def normalize(text):
    if not text:
        return ""

    text = str(text).lower()
    text = text.replace("ё", "е")

    similar_map = {
        'a': 'а',
        'b': 'в',
        'e': 'е',
        'k': 'к',
        'm': 'м',
        'h': 'н',
        'o': 'о',
        'p': 'р',
        'c': 'с',
        't': 'т',
        'y': 'у',
        'x': 'х'
    }

    converted_chars = []
    for char in text:
        if char in similar_map:
            converted_chars.append(similar_map[char])
        else:
            converted_chars.append(char)

    text = "".join(converted_chars)

    text = re.sub(r'[^a-zа-я0-9]', '', text)

    return text


def levenshtein(a, b):
    n = len(a)
    m = len(b)

    if a == b:
        return 0

    if n > m:
        a, b = b, a
        n, m = m, n

    previous_row = list(range(n + 1))

    for i in range(1, m + 1):
        current_row = [i]

        for j in range(1, n + 1):
            insert_cost = previous_row[j] + 1
            delete_cost = current_row[j - 1] + 1
            replace_cost = previous_row[j - 1]

            if a[j - 1] != b[i - 1]:
                replace_cost += 1

            current_row.append(min(insert_cost, delete_cost, replace_cost))

        previous_row = current_row

    return previous_row[n]


def similarity_score(query, target):
    if query == target:
        return 100.0

    distance = levenshtein(query, target)
    max_len = max(len(query), len(target))

    if max_len == 0:
        return 100
    score = (1 - distance / max_len) * 100

    if query and target and query[0] == target[0]:
        score += 2

    return round(max(0, min( score, 100)), 2)


def fuzzy_search(query, products, top_n=5, min_score=60):
    normalized_query = normalize(query)

    if not normalized_query:
        return []

    results = []

    for product in products:
        normalized_name = normalize(product["name"])

        score = similarity_score(normalized_query, normalized_name)

        if score >= min_score:
            results.append({
                "id": product["id"],
                "name": product["name"],
                "score": score,
                "normalized": normalized_name
            })
    results.sort(key=lambda x: (-x['score'], abs(len(x['normalized']) - len(normalized_query))))

    return results[:top_n]


# Тестовые данные
products = [
    {"id": 201, "name": "МК-500"},
    {"id": 202, "name": "МК500"},
    {"id": 203, "name": "МК 500A"},
    {"id": 204, "name": "МК-550"},
    {"id": 205, "name": "МК50"},
    {"id": 206, "name": "МК-0500"},
    {"id": 207, "name": "МК500В"},
    {"id": 208, "name": "МП-500"},
    {"id": 209, "name": "MK500"},
    {"id": 210, "name": "МК-5000"},
]

user_query = "MK-500"

matches = fuzzy_search(user_query, products)

print(f"Запрос: {user_query}")
print(f"Нормализованный запрос: '{normalize(user_query)}'")

if not matches:
    print("Ничего не найдено.")
else:
    for item in matches:
        print(
            f"ID: {item['id']}  "
            f"Товар: {item['name']:<12} "
            f"Схожесть: {item['score']}%"
        )