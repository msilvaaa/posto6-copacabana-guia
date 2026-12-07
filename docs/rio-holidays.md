# Rio holiday calendar

Check-in displays the current calendar month and a separate current-week status (Monday–Sunday) in Brasília time. The exact Portuguese empty-week message is “Nenhum feriado confirmado nesta semana.” If the saved calendar no longer covers the current month, it displays calendar unavailable rather than incorrectly declaring no holidays.

`sync-rio-holidays.py` generates current and next month from the fixed statutory national dates and the RJ state dates listed in `data/rio-holidays.json` with legal references. Carnival Tuesday uses the Gregorian Easter calculation. Includes Rio city holidays: São Sebastião (20 January), Good Friday (Easter minus two days) and Corpus Christi (Easter plus 60 days). Optional days off are excluded. This is a statutory calendar generator, not a news-monitoring service; new laws require updating its source rules.

GitHub Actions runs on the 25th at 07:00 Brasília to prepare the following month. The initial file covers December 2026 and January 2027. The frontend changes months and week status locally without API calls, using the saved data offline as well. GitHub schedules can be delayed by the platform; dispatch is also available.
