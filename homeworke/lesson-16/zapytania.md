# Zapytania raportowe

Pięć zapytań do bazy `blog`. Każde jest do wklejenia w `psql`. Wynik jest podsumowaniem danych, nie zmianą tabel.

## Dlaczego schemat jest w 3NF

**1NF.** 1NF (pierwsza postać normalna) znaczy, że każda komórka tabeli zawiera jedną niepodzielną wartość (bez list ani powtarzających się kolumn), a każdy wiersz jest unikalny.

**2NF.** 2NF to taka postać, w której każda kolumna zależy od całego klucza, a nie tylko od jego części, więc jeśli coś zależy tylko od części klucza, wydzielamy to do osobnej tabeli."

**3NF.** 2NF to taka postać, w której każda kolumna zależy od całego klucza, a nie tylko od jego części, więc jeśli coś zależy tylko od części klucza, wydzielamy to do osobnej tabeli."

Relację wiele-do-wielu trzyma `article_tags`. Bez niej tagi trzeba by wpisać listą w artykuł (łamie 1NF) albo powtórzyć cały artykuł raz na każdy tag.

## 1. Dziesięć najpopularniejszych tagów

Tagi użyte przy największej liczbie artykułów.

```sql
SELECT t.name, count(*) AS articles
FROM tags AS t
JOIN article_tags AS at ON at.tag_id = t.id
GROUP BY t.id
ORDER BY articles DESC, t.name
LIMIT 10;
```

## 2. Artykuły w kategoriach

Ile artykułów jest w każdej kategorii.

```sql
SELECT c.name, count(a.id) AS articles
FROM categories AS c
LEFT JOIN articles AS a ON a.category_id = c.id
GROUP BY c.id
ORDER BY articles DESC, c.name;
```

## 3. Kto najczęściej komentuje

Użytkownicy z największą liczbą napisanych komentarzy.

```sql
SELECT u.login, count(*) AS comments
FROM users AS u
JOIN comments AS c ON c.author_id = u.id
GROUP BY u.id
ORDER BY comments DESC, u.login
LIMIT 10;
```

## 4. Artykuły z największą liczbą komentarzy

Imię autora jest brane z `users`, nie z kopii zapisanej przy artykule.

```sql
SELECT a.title, u.display_name AS author, count(c.id) AS comments
FROM articles AS a
JOIN users AS u ON u.id = a.author_id
LEFT JOIN comments AS c ON c.article_id = a.id
GROUP BY a.id, u.id
ORDER BY comments DESC, a.title
LIMIT 10;
```

## 5. Komentarze w kategoriach

Ile komentarzy mają artykuły w każdej kategorii.

```sql
SELECT c.name AS category, count(cm.id) AS comments
FROM categories AS c
JOIN articles AS a ON a.category_id = c.id
LEFT JOIN comments AS cm ON cm.article_id = a.id
GROUP BY c.id
ORDER BY comments DESC, c.name;
```
