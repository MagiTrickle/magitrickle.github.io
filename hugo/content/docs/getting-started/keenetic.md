---
title: Установка на роутеры Keenetic
weight: 1
---

Перед установкой пакета MagiTrickle необходимо подготовить маршрутизатор для работы с окружением Entware. Дальнейшее руководство предполагает, что устройство уже настроено для использования внешнего накопителя и поддержки пакетов Entware.  Инструкции по подготовке доступны на официальном сайте Keenetic: [Установка системы пакетов репозитория Entware на USB-накопитель](https://help.keenetic.com/hc/ru/articles/360021214160)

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

### Запуск пакета

```shell
/opt/etc/init.d/S99magitrickle start
```

{{% /steps %}}

Дальнейшее обновление можно осуществлять с помощью:
```shell
opkg update && opkg install magitrickle
/opt/etc/init.d/S99magitrickle restart
```
