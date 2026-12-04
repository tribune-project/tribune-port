---
title: Tribune — Telegram Dictator для Linux и Windows
description: Tribune — Telegram Dictator для Linux и Windows, порт Dictator, self-hosted ИИ-агента для Telegram в изолированной VM, на Linux и Windows силами сообщества.
---

# Tribune

**Telegram Dictator для Linux и Windows: открытый self-hosted ИИ-агент для Telegram.**

Tribune — порт [Dictator](https://github.com/TelegramMessenger/Dictator), ИИ-ассистента, который команда Telegram делает для Telegram for macOS. Порт делает сообщество. Агент работает в изолированной виртуальной машине, читает и действует в вашем Telegram только в рамках заданных вами разрешений и никогда не видит ваш API-ключ модели.

!!! warning "Pre-alpha"
    Устанавливать пока нечего: порт в работе. Tribune не связан с Telegram.

## Зачем Tribune

- **Личный ИИ-агент в Telegram**: доступен из любого приложения Telegram через вашего бота или из локального окна чата.
- **Настоящая изоляция:** QEMU с KVM на Linux, QEMU с WHPX на Windows. До компьютера агент достаёт только через узкие проверяемые каналы.
- **API-ключ остаётся на хосте.** Прокси добавляет его к запросам и следит за лимитами.
- **Разрешения под вашим контролем:** «Разрешить», «Спросить» или «Никогда» для каждого действия в Telegram.
- **Любая модель:** OpenRouter, Anthropic, OpenAI, подписка ChatGPT или локальная модель.
- **Плагины и MCP-инструменты:** GitHub, Notion, Gmail, Linear, Slack, браузер и другие.

## Где мы сейчас

Прочитайте [план порта](porting-plan.md): текущая архитектура, блокеры, целевое устройство, оценки и расписание по неделям. Актуальный прогресс — на [странице проекта на GitHub](https://github.com/tribune-project/tribune-port/blob/main/README.ru.md#прогресс).

## Помогите сделать его

Нужны навыки Swift, QEMU/KVM, TDLib, Tauri/TypeScript, упаковки для Linux и Windows/QEMU. Начните с [гайда для участников](https://github.com/tribune-project/tribune-port/blob/main/CONTRIBUTING.ru.md) и возьмите [good first issue](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue).
