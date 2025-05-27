---
title: Установка пакета
weight: 2
icon: download
---

## Репозиторий пакетов (рекомендуется)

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

*   Entware:

    ```shell
    /opt/etc/init.d/S99magitrickle start
    ```

{{% /steps %}}

## Прямая установка (Entware)

{{% steps %}}

### Скачивание пакета

```shell
VERSION=0.1.9.1
ARCH=$(opkg print-architecture | awk '{print $3, $2}' | sort -n | tail -n1 | awk '{print $2}')
wget "http://bin.magitrickle.dev/packages/entware/${ARCH}/magitrickle_${VERSION}-1_${ARCH}.ipk" -O "magitrickle.ipk"
```

### Установка пакета

```shell
opkg install "magitrickle.ipk"
```

### Запуск пакета

```shell
/opt/etc/init.d/S99magitrickle start
```

{{% /steps %}}
