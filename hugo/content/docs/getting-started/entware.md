---
title: Установка на роутеры с репозиторием Entware
weight: 1
aliases:
- /docs/getting-started/keenetic
---

Перед установкой пакета MagiTrickle необходимо подготовить маршрутизатор для работы с окружением Entware. Дальнейшее руководство предполагает, что устройство уже настроено для использования внешнего накопителя и поддержки пакетов Entware.

Инструкции по подготовке на разных прошивках:
* Keenetic: [Установка системы пакетов репозитория Entware на USB-накопитель (help.keenetic.com)](https://help.keenetic.com/hc/ru/articles/360021214160)
* DD-WRT: [Установка Entware (wiki.dd-wrt.com)](https://wiki.dd-wrt.com/wiki/index.php/Installing_Entware/ru)
* Asuswrt-Merlin: [Entware (github.com/RMerl/asuswrt-merlin.ng)](https://github.com/RMerl/asuswrt-merlin.ng/wiki/Entware)

{{< callout type="info" >}}
На роутерах Keenetic для автоматического перехвата DNS через `NFQUEUE` (включая внешние DNS-серверы) и работы правил `DSCP` рекомендуется установить системный компонент «Модули ядра подсистемы Netfilter».
{{< /callout >}}

## Установка с помощью репозитория пакетов

{{% steps %}}

### Добавление репозитория в пакетный менеджер

```shell
wget -qO- http://bin.magitrickle.dev/packages/add_repo.sh | sh
```

### Установка пакета

```shell
opkg update && opkg install magitrickle
```

{{% /steps %}}

## Дополнительные команды

### Обновление пакета

```shell
opkg update && opkg install magitrickle
```

### Удаление пакета

```shell
/opt/etc/init.d/S99magitrickle stop
opkg remove magitrickle
# Очистка конфигурации (при желании)
rm -rf /opt/var/lib/magitrickle
# Удаление репозитория из Entware
rm /opt/etc/opkg/magitrickle.conf
```
