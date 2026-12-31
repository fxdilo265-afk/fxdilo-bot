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
| `signal_image.py` | Расми сигнал (Entry, SL, TP) барои Telegram |
| `fonts/` | Шрифти Inter барои расм |
| `web/index.html` | Саҳифаи сигналҳо |
| `android/` | Апи Android, ки ҳамон саҳифаро мекушояд |
| `.github/workflows/android.yml` | Сохтани APK дар GitHub |
| `render.yaml` | Танзимоти сервер дар Render |
| `requirements.txt` | Китобхонаҳои Python |
| `.claude/agents/` | Тими агентҳо |
| `.claude/skills/team/` | Фармони `/team` |

## Тими агентҳо

| Агент | Вазифа |
|---|---|
| `barnomasoz` | Кодро менависад ва ислоҳ мекунад |
| `sanjishgar` | Тест менависад ва хато меёбад |
| `amniyat` | Токенҳо ва дастрасиро месанҷад, кодро иваз намекунад |

Дар Claude Code:

- `/team` тимро нишон медиҳад.
- `/team тугмаи навро илова кун` вазифаро ба тим медиҳад.
