---
title: Установка на роутеры на базе OpenWrt
weight: 2
---

## Установка на OpenWrt >= 25.12.X

{{% steps %}}

### Добавление репозитория в пакетный менеджер

```shell
wget -qO- http://bin.magitrickle.dev/packages/add_repo.sh | sh
```

### Установка пакета

```shell
apk update && apk add magitrickle
```

### Запуск пакета

```shell
service magitrickle start
```

{{% /steps %}}

## Дополнительные команды

### Обновление пакета

```shell
apk update && apk add magitrickle
service magitrickle restart
```

### Удаление пакета

```shell
service magitrickle stop
apk del magitrickle

# Очистка конфигурации (при желании)
rm -rf /etc/magitrickle
# Удаление репозитория из apk
rm /etc/apk/repositories.d/magitrickle.list
rm /etc/apk/keys/magitrickle.pem
```

## Установка на OpenWrt <= 24.10.X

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
service magitrickle start
```

{{% /steps %}}

## Дополнительные команды

### Обновление пакета

```shell
opkg update && opkg install magitrickle
service magitrickle restart
```

### Удаление пакета

```shell
service magitrickle stop
opkg remove magitrickle

# Очистка конфигурации (при желании)
rm -rf /etc/magitrickle
# Удаление репозитория из Entware
rm /etc/opkg/magitrickle.conf
rm /etc/opkg/keys/6cef96cd3b8f66b0
```
