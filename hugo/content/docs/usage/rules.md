---
title: Описание типов правил
weight: 2
---

## Namespace

Именное пространство. Определяет сам домен и все его поддомены.

Так например при записи "`example.com`" правила будут обрабатываться как:

```
✅ example.com
✅ sub.example.com
✅ sub.sub.example.com
❌ anotherexample.com
❌ example.net
```

## Wildcard

Шаблон с `*` и `?`. Позволяет использовать `*` и `?` для гибкого соответствия доменам.

Так например при записи "`*example.com`" правила будут обрабатываться как:

```
✅ example.com
✅ sub.example.com
✅ sub.sub.example.com
✅ anotherexample.com
❌ example.net
```

## Domain

Точный домен. Охватывает только указанный домен, без поддоменов.

Так например при записи "`sub.example.com`" правила будут обрабатываться как:

```
❌ example.com
✅ sub.example.com
❌ sub.sub.example.com
❌ anotherexample.com
❌ example.net
```

## RegExp

Регулярное выражение. Для продвинутых пользователей. Применяется парсер [dlclark/regexp2](https://github.com/dlclark/regexp2).

Так например при записи "`^[a-z]*example\.com$`" правила будут обрабатываться как:

```
✅ example.com
❌ sub.example.com
❌ sub.sub.example.com
✅ anotherexample.com
❌ example.net
```