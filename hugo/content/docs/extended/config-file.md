---
title: Конфигурационный файл
weight: 1
---

{{< callout type="warning" >}}
Данный раздел является временным и будет переделан в будущем!
{{< /callout >}}

Файл `config.yaml` лежит в каталоге состояния сервиса и содержит настройки программы, группы, правила и подписки. Изменения настроек (`app`) применяются после перезапуска сервиса.

| Платформа | Путь |
|---|---|
| Entware | `/opt/var/lib/magitrickle/config.yaml` |
| OpenWrt | `/etc/magitrickle/state/config.yaml` |

Ниже приведены настройки `app` со значениями по умолчанию. Отсутствующие параметры принимают значения по умолчанию.

```yaml {filename="config.yaml"}
configVersion: 0.9.0
app:                          # Настройки программы
  httpWeb:
    enabled: true             # Включение HTTP сервера
    auth:
      enabled: true           # Включение HTTP авторизации
    host:
      address: '[::]'         # Адрес, который будет слушать программа для приёма HTTP запросов
      port: 8080              # Порт
    skin: default             # Оболочка (по пути /opt/usr/bin/share/magitrickle/skins)
  dnsProxy:
    mode: auto                # Способ перехвата DNS ответов: auto, nfqueue, proxy
    nfqueue:
      queueNum: 3553          # Номер очереди NFQUEUE (режим nfqueue)
    host:
      address: '[::]'         # Адрес, который будет слушать DNS прокси (режим proxy)
      port: 3553              # Порт
    upstream:
      address: 127.0.0.1      # Адрес, используемый для отправки DNS запросов (режим proxy)
      port: 53                # Порт
    disableRemap53: false     # Флаг отключения перепривязки 53 порта (режим proxy)
    disableFakePTR: false     # Флаг отключения подделки PTR записи в режиме proxy
    disableDropAAAA: false    # Флаг отключения откидывания AAAA записей
    maxIdleConns: 10          # Количество поддерживаемых соединений с Upstream-сервером
    maxConcurrent: 100        # Количество одновременно обрабатываемых запросов в одну единицу времени
    timeout: 5s               # Время жизни одного DNS запроса
    fakeIP:                   # Подмена адресов в DNS ответах на адреса из пула (экспериментально)
      enabled: false          # Включение Fake IP
      mode: routed            # Каким доменам подменять адреса: all (всем), routed (только подпадающим под правила)
      maxAddresses: 0         # Сколько подменных адресов оставлять в ответе для IPv4 и IPv6 отдельно (0 - все)
      pool:                   # Подсети для подменных адресов
        - 198.19.0.0/16
        - 2001:2::/112
  dnsJournal:
    size: 1000                # Сколько последних DNS ответов хранить в журнале (0 - журнал выключен)
  netfilter:
    iptables:
      chainPrefix: MT_        # Префикс для названий цепочек IPTables
    ipset:
      tablePrefix: mt_        # Префикс для названий таблиц IPSet
      additionalTTL: 1h       # Дополнительный TTL (если от DNS пришел TTL 300, то к нему прибавится указанное время)
    disableIPv4: false        # Отключить управление IPv4
    disableIPv6: false        # Отключить управление IPv6
    startMarkTableIndex: 1298229097 # Стартовый индекс для метки и таблицы маршрутизации пакетов
  link:                       # Список интерфейсов, на которых перехватывается DNS
    - br0
    - br1
  showAllInterfaces: false    # Показывать все интерфейсы (не только с флагом PointToPoint)
  logLevel: info              # Уровень логов (trace, debug, info, warn, error)
```