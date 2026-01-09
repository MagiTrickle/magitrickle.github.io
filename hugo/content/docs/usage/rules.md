---
title: Описание типов правил маршрутизации
weight: 2
---

В интерфейсе MagiTrickle вы можете использовать различные типы правил для гибкой настройки маршрутизации. Ниже представлены доступные типы с примерами:

## Namespace (Именное пространство)

Охватывает указанный домен и все его поддомены.

Например, при записи `example.com` будут обрабатываться:
```
✅ example.com
✅ sub.example.com
✅ sub.sub.example.com
❌ anotherexample.com
❌ example.net
```

## Wildcard (Подстановочный шаблон)

Шаблон с `*` и `?` — позволяет задавать гибкие условия:
- `*` — любое количество любых символов
- `?` — ровно один любой символ

Например, при записи `*example.com` будут обрабатываться:
```
✅ example.com
✅ sub.example.com
✅ sub.sub.example.com
✅ anotherexample.com
❌ example.net
```

## Domain (Точный домен)

Правило применяется только к строго указанному домену, без поддоменов.

Например, при записи `sub.example.com` будут обрабатываться:
```
❌ example.com
✅ sub.example.com
❌ sub.sub.example.com
❌ anotherexample.com
❌ example.net
```

## RegExp (Регулярное выражение)

Для опытных пользователей. Используется парсер [dlclark/regexp2](https://github.com/dlclark/regexp2).

Например, при записи `^[a-z]*example\.com$` будут обрабатываться:
```
✅ example.com
❌ sub.example.com
❌ sub.sub.example.com
✅ anotherexample.com
❌ example.net
```

## IPv4 subnet (Подсеть IPv4)

Статический маршрут для IPv4 подсети

Например, при записи `200.100.0.0/16` будут обрабатываться:
```
❌ 100.100.0.0
✅ 200.100.0.0
✅ 200.100.128.128
✅ 200.100.255.255
❌ 210.100.255.255
```

## IPv6 subnet (Подсеть IPv6)

Статический маршрут для IPv6-подсети

Например, при записи `2001:db8:abcd::/48` будут обрабатываться:
```
❌ 2001:db8:abce::
✅ 2001:db8:abcd::
✅ 2001:db8:abcd:1::
✅ 2001:db8:abcd:ffff:ffff:ffff:ffff:ffff
❌ 2001:db8:abff::
```
