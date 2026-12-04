# Security / Безопасность

## English

Tribune lets an AI agent act in a Telegram account, so security bugs matter here more than in most projects.

**Report privately.** Use GitHub's private reporting: [Report a vulnerability](https://github.com/tribune-project/tribune-port/security/advisories/new). Never describe a vulnerability in a public issue, pull request or chat.

Especially interesting:

- a way for the agent in the VM to reach the host beyond its vsock or named-pipe channels;
- a way to read the model API key, Telegram session or other secrets from the VM or from another local user;
- a way to bypass Telegram action policies (Allow / Ask / Never) or the ban on secret chats;
- a way for a local process to talk to `tribuned` without being an allowed client.

We confirm a report within 3 days and agree on a disclosure date with you. Tribune is pre-alpha and has no supported release yet: please report against the latest `main` or `tribune` branch.

A bug in upstream Dictator that also affects macOS should go to the upstream authors as well.

## Русский

Tribune даёт ИИ-агенту действовать в аккаунте Telegram, поэтому ошибки безопасности здесь важнее, чем в большинстве проектов.

**Сообщайте приватно** через приватные отчёты GitHub: [Report a vulnerability](https://github.com/tribune-project/tribune-port/security/advisories/new). Никогда не описывайте уязвимость в публичном issue, pull request или чате.

Особенно интересно:

- способ для агента в VM выйти на хост за пределы каналов vsock или именованного канала;
- способ прочитать API-ключ модели, сессию Telegram или другие секреты из VM или от имени другого локального пользователя;
- способ обойти политики действий в Telegram («Разрешить» / «Спросить» / «Никогда») или запрет на секретные чаты;
- способ для локального процесса подключиться к `tribuned`, не будучи разрешённым клиентом.

Мы подтверждаем получение отчёта в течение 3 дней и согласуем с вами дату раскрытия. Tribune в стадии pre-alpha и поддерживаемых релизов пока нет: сообщайте об ошибках в последней версии веток `main` или `tribune`.

Ошибку в оригинальном Dictator, которая затрагивает и macOS, стоит также отправить его авторам.
