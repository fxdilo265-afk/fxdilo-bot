# FXDILO FAST SCALP

Сигналро аз TradingView мегирад ва ба Telegram ва апликейшн мерасонад.

```
TradingView → bot.py → канали Telegram (танҳо тилло)
                     → обунашудагони бот
                     → web/index.html → апи Android
```

## Чӣ дар куҷост

| Файл | Вазифа |
|---|---|
| `bot.py` | Сервер ва боти Telegram |
| `storage.py` | Нигоҳдории обунашудагон дар база |
| `web/index.html` | Саҳифаи сигналҳо |
| `android/` | Апи Android, ки ҳамон саҳифаро мекушояд |
| `.github/workflows/android.yml` | Сохтани APK дар GitHub |
| `render.yaml` | Танзимоти сервер дар Render |
| `requirements.txt` | Китобхонаҳои Python |
| `tests/` | Тестҳо |
| `.claude/agents/` | Тими агентҳо |
| `.claude/skills/team/` | Фармони `/team` |

## Танзимот (Render → Environment)

| Ном | Чист |
|---|---|
| `BOT_TOKEN` | Токен аз @BotFather. Ҳатмӣ |
| `WEBHOOK_SECRET` | Қисми охири суроға дар TradingView: `/webhook/<калид>`. Ҳатмӣ |
| `CHANNEL` | Канали Telegram |
| `DATABASE_URL` | Суроғаи базаи Postgres. Бе он обунаҳо баъди restart гум мешаванд |

Ин арзишҳоро дар код нанавис: репозиторий барои ҳама кушода аст.

## Тими агентҳо

| Агент | Вазифа |
|---|---|
| `barnomasoz` | Кодро менависад ва ислоҳ мекунад |
| `sanjishgar` | Тест менависад ва хато меёбад |
| `amniyat` | Токенҳо ва дастрасиро месанҷад, кодро иваз намекунад |

Дар Claude Code:

- `/team` тимро нишон медиҳад.
- `/team тугмаи навро илова кун` вазифаро ба тим медиҳад.
